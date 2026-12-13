"""Test three fixed hypotheses about recorded rookie pass participation."""
import argparse
import json
import math
import shlex
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import scipy
from scipy.stats import false_discovery_control

from bdb2027.athleticism_runner import INPUTS
from bdb2027.contracts import check_unique_key, checked_number
from bdb2027.outcomes import position_group_for
from bdb2027.search_statistics import _association, _fit
from bdb2027.study_runner import PROJECT_ROOT, _json_digest, study_manifest
from bdb2027.tables import iterate_player_play_rows, load_combine_results, load_games, load_players

PLAN = PROJECT_ROOT / "docs/opportunity-plan.json"


def build_participation(root):
    """Count eligible recorded rows without assigning missing players zero opportunity."""
    players = load_players(root, columns=["draft_year", "draft_overall_pick", "nfl_position"])
    combine = load_combine_results(root, columns=["combine_position", "forty", "ngs_college_production_score"])
    games = load_games(root, columns=["season", "season_type"])
    if set(players) != set(combine) or None in players or None in games:
        raise ValueError("The player and Combine keys must agree, and source keys must be present.")
    candidates, excluded = {}, Counter()
    for key, player in players.items():
        group = combine[key]["combine_position"]
        if group not in {"DB", "DL", "OL", "TE", "WR"} or group != position_group_for(player["nfl_position"]):
            excluded["position_mismatch"] += 1
            continue
        pick = checked_number(player["draft_overall_pick"], "Draft pick")
        if pick is None:
            excluded["missing_draft_pick"] += 1
            continue
        if pick <= 0 or not pick.is_integer() or player["draft_year"] not in {"2023", "2024", "2025"}:
            raise ValueError("Each selected player needs a positive draft pick and a supported draft year.")
        candidates[key] = {"nfl_id": key, "group": group, "year": int(player["draft_year"]), "early_draft": -math.log(pick)}
    seen, counts, skipped = set(), Counter(), Counter()
    columns = ["nfl_id", "game_id", "play_id", "team_abbr", "possession_team", "pass_result", "play_nullified_by_penalty"]
    for row in iterate_player_play_rows(root, columns=columns, nfl_ids=set(candidates)):
        game = games.get(row["game_id"])
        if game is None:
            raise ValueError("A selected player-play row has no matching game.")
        player = candidates[row["nfl_id"]]
        if game["season_type"] != "REG" or game["season"] != str(player["year"]):
            skipped["outside_rookie_season"] += 1
            continue
        check_unique_key(tuple(row[name] for name in ("game_id", "play_id", "nfl_id")), seen, "Rookie player-play")
        known_teams = bool(row["team_abbr"] and row["possession_team"])
        offense = row["team_abbr"] == row["possession_team"]
        correct_side = offense == (player["group"] in {"WR", "TE", "OL"})
        if (
            not known_teams or not correct_side or row["play_nullified_by_penalty"] != "N"
            or row["pass_result"] not in {"C", "I", "IN", "S"}
        ):
            skipped["outside_pass_contract"] += 1
            continue
        counts[row["nfl_id"]] += 1
    cohort = []
    for key, player in sorted(candidates.items()):
        if not counts[key]:
            excluded["no_recorded_rookie_pass_participation"] += 1
            continue
        forty = checked_number(combine[key]["forty"], "Forty time")
        if forty is not None and forty <= 0:
            raise ValueError("Forty time must be positive.")
        cohort.append({
            **player, "plays": counts[key], "forty": -forty if forty is not None else None,
            "college": checked_number(combine[key]["ngs_college_production_score"], "College production score"),
        })
    return cohort, {
        "source_players": len(players), "cohort_players": len(cohort),
        "excluded_players": dict(excluded), "skipped_rows": dict(skipped),
    }


