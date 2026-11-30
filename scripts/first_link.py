#!/usr/bin/env python3
"""Run a first exploratory link for one Combine drill."""
import argparse
import json
import sys

from bdb2027.first_link import drill_feature_rows, first_link_report, join_feature_rows, summarize_player_play, write_joined_csv
from bdb2027.tables import load_combine_results


def parse_arguments(argument_list):
    """Return parsed command line arguments."""
    parser = argparse.ArgumentParser(description="Build a first exploratory drill-to-game link.")
    parser.add_argument("drill_name", help="exact drill_name value in combine_tracking.csv")
    parser.add_argument("--data-root", default=None, help="data root containing raw/bdb2027")
    parser.add_argument("--output", default="outputs/first-link.csv", help="joined CSV output path")
    parser.add_argument("--outcome", default="mean_player_get_off", help="performance outcome to correlate")
    parser.add_argument("--feature", default="mean_speed_gain_after_turn", help="movement feature to correlate")
    return parser.parse_args(argument_list)


def main(argument_list=None):
    """Build joined rows, write them, and print the report as JSON."""
    arguments = parse_arguments(argument_list)
    features = drill_feature_rows(arguments.drill_name, arguments.data_root)
    outcomes = summarize_player_play(arguments.data_root)
    combine = load_combine_results(arguments.data_root, columns=["forty"])
    joined = join_feature_rows(features, outcomes, combine)
    write_joined_csv(joined, arguments.output)
    report = first_link_report(joined, arguments.feature, arguments.outcome)
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report["players"] else 1


if __name__ == "__main__":
    sys.exit(main())
