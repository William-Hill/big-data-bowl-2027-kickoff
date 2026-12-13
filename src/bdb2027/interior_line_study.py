"""Test short-shuttle time against rookie pressure rates for guards and centers."""
import argparse
import json
import math
import shlex
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import scipy

from bdb2027.athleticism_runner import INPUTS
from bdb2027.contracts import check_unique_key, checked_number
from bdb2027.search_statistics import _association, _fit
from bdb2027.study_runner import PROJECT_ROOT, _json_digest, study_manifest
from bdb2027.tables import iterate_player_play_rows, load_combine_results, load_games, load_players

PLAN = PROJECT_ROOT / "docs/interior-line-plan.json"


def _cohort(root, plan):
    players = load_players(root, columns=["draft_year", "nfl_position", "draft_overall_pick"])
    combine = load_combine_results(root, columns=["combine_position", "short_shuttle"])
    games = load_games(root, columns=["season", "season_type"])
    if set(players) != set(combine) or None in players or None in games:
        raise ValueError("The player and Combine keys must agree. Source keys must be present.")
    candidates = {
        key: player for key, player in players.items()
        if player["nfl_position"] in plan["positions"] and combine[key]["combine_position"] == plan["combine_position"]
    }
    for player in candidates.values():
        if player["draft_year"] not in {str(year) for year in plan["seasons"]}:
            raise ValueError("Each guard or center needs a supported draft class.")
    columns = [
        "nfl_id", "game_id", "play_id", "team_abbr", "possession_team", "lined_up_position",
        "route_ran", "pass_result", "play_nullified_by_penalty", "pressure_allowed",
    ]
    seen, skipped, plays, pressures = set(), Counter(), Counter(), Counter()
    for row in iterate_player_play_rows(root, columns=columns, nfl_ids=set(candidates)):
        key = row["nfl_id"]
        game = games.get(row["game_id"])
        if game is None:
            raise ValueError("A selected player-play row has no matching game.")
        if game["season_type"] != "REG" or game["season"] != candidates[key]["draft_year"]:
            skipped["outside_rookie_regular_season"] += 1
            continue
        check_unique_key(tuple(row[name] for name in ("game_id", "play_id", "nfl_id")), seen, "Rookie player-play")
        reason = (
            "nullified_or_unknown_penalty" if row["play_nullified_by_penalty"] != "N" else
            "not_known_offense" if not row["team_abbr"] or not row["possession_team"]
            or row["team_abbr"] != row["possession_team"] else
            "not_guard_or_center_alignment" if row["lined_up_position"] not in plan["positions"] else
            "route_or_no_eligible_pass" if row["route_ran"] is not None or row["pass_result"] not in {"C", "I", "IN", "S"}
            else None
        )
        if reason:
            skipped[reason] += 1
            continue
        flag = row["pressure_allowed"]
        if flag not in {"TRUE", "FALSE", None}:
            raise ValueError("Pressure flags must be TRUE, FALSE, or missing.")
        if flag is None:
            skipped["missing_pressure_flag"] += 1
            continue
        plays[key] += 1
        pressures[key] += int(flag == "TRUE")
    rows, excluded = [], Counter()
    for key, player in sorted(candidates.items()):
        pick = checked_number(player["draft_overall_pick"], "Draft pick")
        shuttle = checked_number(combine[key]["short_shuttle"], "Short-shuttle time")
        if pick is not None and (pick <= 0 or not pick.is_integer()):
            raise ValueError("A recorded draft pick must be a positive integer.")
        if shuttle is not None and shuttle <= 0:
            raise ValueError("A recorded short-shuttle time must be positive.")
        reason = (
            "missing_draft_pick" if pick is None else
            "missing_short_shuttle" if shuttle is None else
            "no_eligible_pressure_records" if not plays[key] else None
        )
        if reason:
            excluded[reason] += 1
            continue
        rows.append({
            "nfl_id": key, "position": player["nfl_position"], "draft_year": int(player["draft_year"]),
            "draft_pick": pick, "shuttle_seconds": shuttle, "plays": plays[key], "pressures": pressures[key],
            "pressures_per_100": 100 * pressures[key] / plays[key],
        })
    return rows, {
        "source_players": len(players), "candidate_players": len(candidates), "excluded_players": dict(excluded),
        "excluded_plays": dict(skipped), "eligible_plays_before_player_exclusions": sum(plays.values()),
        "checked_rookie_rows": len(seen),
    }


