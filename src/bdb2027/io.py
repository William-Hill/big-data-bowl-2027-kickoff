"""Safe file access for competition CSV files."""
import csv
import json
from pathlib import PurePosixPath

from bdb2027.config import data_root

CSV_MISSING_VALUE = "NA"
PARENT_DIRECTORY_PART = ".."


class DataFileError(FileNotFoundError):
    """A required data file is not under the data root."""


def data_file_path(relative_path, data_root_directory=None):
    """Return the path of a data file, or raise an error that names the file.

    The relative path must stay inside the data root.
    """
    pure_path = PurePosixPath(relative_path)
    if pure_path.is_absolute() or PARENT_DIRECTORY_PART in pure_path.parts:
        raise ValueError(f"The data path {relative_path!r} must be a relative path inside the data root.")
    path = data_root(data_root_directory) / relative_path
    if not path.is_file():
        raise DataFileError(f"Missing data file: {relative_path} (looked in {path.parent})")
    return path


def read_json_file(relative_path, data_root_directory=None):
    """Return the parsed JSON content of a data file."""
    with data_file_path(relative_path, data_root_directory).open(encoding="utf-8") as json_file:
        return json.load(json_file)


def clean_csv_value(value):
    """Return None for the CSV missing value NA or an empty field."""
    if value is None or value == "" or value == CSV_MISSING_VALUE:
        return None
    return value


def iterate_csv_rows(relative_path, data_root_directory=None):
    """Yield each row of a CSV data file as a dict, with missing values as None."""
    with data_file_path(relative_path, data_root_directory).open(newline="", encoding="utf-8") as csv_file:
        for row in csv.DictReader(csv_file):
            yield {name: clean_csv_value(value) for name, value in row.items()}
