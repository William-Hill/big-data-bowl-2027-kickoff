"""Tests for the optional Parquet columnar cache."""
import pytest

from bdb2027 import cache, files, tables, tracking
from bdb2027.fixtures import FIRST_PLAY, GAME_2023, ROOKIE_A, SECOND_PLAY
from bdb2027.web.service import ExperimentService

pytestmark = pytest.mark.skipif(not cache.pyarrow_available(), reason="pyarrow optional extra not installed")


def test_build_cache_partitions_game_tracking_by_season(bdb2027_data_root):
    written = cache.build_cache(bdb2027_data_root)
    assert len(written) == 9
    for season in files.GAME_TRACKING_SEASONS:
        partition = bdb2027_data_root / "cache" / "game_tracking" / f"season={season}" / "part-0.parquet"
        assert partition.is_file()
    assert (bdb2027_data_root / "cache" / "combine_tracking.parquet").is_file()


def test_csv_and_parquet_cache_return_identical_rows(bdb2027_data_root):
    csv_players = tables.load_players(bdb2027_data_root)
    csv_combine = tables.load_combine_results(bdb2027_data_root)
    csv_player_play = list(
        tables.iterate_player_play_rows(bdb2027_data_root, columns=["game_id", "nfl_id", "player_get_off"], seasons={2023})
    )
    csv_combine_tracking = list(
        tracking.iterate_combine_tracking_rows(
            bdb2027_data_root, columns=["nfl_id", "drill_name", "s"], drill_names={"PASS_RUSH_DRILL"}
        )
    )
    csv_game_tracking = list(
        tracking.iterate_game_tracking_rows(
            2023, bdb2027_data_root, columns=["x", "s"], nfl_ids={ROOKIE_A}, play_ids={FIRST_PLAY}
        )
    )
    csv_game_pairs = list(
        tracking.iterate_game_tracking_rows(
            2023, bdb2027_data_root, columns=["nfl_id"], game_plays={(GAME_2023, SECOND_PLAY)}
        )
    )
    csv_all_tracking = list(tracking.iterate_all_game_tracking_rows(bdb2027_data_root, columns=["nfl_id"]))
    csv_experiment = ExperimentService(bdb2027_data_root).run()

    cache.build_cache(bdb2027_data_root)

    assert tables.load_players(bdb2027_data_root) == csv_players
    assert tables.load_combine_results(bdb2027_data_root) == csv_combine
    assert list(
        tables.iterate_player_play_rows(bdb2027_data_root, columns=["game_id", "nfl_id", "player_get_off"], seasons={2023})
    ) == csv_player_play
    assert list(
        tracking.iterate_combine_tracking_rows(
            bdb2027_data_root, columns=["nfl_id", "drill_name", "s"], drill_names={"PASS_RUSH_DRILL"}
        )
    ) == csv_combine_tracking
    assert list(
        tracking.iterate_game_tracking_rows(
            2023, bdb2027_data_root, columns=["x", "s"], nfl_ids={ROOKIE_A}, play_ids={FIRST_PLAY}
        )
    ) == csv_game_tracking
    assert list(
        tracking.iterate_game_tracking_rows(
            2023, bdb2027_data_root, columns=["nfl_id"], game_plays={(GAME_2023, SECOND_PLAY)}
        )
    ) == csv_game_pairs
    assert list(tracking.iterate_all_game_tracking_rows(bdb2027_data_root, columns=["nfl_id"])) == csv_all_tracking
    assert ExperimentService(bdb2027_data_root).run() == csv_experiment


def test_loaders_fall_back_to_csv_when_pyarrow_unavailable(bdb2027_data_root, monkeypatch):
    cache.build_cache(bdb2027_data_root)
    monkeypatch.setattr(files, "pyarrow_available", lambda: False)
    players = tables.load_players(bdb2027_data_root)
    assert ROOKIE_A in players


def test_stale_cache_falls_back_to_updated_csv(bdb2027_data_root):
    cache.build_cache(bdb2027_data_root)
    players_csv = bdb2027_data_root / files.PLAYERS_RELATIVE_PATH
    updated = players_csv.read_text(encoding="utf-8").replace("Test Player 001", "Test Updated Player 001")
    players_csv.write_text(updated, encoding="utf-8")
    players = tables.load_players(bdb2027_data_root)
    assert players[ROOKIE_A]["display_name"] == "Test Updated Player 001"


def test_cache_preserves_raw_na_filter_and_empty_projection(bdb2027_data_root):
    csv_na = list(
        files.iterate_selected_rows(
            files.COMBINE_RESULTS_RELATIVE_PATH,
            columns=["nfl_id", "forty"],
            filters={"forty": {"NA"}},
            data_root_directory=bdb2027_data_root,
        )
    )
    csv_empty_cols = list(tables.iterate_player_play_rows(bdb2027_data_root, columns=[]))

    cache.build_cache(bdb2027_data_root)

    parquet_na = list(
        files.iterate_selected_rows(
            files.COMBINE_RESULTS_RELATIVE_PATH,
            columns=["nfl_id", "forty"],
            filters={"forty": {"NA"}},
            data_root_directory=bdb2027_data_root,
        )
    )
    parquet_empty_cols = list(tables.iterate_player_play_rows(bdb2027_data_root, columns=[]))

    assert len(csv_na) >= 1
    assert parquet_na == csv_na
    assert len(csv_empty_cols) >= 1
    assert parquet_empty_cols == csv_empty_cols