def compare_participation(cohort, candidate, seed):
    """Compare one feature on identical players across three excluded classes."""
    key = "early_draft" if candidate == "draft" else candidate
    rows = [row for row in cohort if row[key] is not None]
    result = {"id": candidate, "n": len(rows), "missing_feature": len(cohort) - len(rows), "available": False, "supported": False}
    if len(rows) < 30:
        return {**result, "reason": "Fewer than thirty complete players."}
    year = np.array([row["year"] for row in rows])
    group = np.array([row["group"] for row in rows])
    groups = sorted(set(group))
    base_columns = [np.ones(len(rows)), *[(group == name).astype(float) for name in groups[1:]]]
    if candidate != "draft":
        base_columns.append(np.array([row["early_draft"] for row in rows]))
    base = np.column_stack(base_columns)
    feature = np.array([row[key] for row in rows])
    extended = np.column_stack([base, feature])
    actual = np.array([row["plays"] for row in rows], dtype=float)
    outcome = np.log1p(actual)
    if not all(np.isfinite(array).all() for array in (base, feature, outcome)):
        raise ValueError("The model requires finite inputs.")
    baseline, added = np.zeros(len(rows)), np.zeros(len(rows))
    folds = []
    try:
        controls = np.column_stack([base, year == 2024, year == 2025])
        partial = _association(controls, feature, outcome)
        for value in (2023, 2024, 2025):
            test = year == value
            train = ~test
            if test.sum() < 5 or train.sum() < 20:
                return {**result, "reason": "A class has too few training or validation players."}
            baseline[test] = np.maximum(0, np.expm1(base[test] @ _fit(base[train], outcome[train])))
            added[test] = np.maximum(0, np.expm1(extended[test] @ _fit(extended[train], outcome[train])))
            folds.append({
                "year": value, "n": int(test.sum()),
                "baseline_mae": float(abs(actual[test] - baseline[test]).mean()),
                "extended_mae": float(abs(actual[test] - added[test]).mean()),
            })
    except ValueError as error:
        return {**result, "reason": str(error)}
    base_loss, added_loss = abs(actual - baseline), abs(actual - added)
    rng = np.random.default_rng(seed)
    strata = [(year == value) & (group == name) for value in (2023, 2024, 2025) for name in groups]
    indexes = np.concatenate([
        rng.choice(np.flatnonzero(mask), size=(5000, int(mask.sum()))) for mask in strata if mask.any()
    ], axis=1)
    interval = np.quantile((base_loss - added_loss)[indexes].mean(axis=1), [0.025, 0.975]).tolist()
    base_mae, added_mae = float(base_loss.mean()), float(added_loss.mean())
    relative = (base_mae - added_mae) / base_mae if base_mae > 0 else 0.0
    criteria = {
        "sample_minimum": True, "positive_adjusted_interval": partial["interval_95"][0] > 0,
        "five_percent_error_reduction": relative >= 0.05, "positive_improvement_interval": interval[0] > 0,
        "every_class_improves": all(fold["extended_mae"] < fold["baseline_mae"] for fold in folds),
    }
    return {
        **result, "available": True, "partial": partial, "criteria": criteria, "folds": folds,
        "baseline_mae": base_mae, "extended_mae": added_mae, "relative_improvement": relative,
        "improvement_interval_95": interval,
        "groups": [
            {"group": name, "n": int((group == name).sum()), "baseline_mae": float(base_loss[group == name].mean()),
             "extended_mae": float(added_loss[group == name].mean())} for name in groups
        ],
        "predictions": [
            {"nfl_id": row["nfl_id"], "actual": row["plays"], "baseline": float(a), "extended": float(b)}
            for row, a, b in zip(rows, baseline, added, strict=True)
        ],
    }


def run_participation(root, output):
    """Execute the complete fixed family and retain every comparison."""
    plan = json.loads(PLAN.read_text())
    manifest = study_manifest(root, plan, PLAN, input_files=INPUTS)
    manifest.update(method=plan["validation"], numpy_version=np.__version__, scipy_version=scipy.__version__)
    cohort, diagnostics = build_participation(root)
    results = [compare_participation(cohort, row["id"], plan["seed"]) for row in plan["candidates"]]
    probabilities = [row["partial"]["p_two_sided"] if row["available"] else 1.0 for row in results]
    for result, adjusted in zip(results, false_discovery_control(probabilities, method="by"), strict=True):
        result["q_by"] = float(adjusted)
        if result["available"]:
            result["criteria"]["multiple_comparison_check"] = bool(adjusted < 0.05)
            result["supported"] = all(result["criteria"].values())
    after = study_manifest(root, plan, PLAN, input_files=INPUTS)
    if any(after[key] != manifest[key] for key in ("input_sha256", "source_sha256", "plan_file_sha256", "git_revision")):
        raise ValueError("The source or input files changed during execution.")
    command = f"PYTHONPATH={shlex.quote(str(PROJECT_ROOT / 'src'))} " + shlex.join([
        sys.executable, "-m", "bdb2027.opportunity_study", "--data-root", str(Path(root).resolve()),
        "--output", str(Path(output).resolve()),
    ])
    report = {
        "plan": plan, "manifest": manifest, "diagnostics": diagnostics, "cohort": cohort,
        "results": results, "command": command,
    }
    run_id = _json_digest(manifest)[:16]
    destination = Path(output) / run_id
    destination.mkdir(parents=True, exist_ok=True)
    (destination / "report.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    return report, destination


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root", required=True)
    parser.add_argument("--output", default=str(PROJECT_ROOT / "outputs/opportunity"))
    arguments = parser.parse_args()
    result, folder = run_participation(arguments.data_root, arguments.output)
    print(json.dumps({"folder": str(folder), "results": [
        {key: value for key, value in row.items() if key not in {"predictions", "groups"}}
        for row in result["results"]
    ]}, indent=2))
