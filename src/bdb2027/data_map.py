"""Inspect the competition files and write a compact data map."""
from pathlib import Path

from bdb2027.config import data_root as default_data_root
from bdb2027.files import (
    COMBINE_RESULTS_RELATIVE_PATH,
    COMBINE_TRACKING_RELATIVE_PATH,
    GAMES_RELATIVE_PATH,
    PLAYER_CAREER_SUCCESSES_RELATIVE_PATH,
    PLAYER_PLAY_RELATIVE_PATH,
    PLAYERS_RELATIVE_PATH,
    game_tracking_relative_path,
    read_header,
)
from bdb2027.tables import load_combine_results, load_games, load_player_career_successes, load_players
from bdb2027.tracking import iterate_combine_tracking_rows

_POSITION_TO_GROUP = {
    "WR": "WR",
    "TE": "TE",
    "CB": "DB", "DB": "DB", "FS": "DB", "SS": "DB", "S": "DB", "SAF": "DB",
    "OT": "OL", "OG": "OL", "C": "OL", "G": "OL", "T": "OL", "OL": "OL",
    "DE": "DL", "DT": "DL", "DL": "DL", "NT": "DL", "EDGE": "DL", "OLB": "DL", "ILB": "DL",
}

COMPETITION_SLUG = "nfl-big-data-bowl-2027"
RAW_DIRECTORY = "raw/bdb2027"
GAME_TRACKING_SEASONS = (2023, 2024, 2025)
COMPETITION_FILE_NAMES = tuple(sorted([
    "players.csv",
    "combine_results.csv",
    "combine_tracking.csv",
    "games.csv",
    "player_career_successes.csv",
    "player_play.csv",
    *[f"game_tracking_{season}.csv" for season in GAME_TRACKING_SEASONS],
]))
RELATIVE_PATHS = (
    PLAYERS_RELATIVE_PATH,
    COMBINE_RESULTS_RELATIVE_PATH,
    COMBINE_TRACKING_RELATIVE_PATH,
    GAMES_RELATIVE_PATH,
    PLAYER_CAREER_SUCCESSES_RELATIVE_PATH,
    PLAYER_PLAY_RELATIVE_PATH,
    *[game_tracking_relative_path(season) for season in GAME_TRACKING_SEASONS],
)
REQUIRED_COLUMNS = {
    PLAYERS_RELATIVE_PATH: {"nfl_id", "draft_year", "nfl_position"},
    COMBINE_RESULTS_RELATIVE_PATH: {"nfl_id", "draft_year", "forty"},
    COMBINE_TRACKING_RELATIVE_PATH: {"nfl_id", "event_id", "draft_year", "time", "drill_name", "attempt", "x", "y", "s", "dir"},
    GAMES_RELATIVE_PATH: {"game_id", "season", "season_type"},
    PLAYER_CAREER_SUCCESSES_RELATIVE_PATH: {"nfl_id"},
    PLAYER_PLAY_RELATIVE_PATH: {
        "game_id", "play_id", "nfl_id", "team_abbr", "possession_team", "pass_result",
        "play_nullified_by_penalty", "team_coverage_man_zone", "separation_at_pass_forward", "player_get_off",
    },
}
for _season in GAME_TRACKING_SEASONS:
    REQUIRED_COLUMNS[game_tracking_relative_path(_season)] = {"game_id", "play_id", "nfl_id", "time", "x", "y", "s", "dir"}


def inspect_file(relative_path, data_root_directory=None):
    """Return file existence, size, header, and missing required columns."""
    root = default_data_root(data_root_directory)
    path = root / relative_path
    result = {
        "relative_path": relative_path,
        "exists": path.is_file(),
        "size_bytes": path.stat().st_size if path.is_file() else None,
        "columns": [],
        "missing_columns": sorted(REQUIRED_COLUMNS.get(relative_path, set())),
    }
    if path.is_file():
        result["columns"] = read_header(relative_path, root)
        result["missing_columns"] = sorted(REQUIRED_COLUMNS.get(relative_path, set()) - set(result["columns"]))
    return result


def inspect_competition_files(data_root_directory=None):
    """Return inspection rows for the nine expected competition files."""
    return [inspect_file(path, data_root_directory) for path in RELATIVE_PATHS]


def count_csv_rows(relative_path, data_root_directory=None):
    """Count data rows in one CSV file without loading the rows."""
    root = default_data_root(data_root_directory)
    with (root / relative_path).open("r", encoding="utf-8") as csv_file:
        return max(0, sum(1 for _ in csv_file) - 1)


