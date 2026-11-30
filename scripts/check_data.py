#!/usr/bin/env python3
"""Check the competition files and write a data map."""
import argparse
import sys

from bdb2027.data_map import inspect_competition_files, small_table_join_report, write_data_map


def parse_arguments(argument_list):
    """Return parsed command line arguments."""
    parser = argparse.ArgumentParser(description="Check Big Data Bowl 2027 files.")
    parser.add_argument("--data-root", default=None, help="data root containing raw/bdb2027")
    parser.add_argument("--joins", action="store_true", help="read small tables and check key overlap")
    parser.add_argument("--output", default="docs/data-map.md", help="Markdown data map output path")
    return parser.parse_args(argument_list)


def main(argument_list=None):
    """Check files, write the data map, and return a process exit code."""
    arguments = parse_arguments(argument_list)
    rows = inspect_competition_files(arguments.data_root)
    missing_files = [row["relative_path"] for row in rows if not row["exists"]]
    missing_columns = [(row["relative_path"], row["missing_columns"]) for row in rows if row["exists"] and row["missing_columns"]]
    output = write_data_map(arguments.output, arguments.data_root, check_joins=arguments.joins)
    print(f"Wrote {output}")
    if arguments.joins and not missing_files:
        for key, value in sorted(small_table_join_report(arguments.data_root).items()):
            print(f"{key}: {value}")
    if missing_files:
        print("Missing files:", file=sys.stderr)
        for path in missing_files:
            print(f"  {path}", file=sys.stderr)
    if missing_columns:
        print("Missing columns:", file=sys.stderr)
        for path, columns in missing_columns:
            print(f"  {path}: {', '.join(columns)}", file=sys.stderr)
    return 1 if missing_files or missing_columns else 0


if __name__ == "__main__":
    sys.exit(main())
