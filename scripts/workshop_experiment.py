#!/usr/bin/env python3
"""Run the fixed exploratory workshop study and print its local report path."""
import argparse
import json

from bdb2027.config import data_root
from bdb2027.study_runner import DEFAULT_OUTPUT, DEFAULT_PLAN, run_study


def main():
    """Execute the same study interface used by the Bench."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root", default=None)
    parser.add_argument("--plan", default=str(DEFAULT_PLAN))
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT))
    arguments = parser.parse_args()
    report = run_study(data_root(arguments.data_root), arguments.output, arguments.plan)
    print(json.dumps({
        "run_id": report["run_id"], "decision": report["primary"]["decision"],
        "players": report["primary"]["n"], "cache_hit": report["cache_hit"],
        "output": f"{arguments.output}/{report['run_id']}",
    }, indent=2))


if __name__ == "__main__":
    main()
