"""Write the fixed receiver study's known-answer synthetic inputs."""
import argparse
import csv
from pathlib import Path


def synthetic_receivers():
    """Return independent predictors and an exactly linear outcome."""
    rows = []
    for index in range(24):
        forty = 4.3 + (index % 6) * 0.08
        feature = 2.0 + (index // 6) * 0.6
        rows.append({
            "nfl_id": str(index + 1), "forty": forty, "feature": feature,
            "separation": 1 + 0.5 * forty + 0.7 * feature,
            "plays": 24, "position": "WR",
        })
    return rows


def _write(path, rows):
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def write_receiver_fixture(root):
    """Write fictional inputs without replacing an existing dataset."""
    destination = Path(root) / "raw/bdb2027"
    destination.mkdir(parents=True, exist_ok=False)
    receivers = synthetic_receivers()
    players, combine, frames, plays = [], [], [], []
    for row in receivers:
        players.append({"nfl_id": row["nfl_id"], "nfl_position": row["position"], "draft_year": 2023})
        combine.append({"nfl_id": row["nfl_id"], "forty": row["forty"], "draft_year": 2023})
        for index, heading in enumerate([0, 0, 45, 90, 90]):
            frames.append({
                "nfl_id": row["nfl_id"], "event_id": "combine", "drill_name": "COMEBACK_ROUTE_RIGHT",
                "attempt": 1, "time": index / 10, "s": row["feature"], "dir": heading,
                "entity_type": "PLAYER", "draft_year": 2023, "x": index, "y": index,
            })
        for index in range(row["plays"]):
            plays.append({
                "nfl_id": row["nfl_id"], "game_id": "game", "play_id": index,
                "team_abbr": "A", "possession_team": "A", "pass_result": "C",
                "play_nullified_by_penalty": "N", "route_ran": "IN",
                "separation_at_pass_forward": row["separation"],
            })
    first = plays[0]
    plays += [
        {**first, "play_id": "penalty", "play_nullified_by_penalty": "Y", "separation_at_pass_forward": 99},
        {**first, "play_id": "run", "pass_result": "NA", "separation_at_pass_forward": 99},
        {**first, "play_id": "no-route", "route_ran": "NA", "separation_at_pass_forward": 99},
        {**first, "play_id": "defense", "possession_team": "B", "separation_at_pass_forward": 99},
        {**first, "play_id": "no-separation", "separation_at_pass_forward": ""},
        {**first, "play_id": "penalty-no-route", "play_nullified_by_penalty": "Y", "route_ran": "NA"},
        {**first, "game_id": "preseason", "separation_at_pass_forward": 99},
    ]
    games = [
        {"game_id": "game", "season": 2023, "season_type": "REG"},
        {"game_id": "preseason", "season": 2023, "season_type": "PRE"},
    ]
    for name, rows in (
        ("players", players), ("combine_results", combine), ("games", games),
        ("combine_tracking", frames), ("player_play", plays),
    ):
        _write(destination / f"{name}.csv", rows)
    return destination


def main():
    """Create a receiver-study fixture from the command line."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root", type=Path, required=True, help="separate synthetic data root")
    arguments = parser.parse_args()
    try:
        print(write_receiver_fixture(arguments.data_root))
    except FileExistsError:
        parser.error("data root already contains a raw/bdb2027 directory; choose a new fixture root")


if __name__ == "__main__":
    main()
