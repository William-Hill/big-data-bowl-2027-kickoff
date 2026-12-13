"""Build the workshop cohort with explicit row contracts and exclusions."""
import math
from collections import Counter, defaultdict

from bdb2027.drill_phases import attempt_key, attempt_summaries, group_attempt_frames, player_feature_summary
from bdb2027.tables import iterate_player_play_rows, load_combine_results, load_games, load_players
from bdb2027.tracking import iterate_combine_tracking_rows


def _number(value, label):
    if value is None:
        return None
    number = float(value)
    if not math.isfinite(number):
        raise ValueError(f"{label} must be finite or missing.")
    return number


def _check_key(key, seen, label):
    if any(value is None or value == "" for value in key) or key in seen:
        raise ValueError(f"{label} keys must be present and unique.")
    seen.add(key)


def _tracking(data_root, plan, players):
    seen = set()
    columns = ["nfl_id", "event_id", "drill_name", "attempt", "time", "s", "dir", "x", "y"]
    rows = iterate_combine_tracking_rows(
        data_root, columns=columns, nfl_ids=set(players), drill_names={plan["drill"]},
    )
    for row in rows:
        _check_key(tuple(row[key] for key in ("nfl_id", "event_id", "drill_name", "attempt", "time")), seen, "Tracking frame")
        for key in ("s", "dir", "x", "y"):
            _number(row[key], key)
        if row["s"] is not None and float(row["s"]) < 0:
            raise ValueError("Speed must be non-negative.")
        yield row


def _outcomes(data_root, plan, identifiers):
    games = load_games(data_root, columns=["season", "season_type"], seasons=plan["seasons"])
    if None in games:
        raise ValueError("Game keys must be present.")
    game_ids = {key for key, row in games.items() if row["season_type"] == "REG"}
    columns = [
        "nfl_id", "game_id", "play_id", "team_abbr", "possession_team", "pass_result",
        "play_nullified_by_penalty", "route_ran", "separation_at_pass_forward",
    ]
    rows = iterate_player_play_rows(data_root, columns=columns, nfl_ids=identifiers, game_ids=game_ids)
    seen, totals, counts, excluded = set(), defaultdict(float), Counter(), Counter()
    for row in rows:
        _check_key(tuple(row[key] for key in ("game_id", "play_id", "nfl_id")), seen, "Player-play")
        separation = _number(row["separation_at_pass_forward"], "Separation")
        if separation is not None and separation < 0:
            raise ValueError("Separation must be non-negative.")
        if row["play_nullified_by_penalty"] != "N":
            excluded["nullified_or_unknown_penalty"] += 1
        elif not row["team_abbr"] or not row["possession_team"] or row["team_abbr"] != row["possession_team"]:
            excluded["not_known_offense"] += 1
        elif row["pass_result"] is None or row["route_ran"] is None:
            excluded["no_pass_or_recorded_route"] += 1
        elif separation is None:
            excluded["missing_separation"] += 1
        else:
            totals[row["nfl_id"]] += separation
            counts[row["nfl_id"]] += 1
    return totals, counts, {
        "regular_season_player_play_rows": len(seen),
        "eligible_plays": sum(counts.values()),
        "excluded_plays": dict(excluded),
        "unique_player_play_keys": True,
    }


def build_cohort(data_root, plan):
    """Return player rows, source diagnostics, and one detector audit example."""
    players = load_players(data_root, columns=["nfl_position", "draft_year"])
    if None in players:
        raise ValueError("Player keys must be present.")
    players = {key: row for key, row in players.items() if row["nfl_position"] == plan["position"]}
    tracking = list(_tracking(data_root, plan, players))
    attempts = attempt_summaries(tracking)
    feature_rows = player_feature_summary(attempts)
    identifiers = {row["nfl_id"] for row in feature_rows}
    combine = load_combine_results(data_root, columns=["forty"])
    if None in combine:
        raise ValueError("Combine-result keys must be present.")
    totals, counts, diagnostics = _outcomes(data_root, plan, identifiers)
    joined = []
    for row in feature_rows:
        identifier = row["nfl_id"]
        joined.append({
            "nfl_id": identifier,
            "position": players[identifier]["nfl_position"],
            "draft_year": players[identifier]["draft_year"],
            "feature": row[plan["feature"]],
            "forty": _number(combine.get(identifier, {}).get("forty"), "Forty time"),
            "separation": totals[identifier] / counts[identifier] if counts[identifier] else None,
            "plays": counts[identifier],
            "attempts": row["attempts"],
            "valid_attempts": row["valid_attempts"],
        })
    valid = [row for row in attempts if row["valid"]]
    audit_frames = []
    if valid:
        audit_key = attempt_key(valid[0])
        audit_frames = group_attempt_frames(row for row in tracking if attempt_key(row) == audit_key)[audit_key]
    diagnostics.update({
        "position": plan["position"], "players_in_position": len(players),
        "players_with_drill": len(joined), "attempts": len(attempts), "valid_attempts": len(valid),
        "invalid_attempts": len(attempts) - len(valid),
        "unique_tracking_frame_keys": True,
        "first_valid_attempt": valid[0] if valid else None,
        "first_valid_frames": audit_frames,
        "feature_semantics_verified": False,
        "feature_note": "Inspect the detected turn against the intended drill phase before a football interpretation.",
    })
    return joined, diagnostics
