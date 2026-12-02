"""Tests for tracking loaders."""
import pytest

from bdb2027 import tracking
from bdb2027.fixtures import FIRST_PLAY, GAME_2023, ROOKIE_A, ROOKIE_B, ROOKIE_C, SECOND_PLAY, VETERAN


def test_combine_tracking_keeps_player_rows_by_default(bdb2027_data_root):
    rows = list(tracking.iterate_combine_tracking_rows(bdb2027_data_root))
    assert len(rows) > 1000
    assert {row["entity_type"] for row in rows} == {tracking.ENTITY_TYPE_PLAYER}


def test_combine_ball_rows_need_an_explicit_entity_filter(bdb2027_data_root):
    rows = list(tracking.iterate_combine_tracking_rows(bdb2027_data_root, columns=["nfl_id", "drill_type"],
                                                       entity_types={tracking.ENTITY_TYPE_BALL}))
    assert rows == [{"nfl_id": ROOKIE_B, "drill_type": "SKILL_DRILLS_WR"}]


def test_combine_tracking_filters_drill_and_year(bdb2027_data_root):
    rows = list(tracking.iterate_combine_tracking_rows(
        bdb2027_data_root, columns=["nfl_id", "draft_year", "drill_name"], draft_years={2023}, drill_names={"DB_W_DRILL"}
    ))
    assert rows
    assert all(row["draft_year"] == "2023" and row["drill_name"] == "DB_W_DRILL" for row in rows)


def test_game_tracking_filters_by_player_and_play(bdb2027_data_root):
    rows = tracking.iterate_game_tracking_rows(2023, bdb2027_data_root, columns=["x"], nfl_ids={ROOKIE_A},
                                               play_ids={FIRST_PLAY})
    assert list(rows) == [{"x": "30.0"}, {"x": "30.1"}]


def test_game_tracking_filters_by_game_play_pairs(bdb2027_data_root):
    rows = tracking.iterate_game_tracking_rows(2023, bdb2027_data_root, columns=["nfl_id"],
                                               game_plays={(float(GAME_2023), int(SECOND_PLAY))})
    assert list(rows) == [{"nfl_id": VETERAN}]


def test_iterate_all_game_tracking_rows_adds_season(bdb2027_data_root):
    rows = list(tracking.iterate_all_game_tracking_rows(bdb2027_data_root, columns=["nfl_id"]))
    assert [(row["season"], row["nfl_id"]) for row in rows] == [
        (2023, ROOKIE_A), (2023, ROOKIE_A), (2023, VETERAN), (2024, ROOKIE_B), (2025, ROOKIE_C)
    ]


def test_game_tracking_refuses_bad_arguments(bdb2027_data_root):
    with pytest.raises(ValueError):
        tracking.iterate_game_tracking_rows(2019, bdb2027_data_root)
    with pytest.raises(TypeError, match="collection"):
        tracking.iterate_game_tracking_rows(2023, bdb2027_data_root, nfl_ids=ROOKIE_A)
