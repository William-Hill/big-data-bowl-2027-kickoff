"""Build a first exploratory link between Combine movement and player_play outcomes.

This module gives attendees a transparent starting point. It reports sample size and correlation only. It does not
establish causation, control for position or role, or replace a competition-grade analysis.
"""
import csv
import math
from collections import Counter, defaultdict
from pathlib import Path

from bdb2027.drill_phases import attempt_summaries, player_feature_summary
from bdb2027.tables import iterate_player_play_rows
from bdb2027.tracking import iterate_combine_tracking_rows

MINIMUM_CORRELATION_ROWS = 3


def pearson_correlation(pairs):
    """Return (correlation, row count) for non-missing numeric pairs, or (None, count)."""
    clean = [(float(x), float(y)) for x, y in pairs if x is not None and y is not None]
    if len(clean) < MINIMUM_CORRELATION_ROWS:
        return None, len(clean)
    xs, ys = zip(*clean, strict=True)
    mean_x = sum(xs) / len(xs)
    mean_y = sum(ys) / len(ys)
    numerator = sum((x - mean_x) * (y - mean_y) for x, y in clean)
    denominator_x = math.sqrt(sum((x - mean_x) ** 2 for x in xs))
    denominator_y = math.sqrt(sum((y - mean_y) ** 2 for y in ys))
    if denominator_x == 0 or denominator_y == 0:
        return None, len(clean)
    return numerator / (denominator_x * denominator_y), len(clean)


def summarize_player_play(data_root_directory=None, seasons=None):
    """Return simple player_play outcome counts keyed by nfl_id.

    The function scans player_play.csv once and keeps only aggregate counts. Extend these outcomes after you choose a
    football question.
    """
    columns = ["game_id", "play_id", "nfl_id", "pass_result", "team_coverage_man_zone"]
    summaries = defaultdict(Counter)
    rows = iterate_player_play_rows(data_root_directory, columns=columns, seasons=seasons)
    for row in rows:
        nfl_id = row["nfl_id"]
        summaries[nfl_id]["player_play_rows"] += 1
        if row.get("pass_result") is not None:
            summaries[nfl_id]["pass_play_rows"] += 1
        if row.get("team_coverage_man_zone") == "ZONE_COVERAGE":
            summaries[nfl_id]["zone_coverage_rows"] += 1
        if row.get("team_coverage_man_zone") == "MAN_COVERAGE":
            summaries[nfl_id]["man_coverage_rows"] += 1
    return {nfl_id: dict(counts) for nfl_id, counts in summaries.items()}


def drill_feature_rows(drill_name, data_root_directory=None, draft_years=None):
    """Return player-level movement features for one Combine drill."""
    columns = ["nfl_id", "event_id", "drill_name", "attempt", "time", "s", "dir"]
    rows = iterate_combine_tracking_rows(data_root_directory, columns=columns, draft_years=draft_years, drill_names={drill_name})
    return player_feature_summary(attempt_summaries(rows))


def join_feature_rows(feature_rows, outcome_rows, combine_rows):
    """Join player features, simple outcomes, and stopwatch measurements by nfl_id."""
    joined = []
    for feature in feature_rows:
        nfl_id = feature["nfl_id"]
        outcomes = outcome_rows.get(nfl_id, {})
        combine = combine_rows.get(nfl_id, {})
        joined.append({
            **feature,
            "forty": None if combine.get("forty") is None else float(combine["forty"]),
            "player_play_rows": outcomes.get("player_play_rows", 0),
            "pass_play_rows": outcomes.get("pass_play_rows", 0),
            "zone_coverage_rows": outcomes.get("zone_coverage_rows", 0),
            "man_coverage_rows": outcomes.get("man_coverage_rows", 0),
        })
    return joined


def write_joined_csv(rows, output_path):
    """Write joined rows to a CSV file."""
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = sorted({name for row in rows for name in row}) if rows else []
    with output_path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    return output_path


def first_link_report(joined_rows, feature_name="mean_speed_gain_after_turn", outcome_name="zone_coverage_rows"):
    """Return sample sizes and correlations for a movement feature and the forty-yard dash."""
    feature_pairs = [(row.get(feature_name), row.get(outcome_name)) for row in joined_rows]
    forty_pairs = [(None if row.get("forty") is None else -row["forty"], row.get(outcome_name)) for row in joined_rows]
    feature_correlation, feature_n = pearson_correlation(feature_pairs)
    forty_correlation, forty_n = pearson_correlation(forty_pairs)
    return {
        "feature_name": feature_name,
        "outcome_name": outcome_name,
        "feature": {"correlation": feature_correlation, "rows": feature_n},
        "forty_baseline": {"correlation": forty_correlation, "rows": forty_n, "sign": "negated so faster is larger"},
        "players": len(joined_rows),
        "warning": "Exploratory correlation only. Report uncertainty and inspect position, role, and missing data.",
    }
