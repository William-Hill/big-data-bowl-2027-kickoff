#!/usr/bin/env python3
"""Run discovery first, then validate the recorded candidate."""
import argparse
import json

from bdb2027.config import data_root
from bdb2027.search_runner import DEFAULT_SEARCH_OUTPUT, DEFAULT_SEARCH_PLAN, discover, validate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    discovery = commands.add_parser("discover")
    discovery.add_argument("--data-root", required=True)
    discovery.add_argument("--plan", default=str(DEFAULT_SEARCH_PLAN))
    discovery.add_argument("--output", default=str(DEFAULT_SEARCH_OUTPUT))
    validation = commands.add_parser("validate")
    validation.add_argument("run_directory")
    arguments = parser.parse_args()
    if arguments.command == "discover":
        result = discover(data_root(arguments.data_root), arguments.plan, arguments.output)
    else:
        result = validate(arguments.run_directory)
        result = {key: value for key, value in result.items() if key not in {"discovery_ids", "validation_ids"}}
        for key in ("primary", "sensitivity"):
            if key in result:
                result[key] = {name: value for name, value in result[key].items() if name != "predictions"}
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
