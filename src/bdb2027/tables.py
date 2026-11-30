"""Load the small and medium Big Data Bowl 2027 tables."""
from bdb2027.files import (
    COMBINE_RESULTS_RELATIVE_PATH,
    DRAFT_YEAR_COLUMN,
    GAME_ID_COLUMN,
    GAMES_RELATIVE_PATH,
    NFL_ID_COLUMN,
    PLAY_ID_COLUMN,
    PLAYER_CAREER_SUCCESSES_RELATIVE_PATH,
    PLAYER_PLAY_RELATIVE_PATH,
    PLAYERS_RELATIVE_PATH,
    SEASON_COLUMN,
    iterate_selected_rows,
    rows_by_key,
    text_values,
)


def with_key_column(columns, key_column):
    """Return the column list with the key column first."""
    if columns is None:
        return None
    return [key_column, *[name for name in columns if name != key_column]]


def draft_year_filter(draft_years):
    """Return the draft year filter dict."""
    return {} if draft_years is None else {DRAFT_YEAR_COLUMN: draft_years}


def load_players(data_root_directory=None, columns=None, draft_years=None):
    """Return player rows keyed by nfl_id."""
    rows = iterate_selected_rows(PLAYERS_RELATIVE_PATH, with_key_column(columns, NFL_ID_COLUMN), draft_year_filter(draft_years),
                                 data_root_directory=data_root_directory)
    return rows_by_key(rows, NFL_ID_COLUMN)


def load_combine_results(data_root_directory=None, columns=None, draft_years=None):
    """Return Combine measurement rows keyed by nfl_id."""
    rows = iterate_selected_rows(COMBINE_RESULTS_RELATIVE_PATH, with_key_column(columns, NFL_ID_COLUMN),
                                 draft_year_filter(draft_years), data_root_directory=data_root_directory)
    return rows_by_key(rows, NFL_ID_COLUMN)


def load_games(data_root_directory=None, columns=None, seasons=None):
    """Return game rows keyed by game_id."""
    filters = {} if seasons is None else {SEASON_COLUMN: seasons}
    rows = iterate_selected_rows(GAMES_RELATIVE_PATH, with_key_column(columns, GAME_ID_COLUMN), filters,
                                 data_root_directory=data_root_directory)
    return rows_by_key(rows, GAME_ID_COLUMN)


def load_player_career_successes(data_root_directory=None, columns=None):
    """Return career outcome rows keyed by nfl_id."""
    rows = iterate_selected_rows(PLAYER_CAREER_SUCCESSES_RELATIVE_PATH, with_key_column(columns, NFL_ID_COLUMN),
                                 data_root_directory=data_root_directory)
    return rows_by_key(rows, NFL_ID_COLUMN)


def game_ids_of_seasons(seasons, data_root_directory=None):
    """Return the game identifiers of the given seasons."""
    return frozenset(load_games(data_root_directory, columns=[GAME_ID_COLUMN, SEASON_COLUMN], seasons=seasons))


def player_play_filters(nfl_ids=None, game_ids=None, seasons=None, data_root_directory=None):
    """Return filters for player_play.csv. A season filter becomes a game identifier filter."""
    filters = {}
    if nfl_ids is not None:
        filters[NFL_ID_COLUMN] = nfl_ids
    allowed_games = None if game_ids is None else text_values(game_ids)
    if seasons is not None:
        season_games = game_ids_of_seasons(seasons, data_root_directory)
        allowed_games = season_games if allowed_games is None else allowed_games & season_games
    if allowed_games is not None:
        filters[GAME_ID_COLUMN] = allowed_games
    return filters


def iterate_player_play_rows(data_root_directory=None, columns=None, nfl_ids=None, game_ids=None, seasons=None):
    """Stream rows of player_play.csv, one row for each player on each play."""
    filters = player_play_filters(nfl_ids, game_ids, seasons, data_root_directory)
    return iterate_selected_rows(PLAYER_PLAY_RELATIVE_PATH, columns, filters, data_root_directory=data_root_directory)


def play_key(row):
    """Return the (game_id, play_id) key of a row."""
    return row[GAME_ID_COLUMN], row[PLAY_ID_COLUMN]
