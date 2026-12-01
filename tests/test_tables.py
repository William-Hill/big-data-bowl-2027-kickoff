"""Tests for table loaders."""
from bdb2027 import tables
from bdb2027.fixtures import FIRST_PLAY, GAME_2023, GAME_2024, ROOKIE_A, ROOKIE_B, ROOKIE_C, ROOKIE_D, ROOKIE_E, VETERAN


def test_load_players_keys_rows_by_nfl_id(bdb2027_data_root):
    players = tables.load_players(bdb2027_data_root)
    assert len(players) == 60
    assert {ROOKIE_A, ROOKIE_B, ROOKIE_C, ROOKIE_D, ROOKIE_E}.issubset(players)
    assert players[ROOKIE_B]["draft_round"] is None


def test_load_players_filters_draft_years(bdb2027_data_root):
    players = tables.load_players(bdb2027_data_root, columns=["nfl_position", "draft_year"], draft_years={2024})
    assert ROOKIE_B in players
    assert players[ROOKIE_B]["nfl_position"] == "WR"
    assert all(row["draft_year"] == "2024" for row in players.values())


def test_load_games_filters_seasons(bdb2027_data_root):
    games = tables.load_games(bdb2027_data_root, seasons={2024})
    assert GAME_2024 in games
    assert all(row["season"] == "2024" for row in games.values())


def test_player_play_filters_intersect_games_and_seasons(bdb2027_data_root):
    filters = tables.player_play_filters(nfl_ids={ROOKIE_A}, game_ids={GAME_2023, GAME_2024}, seasons={2024},
                                         data_root_directory=bdb2027_data_root)
    assert filters == {"nfl_id": {ROOKIE_A}, "game_id": frozenset({GAME_2024})}


def test_iterate_player_play_rows_filters_by_season(bdb2027_data_root):
    rows = list(tables.iterate_player_play_rows(bdb2027_data_root, columns=["nfl_id", "game_id"], seasons={2023}))
    ids = {row["nfl_id"] for row in rows}
    assert {ROOKIE_A, VETERAN}.issubset(ids)
    assert all(row["game_id"].startswith("2023") for row in rows)


def test_play_key_returns_game_and_play():
    assert tables.play_key({"game_id": GAME_2023, "play_id": FIRST_PLAY}) == (GAME_2023, FIRST_PLAY)
