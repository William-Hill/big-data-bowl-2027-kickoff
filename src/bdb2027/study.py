"""Compare a movement feature with forty time on the same eligible players."""
import math
from collections import Counter
from statistics import mean

from bdb2027.first_link import pearson_correlation

MINIMUM_INTERVAL_ROWS = 5
VARIANCE_TOLERANCE = 1e-12
NORMAL_95_QUANTILE = 1.96


def _correlation(xs, ys, controls=0):
    correlation, count = pearson_correlation(zip(xs, ys, strict=True))
    interval = None
    if correlation is not None:
        correlation = max(-1.0, min(1.0, correlation))
        if count > 3 + controls and abs(correlation) < 1:
            center = math.atanh(correlation)
            width = NORMAL_95_QUANTILE / math.sqrt(count - 3 - controls)
            interval = [math.tanh(center - width), math.tanh(center + width)]
    return {"r": correlation, "n": count, "interval_95": interval}


def _residuals(values, predictor):
    predictor_mean, value_mean = mean(predictor), mean(values)
    variance = sum((x - predictor_mean) ** 2 for x in predictor)
    if variance <= VARIANCE_TOLERANCE:
        return None
    slope = sum((x - predictor_mean) * (y - value_mean) for x, y in zip(predictor, values, strict=True)) / variance
    residuals = [y - value_mean - slope * (x - predictor_mean) for x, y in zip(predictor, values, strict=True)]
    if sum(value ** 2 for value in residuals) <= VARIANCE_TOLERANCE:
        return None
    return residuals


def _predict(training, held_out, extended):
    xs = [row["forty"] for row in training]
    ys = [row["separation"] for row in training]
    zs = [row["feature"] for row in training]
    x_mean, y_mean, z_mean = mean(xs), mean(ys), mean(zs)
    xx = sum((x - x_mean) ** 2 for x in xs)
    if xx <= VARIANCE_TOLERANCE:
        return None
    xy = sum((x - x_mean) * (y - y_mean) for x, y in zip(xs, ys, strict=True))
    beta_x, beta_z = xy / xx, 0.0
    if extended:
        zz = sum((z - z_mean) ** 2 for z in zs)
        xz = sum((x - x_mean) * (z - z_mean) for x, z in zip(xs, zs, strict=True))
        zy = sum((z - z_mean) * (y - y_mean) for z, y in zip(zs, ys, strict=True))
        residual_variance = zz - xz * xz / xx
        if residual_variance <= VARIANCE_TOLERANCE:
            return None
        beta_z = (zy - xz * xy / xx) / residual_variance
        beta_x = (xy - beta_z * xz) / xx
    return y_mean + beta_x * (held_out["forty"] - x_mean) + beta_z * (held_out["feature"] - z_mean)


def _validation(rows):
    predictions = []
    if len(rows) < MINIMUM_INTERVAL_ROWS:
        return {"available": False, "n": len(rows), "reason": "Too few players for validation."}
    for index, row in enumerate(rows):
        training = rows[:index] + rows[index + 1:]
        baseline = _predict(training, row, extended=False)
        extended = _predict(training, row, extended=True)
        if baseline is None or extended is None:
            return {"available": False, "n": len(rows), "reason": "A training fold has constant or collinear predictors."}
        predictions.append({
            "nfl_id": row["nfl_id"], "actual": row["separation"],
            "baseline": baseline, "extended": extended,
        })
    baseline_error = mean(abs(row["actual"] - row["baseline"]) for row in predictions)
    extended_error = mean(abs(row["actual"] - row["extended"]) for row in predictions)
    return {
        "available": True,
        "n": len(rows),
        "baseline_mae_yards": baseline_error,
        "extended_mae_yards": extended_error,
        "mae_improvement_yards": baseline_error - extended_error,
        "predictions": predictions,
        "uncertainty": "Descriptive leave-one-player-out errors. No independent test-set interval is claimed.",
    }


def compare_players(rows, minimum_plays=20, minimum_players=20):
    """Return cohort exclusions, partial correlation, and paired validation.

    Rows must be unique by nfl_id. Each row has position, forty, feature,
    separation, and plays. Missing measurements remain missing, not zero.
    The caller selects the position and creates the outcome before this seam.
    """
    seen, complete = set(), []
    exclusions = Counter()
    for row in rows:
        identifier = row.get("nfl_id")
        if not identifier or identifier in seen:
            raise ValueError("Player keys must be present and unique.")
        seen.add(identifier)
        values = [row.get(key) for key in ("forty", "feature", "separation")]
        if any(value is not None and not math.isfinite(value) for value in values):
            raise ValueError("Measurements must be finite or missing.")
        if row.get("forty") is not None and row["forty"] <= 0:
            raise ValueError("Forty time must be positive.")
        if row.get("separation") is not None and row["separation"] < 0:
            raise ValueError("Separation must be non-negative.")
        if row.get("plays", 0) < minimum_plays:
            exclusions["insufficient_plays"] += 1
        elif row.get("feature") is None:
            exclusions["missing_feature"] += 1
        elif row.get("forty") is None:
            exclusions["missing_forty"] += 1
        elif row.get("separation") is None:
            exclusions["missing_outcome"] += 1
        else:
            complete.append(row)
    complete.sort(key=lambda row: row["nfl_id"])
    feature = [row["feature"] for row in complete]
    forty = [row["forty"] for row in complete]
    outcome = [row["separation"] for row in complete]
    partial = {"r": None, "n": len(complete), "interval_95": None}
    if len(complete) >= MINIMUM_INTERVAL_ROWS:
        feature_residuals = _residuals(feature, forty)
        outcome_residuals = _residuals(outcome, forty)
        if feature_residuals is not None and outcome_residuals is not None:
            partial = _correlation(feature_residuals, outcome_residuals, controls=1)
    validation = _validation(complete)
    supported = (
        len(complete) >= minimum_players
        and partial["interval_95"] is not None
        and partial["interval_95"][0] > 0
        and validation["available"]
        and validation["mae_improvement_yards"] > 0
    )
    return {
        "status": "exploratory",
        "input_players": len(rows),
        "minimum_plays": minimum_plays,
        "excluded": dict(exclusions),
        "n": len(complete),
        "cohort_ids": [row["nfl_id"] for row in complete],
        "feature_correlation": _correlation(feature, outcome),
        "forty_correlation": _correlation([-value for value in forty], outcome),
        "forty_sign": "Negated so faster is larger; regression uses seconds.",
        "partial_correlation": partial,
        "validation": validation,
        "decision": "exploratory_support" if supported else "insufficient_evidence",
        "decision_note": (
            "The planned criteria are met on this explored dataset. Independent validation is still required."
            if supported else "The planned criteria are not met. This does not establish that the feature has no value."
        ),
    }
