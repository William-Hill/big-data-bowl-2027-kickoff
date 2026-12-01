"""Build a first exploratory link between Combine movement and player_play outcomes.

This module gives attendees a transparent starting point. It reports sample size and correlation only. It does not
establish causation, control for position or role, or replace a competition-grade analysis.
"""
import csv
import math
from collections import defaultdict
from pathlib import Path

from bdb2027.drill_phases import attempt_summaries, player_feature_summary
from bdb2027.features import feature_required_columns
from bdb2027.outcomes import outcome_registry, outcome_required_columns
from bdb2027.tables import iterate_player_play_rows, load_games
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


def float_or_none(value):
    """Return a finite float, or None for a missing or invalid value."""
    if value is None:
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


def regular_season_game_ids(data_root_directory=None, seasons=None):
    """Return regular-season game ids."""
    games = load_games(data_root_directory, columns=["season", "season_type"], seasons=seasons)
    return frozenset(game_id for game_id, row in games.items() if row.get("season_type") == "REG")


def summarize_player_play(data_root_directory=None, seasons=None):
    """Return opportunity-normalized player_play outcomes keyed by nfl_id.

    Evaluates every outcome registered in `bdb2027.outcomes` and reports its
    opportunity count alongside the mean. Rows from non-regular-season games and
    penalty-nullified plays are excluded.
    """
    columns = [
        "game_id", "play_id", "nfl_id", "team_abbr", "possession_team", "pass_result",
        "play_nullified_by_penalty", "team_coverage_man_zone", "separation_at_pass_forward", "player_get_off",
    ]
    for extra in outcome_required_columns():
        if extra not in columns:
            columns.append(extra)
    registry = outcome_registry()
    regular_games = regular_season_game_ids(data_root_directory, seasons)
    summaries = defaultdict(lambda: defaultdict(float))
    rows = iterate_player_play_rows(data_root_directory, columns=columns, game_ids=regular_games)
    for row in rows:
        if row.get("play_nullified_by_penalty") == "Y":
            continue
        nfl_id = row["nfl_id"]
        outcome = summaries[nfl_id]
        outcome["player_play_rows"] += 1
        if row.get("pass_result") is not None:
            outcome["pass_play_rows"] += 1
        if row.get("team_coverage_man_zone") == "ZONE_COVERAGE":
            outcome["zone_coverage_rows"] += 1
        if row.get("team_coverage_man_zone") == "MAN_COVERAGE":
            outcome["man_coverage_rows"] += 1

        counted_columns = set()
        for outcome_id, spec in registry.items():
            value = spec["extract"](row)
            if value is not None:
                outcome[f"{outcome_id}__count"] += 1
                outcome[f"{outcome_id}__sum"] += value
                count_col = spec["count_column"]
                if count_col not in counted_columns:
                    outcome[count_col] += 1
                    counted_columns.add(count_col)

    result = {}
    for nfl_id, outcome in summaries.items():
        row = {
            "player_play_rows": int(outcome.get("player_play_rows", 0)),
            "pass_play_rows": int(outcome.get("pass_play_rows", 0)),
            "zone_coverage_rows": int(outcome.get("zone_coverage_rows", 0)),
            "man_coverage_rows": int(outcome.get("man_coverage_rows", 0)),
        }
        for outcome_id, spec in registry.items():
            count_col = spec["count_column"]
            outcome_count = int(outcome.get(f"{outcome_id}__count", 0))
            total = outcome.get(f"{outcome_id}__sum", 0.0)
            row[count_col] = int(outcome.get(count_col, 0))
            row[outcome_id] = None if outcome_count == 0 else total / outcome_count
        result[nfl_id] = row
    return result


def drill_feature_rows(drill_name, data_root_directory=None, draft_years=None):
    """Return player-level movement features for one Combine drill."""
    columns = ["nfl_id", "event_id", "drill_name", "attempt", "time", "x", "y", "s", "dir"]
    for extra in feature_required_columns():
        if extra not in columns:
            columns.append(extra)
    rows = iterate_combine_tracking_rows(data_root_directory, columns=columns, draft_years=draft_years, drill_names={drill_name})
    return player_feature_summary(attempt_summaries(rows))


