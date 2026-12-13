"""Create a synthetic example with a known added vertical-jump signal."""
import csv
import math
from pathlib import Path


def _write(path, rows):
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def write_athleticism_fixture(root, duplicate=False):
    """Write 72 fictional players and their rookie routes."""
    destination = Path(root) / "raw/bdb2027"
    destination.mkdir(parents=True, exist_ok=True)
    players, combine, games, plays = [], [], [], []
    for year in (2023, 2024, 2025):
        game_id = f"fixture-{year}"
        games.append({"game_id": game_id, "season": year, "season_type": "REG"})
        for index in range(24):
            identifier = str(year * 100 + index)
            pick, vertical = 10 + (index // 4) * 30, 28 + (index % 4) * 3
            outcome = 2 - 0.15 * math.log(pick) + 0.08 * (vertical - 28) + 0.02 * math.sin(index + year)
            players.append({"nfl_id": identifier, "draft_year": year, "nfl_position": "WR", "draft_overall_pick": pick})
            combine.append({"nfl_id": identifier, "combine_position": "WR", "vertical": vertical})
            for play in range(62):
                plays.append({
                    "nfl_id": identifier, "game_id": game_id, "play_id": str(play),
                    "team_abbr": "FIX", "possession_team": "FIX", "route_ran": "GO",
                    "pass_result": "I" if play == 61 else "C", "play_nullified_by_penalty": "N",
                    "target": "FALSE" if play == 60 else "TRUE", "rec_yards": outcome if play < 60 else "NA",
                })
    if duplicate:
        plays.append(plays[0])
    for name, rows in (
        ("players", players), ("combine_results", combine), ("games", games), ("player_play", plays),
    ):
        _write(destination / f"{name}.csv", rows)
    return destination
