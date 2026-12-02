#!/usr/bin/env python3
"""Run preflight environment and data checks for Big Data Bowl 2027."""
import argparse
import sys

from bdb2027.doctor import format_doctor_report, run_doctor


def parse_arguments(argument_list):
    """Return parsed command line arguments."""
    parser = argparse.ArgumentParser(description="Check environment and Big Data Bowl 2027 data readiness.")
    parser.add_argument("--data-root", default=None, help="data root containing raw/bdb2027 (e.g. data/fixture)")
    return parser.parse_args(argument_list)


def main(argument_list=None):
    """Run doctor checks, print the report, and return a process exit code."""
    arguments = parse_arguments(argument_list)
    report = run_doctor(arguments.data_root)
    print(format_doctor_report(report))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