def join_feature_rows(feature_rows, outcome_rows, combine_rows):
    """Join player features, registered outcomes, and stopwatch measurements by nfl_id."""
    registry = outcome_registry()
    joined = []
    for feature in feature_rows:
        nfl_id = feature["nfl_id"]
        outcomes = outcome_rows.get(nfl_id, {})
        combine = combine_rows.get(nfl_id, {})
        entry = {
            **feature,
            "forty": None if combine.get("forty") is None else float(combine["forty"]),
            "player_play_rows": outcomes.get("player_play_rows", 0),
            "pass_play_rows": outcomes.get("pass_play_rows", 0),
            "zone_coverage_rows": outcomes.get("zone_coverage_rows", 0),
            "man_coverage_rows": outcomes.get("man_coverage_rows", 0),
        }
        for outcome_id, spec in registry.items():
            count_col = spec["count_column"]
            entry[count_col] = outcomes.get(count_col, 0)
            entry[outcome_id] = outcomes.get(outcome_id)
        joined.append(entry)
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


def fisher_z_interval(correlation, rows, controls=0):
    """Return a 95 percent Fisher-z interval for a Pearson or partial correlation."""
    degrees = rows - 3 - controls
    if correlation is None or degrees < 1 or abs(correlation) >= 1.0:
        return None
    z_score = math.atanh(correlation)
    half_width = 1.96 / math.sqrt(degrees)
    return math.tanh(z_score - half_width), math.tanh(z_score + half_width)


def partial_correlation(triples):
    """Return (partial r of x and y controlling for z, row count) for complete triples."""
    clean = [(float(x), float(y), float(z)) for x, y, z in triples if x is not None and y is not None and z is not None]
    count = len(clean)
    if count < 4:
        return None, count
    r_xy, _ = pearson_correlation([(x, y) for x, y, _ in clean])
    r_xz, _ = pearson_correlation([(x, z) for x, _, z in clean])
    r_yz, _ = pearson_correlation([(y, z) for _, y, z in clean])
    if r_xy is None or r_xz is None or r_yz is None:
        return None, count
    denom_sq = (1.0 - r_xz ** 2) * (1.0 - r_yz ** 2)
    if denom_sq <= 0.0:
        return None, count
    value = (r_xy - r_xz * r_yz) / math.sqrt(denom_sq)
    return max(-1.0, min(1.0, value)), count


def first_link_report(joined_rows, feature_name="mean_speed_gain_after_turn", outcome_name="mean_player_get_off"):
    """Return sample sizes and correlations for a movement feature and the forty-yard dash."""
    feature_pairs = [(row.get(feature_name), row.get(outcome_name)) for row in joined_rows]
    forty_pairs = [(None if row.get("forty") is None else -row["forty"], row.get(outcome_name)) for row in joined_rows]
    partial_triples = [
        (row.get(feature_name), row.get(outcome_name), None if row.get("forty") is None else -row["forty"])
        for row in joined_rows
    ]
    feature_correlation, feature_n = pearson_correlation(feature_pairs)
    forty_correlation, forty_n = pearson_correlation(forty_pairs)
    partial_r, partial_n = partial_correlation(partial_triples)
    return {
        "feature_name": feature_name,
        "outcome_name": outcome_name,
        "feature": {
            "correlation": feature_correlation,
            "rows": feature_n,
            "interval_95": fisher_z_interval(feature_correlation, feature_n),
        },
        "forty_baseline": {
            "correlation": forty_correlation,
            "rows": forty_n,
            "interval_95": fisher_z_interval(forty_correlation, forty_n),
            "sign": "negated so faster is larger",
        },
        "feature_given_forty": {
            "correlation": partial_r,
            "rows": partial_n,
            "interval_95": fisher_z_interval(partial_r, partial_n, controls=1),
            "control": "forty",
        },
        "players": len(joined_rows),
        "warning": "Exploratory correlation only. Inspect position, role, opportunity count, and missing data.",
    }
