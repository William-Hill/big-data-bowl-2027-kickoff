"""Tests for memory-efficient CSV row access."""
import pytest

from bdb2027 import files
from bdb2027.fixtures import FIRST_PLAY, GAME_2023, ROOKIE_A, VETERAN
from bdb2027.io import DataFileError, data_file_path


def test_game_tracking_relative_path_names_the_season_file():
    assert files.game_tracking_relative_path(2024) == "raw/bdb2027/game_tracking_2024.csv"
    with pytest.raises(ValueError, match="2022"):
        files.game_tracking_relative_path(2022)


def test_read_header_returns_column_names(bdb2027_data_root):
    assert files.read_header(files.GAMES_RELATIVE_PATH, bdb2027_data_root)[:2] == ["game_id", "game_key"]


def test_text_values_turns_integers_and_whole_floats_into_text():
    assert files.text_values([50001, "50002", 2023.0]) == frozenset({"50001", "50002", "2023"})


@pytest.mark.parametrize("single_value", ["56040", 56040, 2023.0, b"56040"])
def test_text_values_refuses_one_value(single_value):
    with pytest.raises(TypeError, match="collection"):
        files.text_values(single_value)


def test_iterate_selected_rows_matches_filters_and_selects_columns(bdb2027_data_root):
    rows = files.iterate_selected_rows(files.PLAYER_PLAY_RELATIVE_PATH, columns=["nfl_id", "play_id"],
                                       filters={"game_id": {int(GAME_2023)}, "nfl_id": {VETERAN}},
                                       data_root_directory=bdb2027_data_root)
    assert list(rows) == [{"nfl_id": VETERAN, "play_id": FIRST_PLAY}]


def test_iterate_selected_rows_applies_converters(bdb2027_data_root):
    rows = files.iterate_selected_rows(files.COMBINE_RESULTS_RELATIVE_PATH, columns=["nfl_id", "forty"],
                                       converters={"forty": float}, data_root_directory=bdb2027_data_root)
    assert list(rows) == [
        {"nfl_id": ROOKIE_A, "forty": 4.78},
        {"nfl_id": "50002", "forty": None},
        {"nfl_id": "50003", "forty": 4.91},
        {"nfl_id": "50004", "forty": 5.08},
        {"nfl_id": "50005", "forty": 4.84},
    ]


def test_iterate_selected_rows_checks_arguments_at_the_call(bdb2027_data_root, tmp_path):
    with pytest.raises(DataFileError):
        files.iterate_selected_rows(files.PLAYERS_RELATIVE_PATH, data_root_directory=tmp_path)
    with pytest.raises(ValueError, match="no column height"):
        files.iterate_selected_rows(files.PLAYERS_RELATIVE_PATH, columns=["height"], data_root_directory=bdb2027_data_root)
    with pytest.raises(ValueError, match="forty"):
        files.iterate_selected_rows(files.COMBINE_RESULTS_RELATIVE_PATH, columns=["nfl_id"], converters={"forty": float},
                                    data_root_directory=bdb2027_data_root)


def test_rows_by_key_refuses_a_repeated_key():
    with pytest.raises(ValueError, match="nfl_id"):
        files.rows_by_key([{"nfl_id": "1"}, {"nfl_id": "1"}], "nfl_id")


def test_data_file_path_accepts_flat_kaggle_input_layout(bdb2027_data_root, tmp_path):
    source = bdb2027_data_root / "raw" / "bdb2027" / "players.csv"
    flat_root = tmp_path / "kaggle-input"
    flat_root.mkdir()
    target = flat_root / "players.csv"
    target.write_text(source.read_text(encoding="utf-8"), encoding="utf-8")
    assert data_file_path("raw/bdb2027/players.csv", flat_root) == target
