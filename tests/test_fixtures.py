"""Tests for the richer deterministic synthetic fixture generator."""
from bdb2027.fixtures import (
    DB_TRANSITION_DRILL,
    DB_W_DRILL,
    PASS_RUSH_DRILL,
    WR_GAUNTLET_DRILL,
    write_fixture_root,
)
from bdb2027.tables import iterate_player_play_rows, load_combine_results, load_games, load_players
from bdb2027.tracking import iterate_game_tracking_rows
from bdb2027.web.service import ExperimentService


def test_fixture_has_60_fictional_players_across_five_groups(bdb2027_data_root):
    players = load_players(bdb2027_data_root)
    combine = load_combine_results(bdb2027_data_root)
    assert len(players) == 60
    assert all(row["display_name"].startswith("Test Player ") for row in players.values())
    groups = {row["combine_position"] for row in combine.values()}
    assert groups == {"DL", "WR", "TE", "DB", "OL"}


def test_fixture_is_deterministic_and_compact(tmp_path):
    root_a = write_fixture_root(tmp_path / "a")
    root_b = write_fixture_root(tmp_path / "b")
    dir_a = root_a / "raw" / "bdb2027"
    dir_b = root_b / "raw" / "bdb2027"
    total_bytes = 0
    for path_a in sorted(dir_a.iterdir()):
        content_a = path_a.read_bytes()
        content_b = (dir_b / path_a.name).read_bytes()
        assert content_a == content_b
        total_bytes += len(content_a)
    assert total_bytes < 2 * 1024 * 1024


def test_fixture_includes_2023_to_2025_games_and_nontrivial_effects(bdb2027_data_root):
    games = load_games(bdb2027_data_root)
    assert {row["season"] for row in games.values()} == {"2023", "2024", "2025"}

    service = ExperimentService(bdb2027_data_root)
    drills = set(service.options()["drills"])
    assert {PASS_RUSH_DRILL, WR_GAUNTLET_DRILL, DB_W_DRILL, DB_TRANSITION_DRILL}.issubset(drills)

    rush = service.run(drill_name=PASS_RUSH_DRILL, outcome_name="mean_player_get_off")
    assert rush["report"]["feature"]["rows"] >= 10
    assert rush["report"]["feature"]["correlation"] < -0.3
    assert rush["report"]["feature"]["interval_95"] is not None

    wr = service.run(drill_name=WR_GAUNTLET_DRILL, outcome_name="mean_separation_at_pass_forward")
    assert wr["report"]["feature"]["rows"] >= 20
    assert wr["report"]["feature"]["correlation"] > 0.3
    assert wr["report"]["feature"]["interval_95"] is not None


def test_fixture_player_play_ids_align_with_game_tracking_for_all_seasons(bdb2027_data_root):
    game_plays = {
        (row["game_id"], row["play_id"])
        for row in iterate_player_play_rows(bdb2027_data_root, columns=["game_id", "play_id"])
    }
    for season in (2023, 2024, 2025):
        frames = list(iterate_game_tracking_rows(season, bdb2027_data_root, game_plays=game_plays))
        assert frames, f"Expected game tracking frames matching player_play for season {season}"
