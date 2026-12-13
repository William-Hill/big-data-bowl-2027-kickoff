#!/usr/bin/env python3
"""Execute the fixed athleticism experiment from preparation through evidence."""
import argparse
import json

from bdb2027.athleticism_runner import DEFAULT_OUTPUT, evaluate_athleticism, prepare_athleticism
from bdb2027.config import data_root


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root", required=True)
    arguments = parser.parse_args()
    root = data_root(arguments.data_root)
    prepared = prepare_athleticism(root)
    report = evaluate_athleticism(root, prepared["run_id"])
    print(json.dumps({
        "run_id": report["run_id"], "players": report["primary"]["n"],
        "decision": report["primary"]["decision"], "output": str(DEFAULT_OUTPUT / report["run_id"]),
    }, indent=2))


if __name__ == "__main__":
    main()
