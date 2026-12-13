"""Build the fixed candidate family from streamed competition tables."""
from collections import Counter, defaultdict
from statistics import mean

from bdb2027.contracts import check_unique_key, checked_number
from bdb2027.drill_phases import group_attempt_frames, movement_start_index, phase_summary
from bdb2027.tables import iterate_player_play_rows, load_combine_results, load_games, load_players
from bdb2027.tracking import iterate_combine_tracking_rows

DL_POSITIONS = {"DE", "DT", "NT", "OLB"}
GROUP_POSITIONS = {"DL": DL_POSITIONS, "WR": {"WR"}, "OL": {"T", "G", "C"}}
FEATURE_NAMES = ("top_speed", "early_speed_gain", "speed_at_turn", "speed_gain_after_turn")
MAX_FRAME_GAP_SECONDS = 0.200001


def candidate_family(plan):
    """Expand the recorded plan without reference to outcomes."""
    candidates = []
    for key, features in (
        ("receiver_cut_drills", plan["cut_features"]),
        ("receiver_straight_drills", plan["straight_features"]),
    ):
        for drill, route in plan[key].items():
            for feature in features:
                for context in plan["receiver_contexts"]:
                    candidates.append({
                        "group": "WR", "drill": drill, "feature": feature,
                        "context": context, "route": route if context == "matched_route" else None,
                    })
    for drill in plan["pass_rush_drills"]:
        for feature in plan["pass_rush_features"]:
            candidates.append({"group": "DL", "drill": drill, "feature": feature, "context": "pass_rush", "route": None})
    for drill in plan.get("offensive_line_drills", []):
        for feature in plan["offensive_line_features"]:
            candidates.append({"group": "OL", "drill": drill, "feature": feature, "context": "pass_protection", "route": None})
    for candidate in candidates:
        candidate["id"] = "/".join(candidate[key] for key in ("group", "drill", "feature", "context"))
        candidate["minimum_plays"] = plan["minimum_plays"][candidate["context"]]
    return sorted(candidates, key=lambda item: item["id"])


def _speed_at(frames, instant):
    for left, right in zip(frames, frames[1:], strict=False):
        if left["time"] <= instant <= right["time"]:
            gap = right["time"] - left["time"]
            if not 0 < gap <= MAX_FRAME_GAP_SECONDS:
                return None
            fraction = (instant - left["time"]) / gap
            return left["speed"] + fraction * (right["speed"] - left["speed"])
    return None


def _complete_window(frames, start, end):
    if frames[0]["time"] > start or frames[-1]["time"] < end:
        return False
    return all(
        0 < right["time"] - left["time"] <= MAX_FRAME_GAP_SECONDS
        for left, right in zip(frames, frames[1:], strict=False)
        if left["time"] < end and right["time"] > start
    )


def movement_features(frames):
    """Return four attempt features without a turn requirement for top speed."""
    result = dict.fromkeys(FEATURE_NAMES)
    if len(frames) < 10:
        return result
    result["top_speed"] = max(frame["speed"] for frame in frames)
    start = movement_start_index(frames)
    if start is not None and start > 0:
        instant = frames[start]["time"]
        if _complete_window(frames, instant, instant + 1):
            speed = _speed_at(frames, instant + 1)
            if speed is not None:
                result["early_speed_gain"] = speed - frames[start]["speed"]
    phase = phase_summary(frames)
    result["speed_at_turn"] = phase["speed_at_turn"]
    if phase["valid"] and _complete_window(frames, phase["turn_time"], phase["turn_time"] + 1):
        result["speed_gain_after_turn"] = phase["speed_gain_after_turn"]
    return result


def _checked_tracking(root, candidates, identifiers):
    seen = set()
    rows = iterate_combine_tracking_rows(
        root, columns=["nfl_id", "event_id", "drill_name", "attempt", "time", "s", "dir", "x", "y"],
        nfl_ids=identifiers, drill_names={candidate["drill"] for candidate in candidates},
    )
    for row in rows:
        check_unique_key(tuple(row[key] for key in ("nfl_id", "event_id", "drill_name", "attempt", "time")), seen, "Tracking frame")
        for key in ("s", "dir", "x", "y"):
            checked_number(row[key], key)
        if row["s"] is not None and float(row["s"]) < 0:
            raise ValueError("Speed must be non-negative.")
        yield row


def _features(root, candidates, identifiers):
    attempts = group_attempt_frames(_checked_tracking(root, candidates, identifiers))
    values, counts, audits = defaultdict(lambda: defaultdict(list)), Counter(), {}
    for key, frames in sorted(attempts.items()):
        identifier, _, drill, _ = key
        counts[(drill, identifier)] += 1
        measured = movement_features(frames)
        for feature, value in measured.items():
            if value is not None:
                values[(drill, identifier)][feature].append(value)
        if drill not in audits:
            audits[drill] = {"attempt_key": list(key), "measurements": measured, "frames": frames}
    return values, counts, audits


