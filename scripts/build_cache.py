#!/usr/bin/env python3
"""Convert competition CSV files into a local Parquet cache under data/cache/."""
import argparse
import sys

from bdb2027.cache import DEFAULT_BATCH_ROWS, CacheDependencyError, build_cache


def parse_arguments(argument_list):
    """Return parsed command line arguments."""
    parser = argparse.ArgumentParser(description="Build a local Parquet cache from Big Data Bowl 2027 CSV files.")
    parser.add_argument("--data-root", default=None, help="data root containing raw/bdb2027 (default: BDB2027_DATA_ROOT or data)")
    parser.add_argument("--batch-rows", type=int, default=DEFAULT_BATCH_ROWS, help="rows per Parquet write batch")
    return parser.parse_args(argument_list)


def main(argument_list=None):
    """Build Parquet cache files and print their sizes."""
    arguments = parse_arguments(argument_list)
    try:
        written = build_cache(arguments.data_root, batch_rows=arguments.batch_rows)
    except CacheDependencyError as error:
        print(str(error), file=sys.stderr)
        return 1
    if not written:
        print("No competition CSV files found to cache.", file=sys.stderr)
        return 1
    for path in written:
        print(f"{path}: {path.stat().st_size} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
