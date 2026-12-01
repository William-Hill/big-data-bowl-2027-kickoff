"""Optional Parquet columnar cache for fast, memory-bounded repeat experiments.

Requires the optional `cache` extra (`pyarrow`). When `pyarrow` is not installed
or no cache file exists, loaders in `bdb2027.files` fall back to streaming CSV.
"""
import csv
import os
import re
from importlib.util import find_spec
from pathlib import Path

from bdb2027.config import data_root as default_data_root
from bdb2027.io import clean_csv_value, data_file_path

CACHE_DIRECTORY = "cache"
DEFAULT_BATCH_ROWS = 50_000
CSV_ENCODING = "utf-8"
GAME_TRACKING_PATTERN = re.compile(r"^game_tracking_(\d{4})\.csv$")


class CacheDependencyError(ImportError):
    """Raised when building the Parquet cache without the optional cache extra."""


def pyarrow_available():
    """Return True when pyarrow is importable."""
    return find_spec("pyarrow") is not None


def _import_pyarrow():
    try:
        import pyarrow as pa
        import pyarrow.dataset as ds
        import pyarrow.parquet as pq
    except ImportError as error:
        raise CacheDependencyError(
            "Building the Parquet cache requires pyarrow. Install it with: .venv/bin/python -m pip install -e '.[cache]'"
        ) from error
    return pa, ds, pq


def cache_path_for(relative_path, data_root_directory=None):
    """Return the Parquet cache file path for one competition CSV relative path."""
    root = default_data_root(data_root_directory)
    filename = Path(relative_path).name
    match = GAME_TRACKING_PATTERN.match(filename)
    if match:
        season = match.group(1)
        return root / CACHE_DIRECTORY / "game_tracking" / f"season={season}" / "part-0.parquet"
    return root / CACHE_DIRECTORY / f"{Path(filename).stem}.parquet"


def read_parquet_header(parquet_path):
    """Return column names from a Parquet file without reading row data."""
    _, _, pq = _import_pyarrow()
    return list(pq.read_schema(parquet_path).names)


def build_parquet_file(relative_path, data_root_directory=None, batch_rows=DEFAULT_BATCH_ROWS):
    """Stream one CSV file into a Parquet file in bounded row batches."""
    pa, _, pq = _import_pyarrow()
    csv_path = data_file_path(relative_path, data_root_directory)
    target = cache_path_for(relative_path, data_root_directory)
    target.parent.mkdir(parents=True, exist_ok=True)
    partial = target.with_suffix(".parquet.partial")

    try:
        with csv_path.open(newline="", encoding=CSV_ENCODING) as csv_file:
            reader = csv.reader(csv_file)
            header = next(reader)
            schema = pa.schema([(name, pa.string()) for name in header])
            columns_buffer = [[] for _ in header]
            wrote_any = False
            with pq.ParquetWriter(partial, schema, compression="snappy") as writer:
                for fields in reader:
                    for index, raw_value in enumerate(fields):
                        columns_buffer[index].append(clean_csv_value(raw_value))
                    if len(columns_buffer[0]) >= batch_rows:
                        batch = pa.Table.from_arrays(
                            [pa.array(col, type=pa.string()) for col in columns_buffer],
                            schema=schema,
                        )
                        writer.write_table(batch)
                        wrote_any = True
                        columns_buffer = [[] for _ in header]
                if columns_buffer[0] or not wrote_any:
                    batch = pa.Table.from_arrays(
                        [pa.array(col, type=pa.string()) for col in columns_buffer],
                        schema=schema,
                    )
                    writer.write_table(batch)
        os.replace(partial, target)
    except BaseException:
        partial.unlink(missing_ok=True)
        raise
    return target


def build_cache(data_root_directory=None, batch_rows=DEFAULT_BATCH_ROWS):
    """Convert all existing competition CSVs under data_root into Parquet files."""
    from bdb2027.data_map import RELATIVE_PATHS

    written = []
    for relative_path in RELATIVE_PATHS:
        try:
            data_file_path(relative_path, data_root_directory)
        except FileNotFoundError:
            continue
        written.append(build_parquet_file(relative_path, data_root_directory, batch_rows=batch_rows))
    return written


def _build_filter_expression(ds, checked_filters):
    """Return a PyArrow dataset filter expression, or False if any filter is empty."""
    expression = None
    for column, allowed in checked_filters.items():
        if not allowed:
            return False
        clause = ds.field(column).isin(sorted(allowed))
        expression = clause if expression is None else (expression & clause)
    return expression


def iterate_parquet_rows(parquet_path, selected_names, checked_filters, converters, batch_rows=DEFAULT_BATCH_ROWS):
    """Stream rows from a Parquet file with pushed-down column projection and filters."""
    _, ds, _ = _import_pyarrow()
    expression = _build_filter_expression(ds, checked_filters)
    if expression is False:
        return
    dataset = ds.dataset(parquet_path, format="parquet")
    scanner = dataset.scanner(columns=selected_names, filter=expression, batch_size=batch_rows)
    for record_batch in scanner.to_batches():
        column_lists = [record_batch.column(index).to_pylist() for index in range(len(selected_names))]
        for values in zip(*column_lists, strict=True):
            row = dict(zip(selected_names, values, strict=True))
            for name, function in converters.items():
                if name in row and row[name] is not None:
                    row[name] = function(row[name])
            yield row
