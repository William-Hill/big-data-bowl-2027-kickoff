"""Build one rookie-season cohort with explicit receiving-yard rules."""
from collections import Counter, defaultdict

from bdb2027.contracts import check_unique_key, checked_number
from bdb2027.tables import iterate_player_play_rows, load_combine_results, load_games, load_players


def build_athleticism_cohort(root, plan):
    """Return complete player rows and source checks for the fixed experiment."""
    players = load_players(root, columns=["draft_year", "nfl_position", "draft_overall_pick"])
    combine = load_combine_results(root, columns=["combine_position", "vertical"])
    games = load_games(root, columns=["season", "season_type"])
    if None in players or None in combine or None in games:
        raise ValueError("Player, Combine, and game keys must be present.")
    if set(players) != set(combine):
        raise ValueError("The player and Combine tables must have identical player keys.")
    candidates = {
        key: row for key, row in players.items()
        if row["nfl_position"] == "WR" and combine[key]["combine_position"] == "WR"
    }
    for row in candidates.values():
        if row["draft_year"] not in {str(year) for year in plan["seasons"]}:
            raise ValueError("Each receiver needs a supported draft class.")
    columns = [
        "nfl_id", "game_id", "play_id", "team_abbr", "possession_team", "route_ran",
        "pass_result", "play_nullified_by_penalty", "target", "rec_yards",
    ]
    seen, excluded_plays, routes, yards = set(), Counter(), Counter(), defaultdict(float)
    explicit_zeros = 0
    for row in iterate_player_play_rows(root, columns=columns, nfl_ids=set(candidates)):
        game = games.get(row["game_id"])
        if game is None:
            raise ValueError("Every selected player-play row must join to a game.")
        identifier = row["nfl_id"]
        if game["season_type"] != "REG" or game["season"] != candidates[identifier]["draft_year"]:
            excluded_plays["outside_rookie_regular_season"] += 1
            continue
        check_unique_key(tuple(row[key] for key in ("game_id", "play_id", "nfl_id")), seen, "Rookie player-play")
        reason = None
        if row["play_nullified_by_penalty"] != "N":
            reason = "nullified_or_unknown_penalty"
        elif not row["team_abbr"] or not row["possession_team"] or row["team_abbr"] != row["possession_team"]:
            reason = "not_known_offense"
        elif row["route_ran"] is None or row["pass_result"] not in {"C", "I", "IN", "S"}:
            reason = "no_eligible_pass_route"
        if reason:
            excluded_plays[reason] += 1
            continue
        value = checked_number(row["rec_yards"], "Receiving yards")
        if value is None:
            if row["target"] == "FALSE" or row["pass_result"] in {"I", "IN", "S"}:
                value = 0.0
                explicit_zeros += 1
            else:
                excluded_plays["unresolved_missing_receiving_yards"] += 1
                continue
        routes[identifier] += 1
        yards[identifier] += value
    cohort, exclusions = [], Counter()
    for identifier, player in sorted(candidates.items()):
        pick = checked_number(player["draft_overall_pick"], "Draft pick")
        vertical = checked_number(combine[identifier]["vertical"], "Vertical jump")
        if pick is not None and (pick <= 0 or not pick.is_integer()):
            raise ValueError("A recorded draft pick must be a positive integer.")
        if vertical is not None and vertical <= 0:
            raise ValueError("A recorded vertical jump must be positive.")
        reason = (
            "missing_draft_pick" if pick is None else
            "missing_vertical" if vertical is None else
            "insufficient_routes" if routes[identifier] < plan["minimum_routes"] else None
        )
        if reason:
            exclusions[reason] += 1
            continue
        cohort.append({
            "nfl_id": identifier, "draft_year": int(player["draft_year"]), "draft_pick": pick,
            "vertical": vertical, "routes": routes[identifier], "receiving_yards": yards[identifier],
            "yards_per_route": yards[identifier] / routes[identifier],
        })
    return cohort, {
        "source_players": len(players), "candidate_receivers": len(candidates),
        "excluded_players": dict(exclusions), "eligible_players": len(cohort),
        "checked_rookie_rows": len(seen), "eligible_routes_before_player_exclusions": sum(routes.values()),
        "modeled_routes": sum(row["routes"] for row in cohort), "explicit_zero_yard_rows": explicit_zeros,
        "excluded_plays": dict(excluded_plays),
        "class_counts": dict(Counter(str(row["draft_year"]) for row in cohort)),
        "checks": [
            "Unique player, Combine, game, and selected rookie player-play keys.",
            "Identical player keys in the player and Combine tables.",
            "All selected player-play rows join to a game.",
            "Finite measurements and explicit missing-yard rules.",
            "The same eligible players enter both model comparisons.",
        ],
    }