def _compare(rows, plan, minimum):
    selected = [row for row in rows if row["plays"] >= minimum]
    result = {
        "n": len(selected), "minimum_plays": minimum, "below_play_threshold": len(rows) - len(selected),
        "plays": sum(row["plays"] for row in selected), "pressures": sum(row["pressures"] for row in selected),
        "class_counts": dict(Counter(str(row["draft_year"]) for row in selected)),
        "position_counts": dict(Counter(row["position"] for row in selected)),
        "cohort": selected, "available": False, "decision": "insufficient_evidence",
    }
    if len(selected) < plan["minimum_players"]:
        return {**result, "reason": "The cohort is below the planned player minimum."}
    year = np.array([row["draft_year"] for row in selected])
    base = np.array([[1, math.log(row["draft_pick"]), row["position"] == "C"] for row in selected], dtype=float)
    feature = np.array([row["shuttle_seconds"] for row in selected])
    actual = np.array([row["pressures_per_100"] for row in selected])
    extended = np.column_stack([base, feature])
    baseline, added = np.zeros(len(selected)), np.zeros(len(selected))
    folds, clipped = [], Counter()
    try:
        for value in plan["seasons"]:
            test, train = year == value, year != value
            if test.sum() < plan["minimum_fold_players"] or train.sum() < plan["minimum_training_players"]:
                return {**result, "reason": f"The {value} class is below a planned sample minimum."}
            for label, matrix, prediction in (("baseline", base, baseline), ("extended", extended, added)):
                raw = matrix[test] @ _fit(matrix[train], actual[train])
                clipped[label] += int(((raw < 0) | (raw > 100)).sum())
                prediction[test] = np.clip(raw, 0, 100)
            folds.append({
                "year": value, "n": int(test.sum()), "training_n": int(train.sum()),
                "baseline_mae": float(abs(actual[test] - baseline[test]).mean()),
                "extended_mae": float(abs(actual[test] - added[test]).mean()),
            })
        controls = np.column_stack([base, *[year == value for value in plan["seasons"][1:]]])
        partial = _association(controls, feature, actual)
    except ValueError as error:
        return {**result, "reason": str(error)}
    baseline_loss, added_loss = abs(actual - baseline), abs(actual - added)
    baseline_mae, extended_mae = float(baseline_loss.mean()), float(added_loss.mean())
    relative = (baseline_mae - extended_mae) / baseline_mae if baseline_mae else 0.0
    rng = np.random.default_rng(plan["seed"])
    samples = np.concatenate([
        rng.choice(np.flatnonzero(year == value), size=(plan["bootstrap_samples"], int((year == value).sum())))
        for value in plan["seasons"]
    ], axis=1)
    interval = np.quantile((baseline_loss - added_loss)[samples].mean(axis=1), [0.025, 0.975]).tolist()
    criteria = {
        "sample_minimum": True, "positive_adjusted_interval": partial["interval_95"][0] > 0,
        "five_percent_error_reduction": relative >= plan["minimum_relative_improvement"],
        "positive_improvement_interval": interval[0] > 0,
        "every_class_improves": all(fold["extended_mae"] < fold["baseline_mae"] for fold in folds),
    }
    return {
        **result, "available": True, "decision": "exploratory_support" if all(criteria.values()) else "insufficient_evidence",
        "partial": partial, "baseline_mae": baseline_mae, "extended_mae": extended_mae,
        "relative_improvement": relative, "improvement_interval_95": interval, "criteria": criteria,
        "folds": folds, "clipped_prediction_counts": dict(clipped),
        "predictions": [
            {"nfl_id": row["nfl_id"], "draft_year": row["draft_year"], "actual": row["pressures_per_100"],
             "baseline": float(a), "extended": float(b)}
            for row, a, b in zip(selected, baseline, added, strict=True)
        ],
    }


