"""Separate candidate selection from validation on reserved players."""
import hashlib
import math

import numpy as np
from scipy.stats import t


def player_partition(identifier, plan):
    """Assign one player to the same partition across all candidates."""
    digest = hashlib.sha256(f"{plan['split_salt']}:{identifier}".encode()).digest()
    fraction = int.from_bytes(digest[:8], "big") / 2**64
    return "discovery" if fraction < plan["discovery_fraction"] else "validation"


def _arrays(rows, group):
    base = np.array([
        [1, row["forty"], int(row["draft_year"] == 2024), int(row["draft_year"] == 2025)]
        + ([row["interior"]] if group == "DL" else [])
        + ([row["is_tackle"], row["is_center"]] if group == "OL" else [])
        for row in rows
    ], dtype=float)
    feature = np.array([row["feature"] for row in rows], dtype=float)
    outcome = np.array([row["outcome"] for row in rows], dtype=float)
    if not all(np.isfinite(values).all() for values in (base, feature, outcome)):
        raise ValueError("The search requires finite values.")
    return base, np.column_stack([base, feature]), outcome


def _fit(matrix, outcome):
    beta, _, rank, _ = np.linalg.lstsq(matrix, outcome, rcond=None)
    if rank != matrix.shape[1]:
        raise ValueError("The model has constant or collinear predictors.")
    return beta


def _association(base, feature, outcome):
    feature_residual = feature - base @ _fit(base, feature)
    outcome_residual = outcome - base @ _fit(base, outcome)
    denominator = np.linalg.norm(feature_residual) * np.linalg.norm(outcome_residual)
    if denominator < 1e-12:
        raise ValueError("The adjusted feature or outcome has no variance.")
    r = float(np.clip(feature_residual @ outcome_residual / denominator, -1, 1))
    degrees = len(outcome) - base.shape[1] - 1
    if degrees <= 1:
        raise ValueError("Too few residual degrees of freedom.")
    statistic = abs(r) * math.sqrt(degrees / max(1 - r * r, 1e-15))
    clipped = np.clip(r, -1 + 1e-12, 1 - 1e-12)
    width = 1.96 / math.sqrt(len(outcome) - base.shape[1] - 2)
    center = np.arctanh(clipped)
    return {
        "n": len(outcome), "r": r,
        "interval_95": [float(np.tanh(center - width)), float(np.tanh(center + width))],
        "p_two_sided": float(2 * t.sf(statistic, degrees)),
    }


def _loo_mae(matrix, outcome):
    beta = _fit(matrix, outcome)
    leverage = np.einsum("ij,ji->i", matrix, np.linalg.pinv(matrix))
    if np.any(1 - leverage < 1e-10):
        raise ValueError("A validation fold has a singular model.")
    return float(np.mean(np.abs((outcome - matrix @ beta) / (1 - leverage))))


def _summary(rows, group):
    base, extended, outcome = _arrays(rows, group)
    baseline_mae, extended_mae = _loo_mae(base, outcome), _loo_mae(extended, outcome)
    if baseline_mae < 1e-12:
        raise ValueError("The baseline error is zero.")
    return {
        "partial": _association(base, extended[:, -1], outcome),
        "baseline_loo_mae": baseline_mae, "extended_loo_mae": extended_mae,
        "relative_loo_improvement": (baseline_mae - extended_mae) / baseline_mae,
    }


def _adjust_by(results, additional_tests=0):
    """Apply Benjamini-Yekutieli correction across the complete planned family."""
    count = len(results) + additional_tests
    harmonic = sum(1 / rank for rank in range(1, count + 1))
    ordered = sorted(results, key=lambda item: item.get("discovery", {}).get("partial", {}).get("p_two_sided", 1))
    previous = 1.0
    for rank in range(len(results), 0, -1):
        result = ordered[rank - 1]
        p_value = result.get("discovery", {}).get("partial", {}).get("p_two_sided", 1)
        previous = min(previous, p_value * count * harmonic / rank)
        result["discovery_q_by"] = previous


