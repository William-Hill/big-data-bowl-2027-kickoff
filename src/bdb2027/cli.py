"""Command-line interface for scripted, repeatable Big Data Bowl 2027 experiments."""
import argparse
import json
import sys

from bdb2027.web.service import DEFAULT_DRILL, ExperimentError, ExperimentService


def _format_float(value, digits=3):
    return "n/a" if value is None else f"{value:.{digits}f}"


def _format_interval(interval):
    if not interval:
        return "n/a"
    return f"[{interval[0]:.3f}, {interval[1]:.3f}]"


def format_experiment_plain(result):
    """Format an experiment result for terminal output."""
    report = result["report"]
    feat = report["feature"]
    forty = report["forty_baseline"]
    lines = [
        f"Drill: {result['drill']} | Feature: {result['feature']['id']} | Outcome: {result['outcome']['id']}",
        f"Sample size: n={feat['rows']} numeric pairs ({report['players']} joined players)",
        f"Feature r: {_format_float(feat['correlation'])} (95% CI: {_format_interval(feat['interval_95'])})",
        f"Forty baseline r: {_format_float(forty['correlation'])} (n={forty['rows']}, 95% CI: {_format_interval(forty['interval_95'])})",
        f"Warning: {report['warning']}",
    ]
    return "\n".join(lines)


def format_options_plain(options):
    """Format available drills, features, and outcomes for terminal output."""
    lines = ["Drills:"]
    lines.extend(f"  - {drill}" for drill in options["drills"])
    lines.append("Features:")
    lines.extend(f"  - {item['id']}: {item['label']} ({item['unit']})" for item in options["features"])
    lines.append("Outcomes:")
    for item in options["outcomes"]:
        groups = ", ".join(item.get("position_groups", []))
        lines.append(f"  - {item['id']}: {item['label']} ({item['unit']}) [{groups}]")
    return "\n".join(lines)


def build_parser():
    """Return the top-level CLI argument parser."""
    parser = argparse.ArgumentParser(prog="bdb2027", description="Big Data Bowl 2027 experiment CLI.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    exp = subparsers.add_parser("experiment", help="Run one exploratory first-link experiment.")
    exp.add_argument("--data-root", default=None, help="Data root containing raw/bdb2027 (default: BDB2027_DATA_ROOT or data)")
    exp.add_argument("--drill", default=DEFAULT_DRILL, help="Exact Combine drill_name")
    exp.add_argument("--feature", default="mean_speed_gain_after_turn", help="Registered feature id")
    exp.add_argument("--outcome", default="mean_player_get_off", help="Registered outcome id")
    exp.add_argument("--position-group", default=None, help="Optional position group (WR, TE, DB, OL, DL)")
    exp.add_argument("--draft-year", type=int, default=None, help="Optional draft year filter")
    exp.add_argument("--season", type=int, default=None, help="Optional game season filter")
    exp.add_argument("--json", dest="as_json", action="store_true", help="Print the full report as JSON")

    opts = subparsers.add_parser("options", help="List available drills, features, and outcomes.")
    opts.add_argument("--data-root", default=None, help="Data root containing raw/bdb2027")
    opts.add_argument("--position-group", default=None, help="Filter outcomes by position group")
    opts.add_argument("--json", dest="as_json", action="store_true", help="Print options as JSON")
    return parser


def main(argument_list=None):
    """CLI entry point for `bdb2027`."""
    parser = build_parser()
    args = parser.parse_args(argument_list)
    service = ExperimentService(args.data_root)
    try:
        if args.command == "options":
            options = service.options(position_group=args.position_group)
            if args.as_json:
                print(json.dumps(options, indent=2, sort_keys=True))
            else:
                print(format_options_plain(options))
            return 0

        result = service.run(
            drill_name=args.drill,
            feature_name=args.feature,
            outcome_name=args.outcome,
            draft_year=args.draft_year,
            season=args.season,
            position_group=args.position_group,
        )
        if args.as_json:
            print(json.dumps(result["report"], indent=2, sort_keys=True))
        else:
            print(format_experiment_plain(result))
        return 0
    except ExperimentError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