def _report_text(report):
    lines = [
        "# Can quicker feet help guards and centers protect the quarterback?", "",
        "This experiment is exploratory.", "", report["plan"]["question"], "",
        "A pressure rate measures how often the source credits a blocker with pressure allowed.",
        "The prediction errors use pressures per 100 eligible plays.", "",
    ]
    for label in ("primary", "sensitivity"):
        result = report[label]
        lines.extend([
            f"## {label.capitalize()}", "", f"Players: {result['n']}. Eligible plays: {result['plays']}.",
            f"Minimum plays per player: {result['minimum_plays']}.", f"Decision: {result['decision']}.",
        ])
        if result["available"]:
            lines.extend([
                f"Average prediction error with draft pick and position: {result['baseline_mae']:.3f}.",
                f"Average prediction error with shuttle time added: {result['extended_mae']:.3f}.",
                f"Relative error reduction: {100 * result['relative_improvement']:.2f}%.",
                f"95% interval for error improvement: {result['improvement_interval_95']}.",
                f"Adjusted correlation and uncertainty: {json.dumps(result['partial'])}.",
            ])
        else:
            lines.append(result["reason"])
        lines.append("")
    lines.extend(["## Limits", "", *report["plan"]["limitations"], "", "Human football review remains pending.", "",
                  "## Reproduce", "", "```sh", report["command"], "```", ""])
    return "\n".join(lines)


def run_interior_line(root, output):
    """Execute the fixed plan and save both thresholds with reproducible evidence."""
    plan = json.loads(PLAN.read_text())
    if plan["id"] != "interior-line-shuttle-v1" or plan["positions"] != ["G", "C"]:
        raise ValueError("This module executes the fixed guard and center plan.")
    manifest = study_manifest(root, plan, PLAN, input_files=INPUTS)
    manifest.update(method=plan["validation"], numpy_version=np.__version__, scipy_version=scipy.__version__)
    rows, diagnostics = _cohort(root, plan)
    primary = _compare(rows, plan, plan["minimum_plays"])
    sensitivity = _compare(rows, plan, plan["sensitivity_minimum_plays"])
    after = study_manifest(root, plan, PLAN, input_files=INPUTS)
    for key in ("input_sha256", "source_sha256", "plan_file_sha256", "git_revision"):
        if manifest[key] != after[key]:
            raise ValueError("The inputs or source changed during the experiment.")
    command = f"PYTHONPATH={shlex.quote(str(PROJECT_ROOT / 'src'))} " + shlex.join([
        sys.executable, "-m", "bdb2027.interior_line_study", "--data-root", str(Path(root).resolve()),
        "--output", str(Path(output).resolve()),
    ])
    report = {
        "plan": plan, "manifest": manifest, "diagnostics": diagnostics, "primary": primary,
        "sensitivity": sensitivity, "command": command, "human_review": "pending",
    }
    destination = Path(output) / _json_digest(manifest)[:16]
    destination.mkdir(parents=True, exist_ok=True)
    (destination / "report.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    (destination / "report.md").write_text(_report_text(report))
    return report, destination


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root", required=True)
    parser.add_argument("--output", default=str(PROJECT_ROOT / "outputs/interior-line"))
    arguments = parser.parse_args()
    report, folder = run_interior_line(arguments.data_root, arguments.output)
    print(json.dumps({"folder": str(folder), "diagnostics": report["diagnostics"], **{
        label: {key: value for key, value in report[label].items() if key not in {"cohort", "predictions"}}
        for label in ("primary", "sensitivity")
    }}, indent=2))