def select_candidate(inputs, plan):
    """Return the full discovery ledger and at most one selected candidate."""
    results = []
    for candidate in inputs["candidates"]:
        rows = inputs["cohorts"][candidate["id"]]
        identifiers = [row["nfl_id"] for row in rows]
        if len(set(identifiers)) != len(rows) or any(not key for key in identifiers):
            raise ValueError("Candidate player keys must be present and unique.")
        discovery = [row for row in rows if player_partition(row["nfl_id"], plan) == "discovery"]
        count_validation = len(rows) - len(discovery)
        result = {
            **candidate, "n_discovery": len(discovery), "n_validation": count_validation,
            "exclusions": inputs["exclusions"][candidate["id"]],
        }
        if len(discovery) < plan["minimum_discovery_players"] or count_validation < plan["minimum_validation_players"]:
            result.update(status="ineligible", reason="Insufficient players in one partition.")
        else:
            try:
                result.update(status="screened", discovery=_summary(discovery, candidate["group"]))
            except ValueError as error:
                result.update(status="ineligible", reason=str(error))
        results.append(result)
    _adjust_by(results, plan.get("additional_prior_tests", 0))
    eligible = [
        row for row in results if row["status"] == "screened"
        and row["discovery"]["partial"]["r"] > 0
        and row["discovery"]["relative_loo_improvement"] >= plan["minimum_relative_error_improvement"]
    ]
    eligible.sort(key=lambda row: (-row["discovery"]["relative_loo_improvement"], row["id"]))
    return {"results": results, "selected_id": eligible[0]["id"] if eligible else None}


def _validation_report(training, validation, group, plan):
    if len(validation) < plan["minimum_validation_players"]:
        return {"status": "insufficient_players", "n": len(validation), "supported": False}
    base_train, extended_train, train_outcome = _arrays(training, group)
    base_test, extended_test, test_outcome = _arrays(validation, group)
    try:
        baseline = base_test @ _fit(base_train, train_outcome)
        extended = extended_test @ _fit(extended_train, train_outcome)
        partial = _association(base_test, extended_test[:, -1], test_outcome)
    except ValueError as error:
        return {"status": "not_estimable", "n": len(validation), "supported": False, "reason": str(error)}
    baseline_loss, extended_loss = abs(test_outcome - baseline), abs(test_outcome - extended)
    baseline_mae, extended_mae = float(baseline_loss.mean()), float(extended_loss.mean())
    improvement = baseline_mae - extended_mae
    relative = improvement / baseline_mae if baseline_mae > 0 else 0
    rng = np.random.default_rng(plan["seed"])
    indexes = rng.integers(0, len(validation), size=(plan["bootstrap_samples"], len(validation)))
    def interval(values):
        return np.quantile(values[indexes].mean(axis=1), [0.025, 0.975]).tolist()
    improvement_interval = interval(baseline_loss - extended_loss)
    supported = (
        partial["interval_95"][0] > 0
        and relative >= plan["minimum_relative_error_improvement"]
        and improvement_interval[0] > 0
    )
    return {
        "status": "evaluated", "n": len(validation), "supported": supported,
        "out_of_range_predictions": (
            {"baseline": int(np.count_nonzero((baseline < 0) | (baseline > 1))),
             "extended": int(np.count_nonzero((extended < 0) | (extended > 1)))}
            if group == "OL" else None
        ),
        "partial": partial, "baseline_mae": baseline_mae, "extended_mae": extended_mae,
        "baseline_mae_interval_95": interval(baseline_loss),
        "extended_mae_interval_95": interval(extended_loss),
        "mae_improvement": improvement, "relative_improvement": relative,
        "mae_improvement_interval_95": improvement_interval,
        "predictions": [
            {"nfl_id": row["nfl_id"], "actual": float(actual), "baseline": float(base), "extended": float(extra)}
            for row, actual, base, extra in zip(validation, test_outcome, baseline, extended, strict=True)
        ],
    }


def validate_candidate(inputs, plan, selection):
    """Evaluate only the discovery-selected candidate and its fixed sensitivity."""
    selected_id = selection["selected_id"]
    if selected_id is None:
        return {"status": "no_candidate_selected", "supported": False}
    candidate = next(row for row in inputs["candidates"] if row["id"] == selected_id)
    rows = inputs["cohorts"][selected_id]
    training = [row for row in rows if player_partition(row["nfl_id"], plan) == "discovery"]
    validation = [row for row in rows if player_partition(row["nfl_id"], plan) == "validation"]
    primary = _validation_report(training, validation, candidate["group"], plan)
    stricter = [row for row in validation if row["plays"] >= 2 * candidate["minimum_plays"]]
    return {
        "selected_id": selected_id, "supported": primary["supported"], "primary": primary,
        "outcome_unit": {"DL": "seconds", "WR": "yards", "OL": "fraction"}[candidate["group"]],
        "outcome_sign": {
            "DL": "Get-off is negated; lower time is favorable.",
            "WR": "Higher separation is favorable.",
            "OL": "The outcome is one minus the recorded fraction of allowed pressures.",
        }[candidate["group"]],
        "sensitivity": _validation_report(training, stricter, candidate["group"], plan),
        "discovery_ids": [row["nfl_id"] for row in training],
        "validation_ids": [row["nfl_id"] for row in validation],
        "interpretation": (
            "Exploratory support on reserved players."
            if primary["supported"] else "The selected candidate fails the support criteria."
        ),
    }