def _outcomes(root, plan, players):
    games = load_games(root, columns=["season", "season_type"], seasons=plan["seasons"])
    if None in games:
        raise ValueError("Game keys must be present.")
    game_ids = {key for key, value in games.items() if value["season_type"] == "REG"}
    columns = [
        "game_id", "play_id", "nfl_id", "team_abbr", "possession_team", "pass_result",
        "play_nullified_by_penalty", "route_ran", "team_coverage_man_zone", "separation_at_pass_forward", "player_get_off",
    ]
    if plan.get("offensive_line_drills"):
        columns.append("pressure_allowed")
    rows = iterate_player_play_rows(root, columns=columns, nfl_ids=set(players), game_ids=game_ids)
    seen, excluded, sums, counts = set(), Counter(), defaultdict(float), Counter()
    for row in rows:
        check_unique_key(tuple(row[key] for key in ("game_id", "play_id", "nfl_id")), seen, "Player-play")
        if row["play_nullified_by_penalty"] != "N" or row["pass_result"] is None:
            excluded["nullified_or_not_pass"] += 1
            continue
        if row["team_abbr"] is None or row["possession_team"] is None:
            excluded["unknown_side"] += 1
            continue
        identifier = row["nfl_id"]
        position = players[identifier]["nfl_position"]
        offense = row["team_abbr"] == row["possession_team"]
        if position == "WR" and offense and row["route_ran"] is not None:
            outcome = checked_number(row["separation_at_pass_forward"], "Separation")
            contexts = ["all_routes", f"route:{row['route_ran']}"]
            if row["team_coverage_man_zone"] == "MAN_COVERAGE":
                contexts.append("man_coverage")
        elif position in DL_POSITIONS and not offense:
            outcome = checked_number(row["player_get_off"], "Get-off")
            contexts = ["pass_rush"]
        elif position in GROUP_POSITIONS["OL"] and offense:
            flag = row["pressure_allowed"]
            if flag not in {"TRUE", "FALSE", None}:
                raise ValueError("Pressure flags must be TRUE, FALSE, or missing.")
            outcome = None if flag is None else float(flag == "FALSE")
            contexts = ["pass_protection"]
        else:
            excluded["wrong_side_or_no_route"] += 1
            continue
        if outcome is None:
            excluded["missing_outcome"] += 1
            continue
        if outcome < 0:
            raise ValueError("Separation and get-off must be non-negative.")
        if position in DL_POSITIONS:
            outcome = -outcome
        for context in contexts:
            sums[(identifier, context)] += outcome
            counts[(identifier, context)] += 1
    return sums, counts, {"checked_rows": len(seen), "excluded_rows": dict(excluded)}


def build_search_inputs(root, plan):
    """Return all candidate cohorts, with source checks and audit examples."""
    candidates = candidate_family(plan)
    players = load_players(root, columns=["nfl_position", "draft_year"])
    combine = load_combine_results(root, columns=["forty"])
    if None in players or None in combine:
        raise ValueError("Player and Combine keys must be present.")
    allowed = set().union(*(GROUP_POSITIONS[candidate["group"]] for candidate in candidates))
    players = {key: row for key, row in players.items() if row["nfl_position"] in allowed}
    for row in players.values():
        if row["draft_year"] not in {"2023", "2024", "2025"}:
            raise ValueError("The search requires a 2023–2025 draft class.")
    feature_values, attempt_counts, audits = _features(root, candidates, set(players))
    sums, outcome_counts, diagnostics = _outcomes(root, plan, players)
    cohorts, exclusions = {}, {}
    for candidate in candidates:
        cohort, excluded = [], Counter()
        for identifier, player in sorted(players.items()):
            if player["nfl_position"] not in GROUP_POSITIONS[candidate["group"]]:
                continue
            key = (candidate["drill"], identifier)
            if key not in attempt_counts:
                excluded["no_drill"] += 1
                continue
            measurements = feature_values[key].get(candidate["feature"], [])
            context = f"route:{candidate['route']}" if candidate["route"] else candidate["context"]
            count = outcome_counts[(identifier, context)]
            forty = checked_number(combine.get(identifier, {}).get("forty"), "Forty")
            if forty is not None and forty <= 0:
                raise ValueError("Forty must be positive.")
            if not measurements:
                excluded["missing_feature"] += 1
            elif forty is None:
                excluded["missing_forty"] += 1
            elif count < candidate["minimum_plays"]:
                excluded["insufficient_plays"] += 1
            else:
                cohort.append({
                    "nfl_id": identifier, "draft_year": int(player["draft_year"]),
                    "interior": int(player["nfl_position"] in {"DT", "NT"}),
                    "is_tackle": int(player["nfl_position"] == "T"),
                    "is_center": int(player["nfl_position"] == "C"),
                    "forty": forty, "feature": mean(measurements),
                    "outcome": sums[(identifier, context)] / count, "plays": count,
                    "feature_attempts": len(measurements),
                })
        cohorts[candidate["id"]] = cohort
        exclusions[candidate["id"]] = dict(excluded)
    return {"candidates": candidates, "cohorts": cohorts, "exclusions": exclusions, "diagnostics": diagnostics, "audits": audits}
