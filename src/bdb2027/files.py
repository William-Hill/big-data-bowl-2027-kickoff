"""Memory-efficient CSV row access for the NFL Big Data Bowl 2027 files.

The game tracking files are large. These functions validate arguments before iteration, stream one row at a time,
select columns, filter rows, and convert values only after a row passes each filter.
"""
import csv

from bdb2027.cache import cache_path_for, is_cache_fresh, iterate_parquet_rows, pyarrow_available, read_parquet_header
from bdb2027.io import clean_csv_value, data_file_path

BDB2027_RAW_DIRECTORY = "raw/bdb2027"
CSV_ENCODING = "utf-8"
PLAYERS_RELATIVE_PATH = f"{BDB2027_RAW_DIRECTORY}/players.csv"
COMBINE_RESULTS_RELATIVE_PATH = f"{BDB2027_RAW_DIRECTORY}/combine_results.csv"
COMBINE_TRACKING_RELATIVE_PATH = f"{BDB2027_RAW_DIRECTORY}/combine_tracking.csv"
GAMES_RELATIVE_PATH = f"{BDB2027_RAW_DIRECTORY}/games.csv"
PLAYER_CAREER_SUCCESSES_RELATIVE_PATH = f"{BDB2027_RAW_DIRECTORY}/player_career_successes.csv"
PLAYER_PLAY_RELATIVE_PATH = f"{BDB2027_RAW_DIRECTORY}/player_play.csv"
GAME_TRACKING_SEASONS = (2023, 2024, 2025)
NFL_ID_COLUMN = "nfl_id"
GAME_ID_COLUMN = "game_id"
PLAY_ID_COLUMN = "play_id"
SEASON_COLUMN = "season"
DRAFT_YEAR_COLUMN = "draft_year"


def game_tracking_relative_path(season):
    """Return the path of the game tracking file of one season."""
    if int(season) not in GAME_TRACKING_SEASONS:
        raise ValueError(f"The game tracking has no file for season {season}. The seasons are {GAME_TRACKING_SEASONS}.")
    return f"{BDB2027_RAW_DIRECTORY}/game_tracking_{int(season)}.csv"


def read_header(relative_path, data_root_directory=None):
    """Return the column names of a CSV data file from its first line."""
    with data_file_path(relative_path, data_root_directory).open(newline="", encoding=CSV_ENCODING) as csv_file:
        return next(csv.reader(csv_file))


def filter_value_text(value):
    """Return one filter value as the exact text of its CSV field."""
    if isinstance(value, str):
        return value
    if isinstance(value, bool):
        raise TypeError(f"The filter value {value!r} is a bool. Give text or an integer.")
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    if isinstance(value, float):
        raise ValueError(f"The filter value {value!r} has a fraction. A filter compares exact CSV text.")
    raise TypeError(f"The filter value {value!r} has type {type(value).__name__}. Give text or an integer.")


def text_values(values):
    """Return a collection of filter values as a frozenset of CSV text."""
    if isinstance(values, (str, bytes, int, float)):
        raise TypeError(f"The filter values {values!r} must be a collection, not one value.")
    return frozenset(filter_value_text(value) for value in values)


def column_indexes(header, column_names, relative_path):
    """Return the index of each column name in the header."""
    positions = {name: index for index, name in enumerate(header)}
    missing = [name for name in column_names if name not in positions]
    if missing:
        raise ValueError(f"{relative_path} has no column {', '.join(missing)}.")
    return [positions[name] for name in column_names]


def iterate_selected_rows(relative_path, columns=None, filters=None, converters=None, data_root_directory=None):
    """Return an iterator over rows that pass every filter, as dicts of selected columns.

    The function checks the file, columns, filters, and converters before iteration. The iterator then streams the
    file once and holds one row at a time.
    """
    checked_filters = {name: text_values(values) for name, values in (filters or {}).items()}
    converters = converters or {}
    if columns is not None and converters:
        unselected = [name for name in converters if name not in columns]
        if unselected:
            raise ValueError(f"The converters name columns not selected: {', '.join(unselected)}.")

    csv_path = data_file_path(relative_path, data_root_directory)
    cache_file = cache_path_for(relative_path, data_root_directory)
    if pyarrow_available() and cache_file.is_file() and is_cache_fresh(cache_file, csv_path):
        header = read_parquet_header(cache_file)
        selected_names = list(header) if columns is None else list(columns)
        column_indexes(header, selected_names, relative_path)
        column_indexes(header, list(checked_filters), relative_path)
        column_indexes(header, list(converters), relative_path)
        return iterate_parquet_rows(cache_file, selected_names, checked_filters, converters)

    header = read_header(relative_path, data_root_directory)
    selected_names = list(header) if columns is None else list(columns)
    selected_indexes = column_indexes(header, selected_names, relative_path)
    filter_checks = list(zip(column_indexes(header, list(checked_filters), relative_path), checked_filters.values(), strict=True))
    column_indexes(header, list(converters), relative_path)
    return selected_rows(relative_path, data_root_directory, selected_names, selected_indexes, filter_checks, converters)


def selected_rows(relative_path, data_root_directory, selected_names, selected_indexes, filter_checks, converters):
    """Yield rows after the checks performed by iterate_selected_rows."""
    with data_file_path(relative_path, data_root_directory).open(newline="", encoding=CSV_ENCODING) as csv_file:
        reader = csv.reader(csv_file)
        next(reader)
        for fields in reader:
            if all(fields[index] in allowed for index, allowed in filter_checks):
                yield converted_row(selected_names, (clean_csv_value(fields[index]) for index in selected_indexes), converters)


def converted_row(names, values, converters):
    """Return a row dict with each converter applied to each non-missing value."""
    row = dict(zip(names, values, strict=True))
    for name, function in converters.items():
        if name in row and row[name] is not None:
            row[name] = function(row[name])
    return row


def rows_by_key(rows, key_column):
    """Return rows keyed by one column. Raise ValueError when a key repeats."""
    keyed = {}
    for row in rows:
        key = row[key_column]
        if key in keyed:
            raise ValueError(f"Two rows have the same {key_column} {key!r}.")
        keyed[key] = row
    return keyed
