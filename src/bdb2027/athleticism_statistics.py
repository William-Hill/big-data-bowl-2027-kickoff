"""Compare draft position with draft position plus vertical jump."""
import math

import numpy as np


def _fit(x, y):
    coefficients, _, rank, _ = np.linalg.lstsq(x, y, rcond=None)
    if rank != x.shape[1]:
        raise ValueError("The model has constant or collinear predictors.")
    return coefficients


def compare_athleticism(rows, plan):
    """Return class-held-out predictions and a fixed exploratory decision."""
    identifiers = [row["nfl_id"] for row in rows]
    if len(set(identifiers)) != len(rows):
        raise ValueError("The cohort must have unique players.")
    result = {"n": len(rows), "available": False, "decision": "insufficient_evidence"}
    if len(rows) < plan["minimum_players"]:
        return {**result, "reason": "The cohort is below the planned minimum."}
    pick = np.array([row["draft_pick"] for row in rows], dtype=float)
    feature = np.array([row["vertical"] for row in rows], dtype=float)
    y = np.array([row["yards_per_route"] for row in rows], dtype=float)
    year = np.array([row["draft_year"] for row in rows])
    if not set(year).issubset(plan["seasons"]):
        raise ValueError("The cohort contains an unsupported draft class.")
    if not all(np.isfinite(values).all() for values in (pick, feature, y)) or np.any(pick <= 0) or np.any(feature <= 0):
        raise ValueError("The model requires finite outcomes and positive draft picks and vertical jumps.")
    base = np.column_stack([np.ones(len(rows)), np.log(pick)])
    extended = np.column_stack([base, feature])
    base_predictions, extended_predictions = np.zeros(len(rows)), np.zeros(len(rows))
    folds = []
    try:
        for excluded_year in plan["seasons"]:
            test = year == excluded_year
            train = ~test
            if test.sum() < plan["minimum_fold_players"] or train.sum() < plan["minimum_training_players"]:
                return {**result, "reason": f"The {excluded_year} fold is below the planned sample minimum."}
            base_predictions[test] = base[test] @ _fit(base[train], y[train])
            extended_predictions[test] = extended[test] @ _fit(extended[train], y[train])
            baseline_mae = float(np.abs(y[test] - base_predictions[test]).mean())
            extended_mae = float(np.abs(y[test] - extended_predictions[test]).mean())
            folds.append({
                "year": excluded_year, "n": int(test.sum()), "training_n": int(train.sum()),
                "baseline_mae": baseline_mae, "extended_mae": extended_mae,
                "improvement": baseline_mae - extended_mae,
            })
        controls = np.column_stack([base, year == 2024, year == 2025])
        residual_feature = feature - controls @ _fit(controls, feature)
        residual_outcome = y - controls @ _fit(controls, y)
        denominator = np.linalg.norm(residual_feature) * np.linalg.norm(residual_outcome)
        if denominator < 1e-12:
            raise ValueError("The adjusted feature or outcome has no variance.")
        r = float(np.clip(residual_feature @ residual_outcome / denominator, -1 + 1e-12, 1 - 1e-12))
    except ValueError as error:
        return {**result, "reason": str(error)}
    width = 1.96 / math.sqrt(len(rows) - controls.shape[1] - 2)
    correlation_interval = [math.tanh(math.atanh(r) + sign * width) for sign in (-1, 1)]
    baseline_loss, extended_loss = abs(y - base_predictions), abs(y - extended_predictions)
    baseline_mae, extended_mae = float(baseline_loss.mean()), float(extended_loss.mean())
    improvement = baseline_mae - extended_mae
    relative = improvement / baseline_mae if baseline_mae > 0 else 0.0
    rng = np.random.default_rng(plan["seed"])
    sampled = np.concatenate([
        rng.choice(np.flatnonzero(year == value), size=(plan["bootstrap_samples"], int((year == value).sum())))
        for value in plan["seasons"]
    ], axis=1)
    improvement_interval = np.quantile((baseline_loss - extended_loss)[sampled].mean(axis=1), [0.025, 0.975]).tolist()
    criteria = {
        "sample_minimum": True,
        "positive_adjusted_interval": correlation_interval[0] > 0,
        "error_reduction_at_least_five_percent": relative >= plan["minimum_relative_improvement"],
        "positive_error_improvement_interval": improvement_interval[0] > 0,
        "lower_error_in_every_class": all(row["improvement"] > 0 for row in folds),
    }
    return {
        **result, "available": True,
        "decision": "exploratory_support" if all(criteria.values()) else "insufficient_evidence",
        "criteria": criteria, "partial_r": r, "partial_interval_95": correlation_interval,
        "baseline_mae": baseline_mae, "extended_mae": extended_mae, "mae_improvement": improvement,
        "relative_improvement": relative, "improvement_interval_95": improvement_interval, "folds": folds,
        "predictions": [
            {"nfl_id": row["nfl_id"], "draft_year": row["draft_year"], "actual": row["yards_per_route"],
             "baseline": float(baseline), "extended": float(extra)}
            for row, baseline, extra in zip(rows, base_predictions, extended_predictions, strict=True)
        ],
        "negative_prediction_counts": {
            "baseline": int((base_predictions < 0).sum()), "extended": int((extended_predictions < 0).sum()),
        },
    }