def small_table_join_report(data_root_directory=None):
    """Return key overlap counts for the four small tables.

    These checks read only players.csv, combine_results.csv, games.csv, and player_career_successes.csv. They do not
    scan the large tracking files or player_play.csv.
    """
    players = load_players(data_root_directory, columns=["draft_year"])
    combine = load_combine_results(data_root_directory, columns=["draft_year"])
    careers = load_player_career_successes(data_root_directory, columns=[])
    games = load_games(data_root_directory, columns=["season"])
    player_ids = set(players)
    combine_ids = set(combine)
    career_ids = set(careers)
    return {
        "players_rows": len(players),
        "combine_results_rows": len(combine),
        "games_rows": len(games),
        "career_rows": len(careers),
        "players_in_combine_results": len(player_ids & combine_ids),
        "players_missing_combine_results": len(player_ids - combine_ids),
        "players_in_career_successes": len(player_ids & career_ids),
        "players_missing_career_successes": len(player_ids - career_ids),
        "seasons": sorted({row["season"] for row in games.values()}),
    }


_CATALOG_TRACKING_COLUMNS = {"drill_name", "nfl_id", "event_id", "draft_year", "attempt"}
_CATALOG_PLAYER_COLUMNS = {"nfl_id", "nfl_position"}


def drill_catalog(data_root_directory=None):
    """Return aggregate Combine drill counts without emitting raw rows or player names."""
    root = default_data_root(data_root_directory)
    if not (root / COMBINE_TRACKING_RELATIVE_PATH).is_file() or not (root / PLAYERS_RELATIVE_PATH).is_file():
        return []
    try:
        header = set(read_header(COMBINE_TRACKING_RELATIVE_PATH, root))
        player_header = set(read_header(PLAYERS_RELATIVE_PATH, root))
    except (StopIteration, OSError):
        return []
    if not _CATALOG_TRACKING_COLUMNS.issubset(header) or not _CATALOG_PLAYER_COLUMNS.issubset(player_header):
        return []
    players = load_players(root, columns=["nfl_position"])
    columns = ["drill_name", "nfl_id", "event_id", "draft_year", "attempt"]
    if "drill_type" in header:
        columns.append("drill_type")
    drills = {}
    for row in iterate_combine_tracking_rows(data_root_directory=root, columns=columns):
        drill_name = row.get("drill_name")
        if not drill_name:
            continue
        bucket = drills.setdefault(drill_name, {"types": set(), "attempts": set(), "players": set(), "groups": set()})
        drill_type = row.get("drill_type")
        if drill_type:
            bucket["types"].add(str(drill_type))
        nfl_id = row.get("nfl_id")
        if nfl_id is not None:
            bucket["players"].add(nfl_id)
            bucket["attempts"].add((nfl_id, row.get("event_id"), row.get("draft_year"), row.get("attempt")))
            pos = (players.get(nfl_id, {}).get("nfl_position") or "").strip().upper()
            if pos:
                bucket["groups"].add(_POSITION_TO_GROUP.get(pos, pos))
    return [
        {
            "drill_name": name,
            "drill_type": ", ".join(sorted(bucket["types"])) or "unknown",
            "attempts": len(bucket["attempts"]),
            "players": len(bucket["players"]),
            "position_groups": sorted(bucket["groups"]),
        }
        for name, bucket in sorted(drills.items())
    ]


def data_map_markdown(inspection_rows, join_report=None, catalog=None):
    """Return a Markdown data map for docs/data-map.md or AGENTS.md."""
    lines = [
        "# Big Data Bowl 2027 data map",
        "",
        "The competition data is licensed CC BY-NC 4.0. Do not commit the CSV files.",
        "",
        "| File | Exists | Size bytes | Missing required columns |",
        "|---|---:|---:|---|",
    ]
    for row in inspection_rows:
        missing = ", ".join(row["missing_columns"]) if row["missing_columns"] else "none"
        size = "" if row["size_bytes"] is None else str(row["size_bytes"])
        lines.append(f"| `{row['relative_path']}` | {row['exists']} | {size} | {missing} |")
    if join_report:
        lines += [
            "",
            "## Small-table key checks",
            "",
        ]
        lines += [f"- {key}: {value}" for key, value in sorted(join_report.items())]
    if catalog:
        lines += [
            "",
            "## Drill catalog",
            "",
            "Aggregate counts only; no raw rows or player names.",
            "",
            "| Drill name | Drill type | Attempts | Players | Position groups |",
            "|---|---|---:|---:|---|",
        ]
        for entry in catalog:
            groups = ", ".join(entry["position_groups"]) or "none"
            lines.append(
                f"| `{entry['drill_name']}` | {entry['drill_type']} | {entry['attempts']} | {entry['players']} | {groups} |"
            )
    lines += [
        "",
        "## Loader rule",
        "",
        "Use `bdb2027.tables` and `bdb2027.tracking`. They stream large CSV files one row at a time.",
        "Select only needed columns and filter early.",
        "",
    ]
    return "\n".join(lines)


def write_data_map(output_path, data_root_directory=None, check_joins=False):
    """Write a Markdown data map and return its path."""
    rows = inspect_competition_files(data_root_directory)
    joins = small_table_join_report(data_root_directory) if check_joins else None
    catalog = drill_catalog(data_root_directory)
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(data_map_markdown(rows, joins, catalog=catalog), encoding="utf-8")
    return output_path
