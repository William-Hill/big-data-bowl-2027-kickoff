"""Stream Combine tracking and game tracking rows at 10 Hz."""
from bdb2027.files import (
    COMBINE_TRACKING_RELATIVE_PATH,
    DRAFT_YEAR_COLUMN,
    GAME_ID_COLUMN,
    GAME_TRACKING_SEASONS,
    NFL_ID_COLUMN,
    PLAY_ID_COLUMN,
    filter_value_text,
    game_tracking_relative_path,
    iterate_selected_rows,
    text_values,
)

DRILL_TYPE_COLUMN = "drill_type"
DRILL_NAME_COLUMN = "drill_name"
ENTITY_TYPE_COLUMN = "entity_type"
ENTITY_TYPE_PLAYER = "PLAYER"
ENTITY_TYPE_BALL = "BALL"
PLAYER_ROWS_ONLY = frozenset({ENTITY_TYPE_PLAYER})


def optional_filters(pairs):
    """Return filter entries whose values are not None."""
    return {column: values for column, values in pairs if values is not None}


def iterate_combine_tracking_rows(data_root_directory=None, columns=None, nfl_ids=None, draft_years=None, drill_types=None,
                                  drill_names=None, entity_types=PLAYER_ROWS_ONLY):
    """Stream rows of combine_tracking.csv that match each given set.

    PLAYER rows are the default. A BALL row has the nfl_id of the player of the event, so an nfl_id filter alone does
    not separate the ball from the player.
    """
    filters = optional_filters([(NFL_ID_COLUMN, nfl_ids), (DRAFT_YEAR_COLUMN, draft_years), (DRILL_TYPE_COLUMN, drill_types),
                                (DRILL_NAME_COLUMN, drill_names), (ENTITY_TYPE_COLUMN, entity_types)])
    return iterate_selected_rows(COMBINE_TRACKING_RELATIVE_PATH, columns, filters, data_root_directory=data_root_directory)


def game_tracking_filters(nfl_ids, game_ids, play_ids):
    """Return the filter dict of a game tracking file."""
    return optional_filters([(NFL_ID_COLUMN, nfl_ids), (GAME_ID_COLUMN, game_ids), (PLAY_ID_COLUMN, play_ids)])


def iterate_game_tracking_rows(season, data_root_directory=None, columns=None, nfl_ids=None, game_ids=None, play_ids=None,
                               game_plays=None):
    """Stream rows of the game tracking file of one season.

    game_plays is a set of (game_id, play_id) pairs. It is useful after player_play.csv selects plays of interest.
    """
    relative_path = game_tracking_relative_path(season)
    if game_plays is None:
        return iterate_selected_rows(relative_path, columns, game_tracking_filters(nfl_ids, game_ids, play_ids),
                                     data_root_directory=data_root_directory)
    allowed_pairs = frozenset((filter_value_text(game_id), filter_value_text(play_id)) for game_id, play_id in game_plays)
    pair_game_ids = frozenset(game_id for game_id, _ in allowed_pairs)
    if game_ids is not None:
        pair_game_ids &= text_values(game_ids)
    read_columns = None if columns is None else list(dict.fromkeys([*columns, GAME_ID_COLUMN, PLAY_ID_COLUMN]))
    rows = iterate_selected_rows(relative_path, read_columns, game_tracking_filters(nfl_ids, pair_game_ids, play_ids),
                                 data_root_directory=data_root_directory)
    return rows_of_pairs(rows, allowed_pairs, columns)


def rows_of_pairs(rows, allowed_pairs, columns):
    """Yield rows whose game/play pair is allowed, with only the requested columns."""
    for row in rows:
        if (row[GAME_ID_COLUMN], row[PLAY_ID_COLUMN]) in allowed_pairs:
            yield row if columns is None else {name: row[name] for name in columns}


def iterate_all_game_tracking_rows(data_root_directory=None, columns=None, nfl_ids=None, seasons=GAME_TRACKING_SEASONS):
    """Yield game tracking rows of each season, with a season field added."""
    for season in seasons:
        for row in iterate_game_tracking_rows(season, data_root_directory, columns, nfl_ids=nfl_ids):
            row["season"] = int(season)
            yield row
