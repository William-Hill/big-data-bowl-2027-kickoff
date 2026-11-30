#!/usr/bin/env python3
"""Write the nine synthetic fixture files for local development."""
import argparse
from pathlib import Path

from bdb2027.fixtures import write_fixture_root


def main():
    """Write fixture files and print their directory."""
    parser = argparse.ArgumentParser(description="Write synthetic Big Data Bowl fixture data.")
    parser.add_argument("--data-root", default="data/fixture", help="fixture data root")
    arguments = parser.parse_args()
    root = write_fixture_root(Path(arguments.data_root))
    print(root / "raw" / "bdb2027")


if __name__ == "__main__":
    main()
