"""Run a fixed synthetic counterexample and preserve its inputs and evidence."""
import argparse
import hashlib
import json
import math
import platform
import random
import shlex
import shutil
import statistics
import subprocess
import uuid
from collections import defaultdict
from copy import deepcopy
from pathlib import Path

from bdb2027 import study_runner
from bdb2027.pose_measurement import check_pose_fixture, lateral_offset, measure_window
from bdb2027.study_runner import PROJECT_ROOT, _digest, _json_digest, _write_json

PLAN = PROJECT_ROOT / "docs/pose-plan.json"
CONDITIONS = (
    "complete", "peak_frames_missing", "peak_joint_missing",
    "early_frames_missing", "endpoint_missing", "wider_peak_gap",
)


def _trials(plan):
    rng = random.Random(plan["seed"])
    for player in range(plan["players"]):
        peak, center, width = rng.uniform(0.4, 1), rng.randint(24, 36), rng.randint(12, 18)
        frames = [
            {"frame": index, "time": index / 60,
             "pelvis": [0.5 * (0.1 + (peak - 0.1) * max(0, 1 - abs(index - center) / width)), 0, 0.9],
             "left_foot": [-0.25, 0, 0], "right_foot": [0.25, 0, 0]}
            for index in range(61)
        ]
        for condition in CONDITIONS:
            observed = deepcopy(frames)
            radius = plan["sensitivity_gap_radius_frames"] if condition == "wider_peak_gap" else plan["primary_gap_radius_frames"]
            if condition in {"peak_frames_missing", "wider_peak_gap"}:
                observed = [frame for frame in observed if abs(frame["frame"] - center) > radius]
            elif condition == "peak_joint_missing":
                for frame in observed:
                    if abs(frame["frame"] - center) <= radius:
                        frame["pelvis"] = None
            elif condition == "early_frames_missing":
                observed = [frame for frame in observed if not 3 <= frame["frame"] <= 11]
            elif condition == "endpoint_missing":
                observed.pop()
            yield {"player": f"fictional-{player + 1:03}", "condition": condition, "known_peak": peak, "frames": observed}


def run_pose_study(output, plan_path=PLAN):
    """Generate, read, measure, and save the fixed synthetic study."""
    plan_bytes = Path(plan_path).read_bytes()
    plan_file_hash = hashlib.sha256(plan_bytes).hexdigest()
    plan = json.loads(plan_bytes)
    if (plan["fps"], plan["duration_seconds"], plan["conditions"]) != (60, 1, list(CONDITIONS)):
        raise ValueError("This fixture supports the declared 60 Hz, one-second, six-condition design.")
    if type(plan["players"]) is not int or not 1 <= plan["players"] <= 1000:
        raise ValueError("Use between one and 1,000 fictional players.")
    if any(type(plan[key]) is not int or not 1 <= plan[key] <= 10
           for key in ("primary_gap_radius_frames", "sensitivity_gap_radius_frames")):
        raise ValueError("Use a gap radius from one through ten frames.")
    if plan["maximum_gap_intervals"] != 1.5:
        raise ValueError("This experiment fixes the continuity rule at 1.5 frame intervals.")
    fixture = check_pose_fixture()
    output_root = Path(output)
    source_paths = [Path(__file__), Path(__file__).with_name("pose_measurement.py"),
                    Path(__file__).with_name("study_runner.py")]
    sources = {path.name: _digest(path) for path in source_paths}
    if any(study_runner.LOADED_SOURCE_HASHES.get(name) != digest for name, digest in sources.items()):
        raise ValueError("Source files changed after startup. Restart the pose process.")
    output = output_root / uuid.uuid4().hex
    output.mkdir(parents=True, exist_ok=False)
    inputs = output / "synthetic-inputs.jsonl"
    with inputs.open("w") as stream:
        for trial in _trials(plan):
            stream.write(json.dumps(trial, allow_nan=False) + "\n")
    rows, examples, seen = [], {}, set()
    input_hash = _digest(inputs)
    with inputs.open() as stream:
        for line in stream:
            trial = json.loads(line)
            key = (trial["player"], trial["condition"])
            if key in seen:
                raise ValueError("A player-condition key is duplicated.")
            seen.add(key)
            result = measure_window(trial["frames"], plan["fps"], plan["duration_seconds"], plan["maximum_gap_intervals"])
            error = 100 * (trial["known_peak"] - result["naive_peak"]) / trial["known_peak"]
            rows.append({**result, "player": trial["player"], "condition": trial["condition"],
                         "known_peak": trial["known_peak"], "understatement_percent": error})
            if trial["player"] == "fictional-001":
                examples[trial["condition"]] = [[frame["time"], lateral_offset(frame)] for frame in trial["frames"]]
    if (_digest(inputs) != input_hash or _digest(Path(plan_path)) != plan_file_hash
            or sources != {path.name: _digest(path) for path in source_paths}):
        raise ValueError("The inputs or source changed during execution.")
    groups = defaultdict(list)
    for row in rows:
        groups[row["condition"]].append(row)
    comparisons = []
    for condition in CONDITIONS:
        group = groups[condition]
        comparisons.append({
            "condition": condition, "players": len(group),
            "understated": sum(row["understatement_percent"] > 1e-9 for row in group),
            "mean_understatement_percent": statistics.mean(row["understatement_percent"] for row in group),
            "accepted": sum(row["available"] for row in group),
            "rejected": sum(not row["available"] for row in group),
            "maximum_absolute_error": max(abs(row["known_peak"] - row["naive_peak"]) for row in group),
        })
    passed = (
        all(math.isclose(row["accepted_peak"], row["known_peak"], abs_tol=1e-12) for row in groups["complete"])
        and all(row["understatement_percent"] > 1e-9 for row in groups["peak_frames_missing"])
        and all(not row["available"] for row in rows if row["condition"] != "complete")
    )
    revision = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=PROJECT_ROOT, capture_output=True, text=True, check=False,
    ) if shutil.which("git") else None
    revision_id = revision.stdout.strip() if revision and revision.returncode == 0 else "unavailable"
    report = {
        "status": "synthetic demonstration", "plan": plan, "fixture": fixture, "criteria_passed": passed,
        "output_directory": str(output.resolve()),
        "players": plan["players"], "repetitions": plan["players"], "versions": len(rows),
        "comparisons": comparisons, "measurements": rows,
        "example": {"scope": "First fictional repetition; three-joint fixture, not competition data.",
                    "complete": examples["complete"], "observed": examples["peak_frames_missing"],
                    "known_peak": groups["complete"][0]["known_peak"]},
        "manifest": {"input_sha256": {inputs.name: input_hash}, "source_sha256": sources,
                     "plan_sha256": _json_digest(plan), "plan_file_sha256": plan_file_hash, "git_revision": revision_id,
                     "python_version": platform.python_version(), "seed": plan["seed"],
                     "data_origin": "Generated fictional geometry. No competition data or player measurements.",
                     "source_note": "File hashes identify the source, including uncommitted changes."},
        "statistical_evidence": "No inference about football players. No confidence interval applies to this constructed counterexample.",
        "command": "PYTHONPATH=src " + shlex.join([
            "python", "-m", "bdb2027.pose_study", "--output", str(output_root.resolve()),
            "--plan", str((output / "plan.json").resolve()),
        ]),
    }
    (output / "plan.json").write_bytes(plan_bytes)
    _write_json(output / "report.json", report)
    return report


def pose_summary(report):
    """Present the counterexample without treating abstention as prediction accuracy."""
    primary = report["comparisons"][1]
    labels = {
        "complete": "Complete reference", "peak_frames_missing": "Peak frames missing",
        "peak_joint_missing": "Peak pelvis joint missing", "early_frames_missing": "Early gap control",
        "endpoint_missing": "Endpoint missing", "wider_peak_gap": "Wider peak gap: sensitivity",
    }
    return {
        "decision": "Synthetic counterexample passes" if report["criteria_passed"] else "Synthetic checks fail",
        "headline": "The same motion looks smaller when its peak is missing.",
        "metrics": [["Fictional players", report["players"]], ["Primary peaks understated", primary["understated"]],
                    ["Mean peak understatement", f"{primary['mean_understatement_percent']:.1f}%"]],
        "interpretation": "The guard rejects incomplete measurements. It does not recover missing motion or prove a football skill.",
        "comparisons": [
            {"name": labels[row["condition"]], "players": row["players"],
             "metric_text": f"{row['mean_understatement_percent']:.1f}%",
             "decision": f"{row['accepted']} accepted; {row['rejected']} rejected"}
            for row in report["comparisons"]
        ],
        "diagnostics": {"versions": report["versions"], "independent_football_players": 0,
                        "same_fictional_players_in_each_condition": True},
        "statistics": {"conditions": report["comparisons"], "uncertainty": report["statistical_evidence"]},
        "example": report["example"],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=PROJECT_ROOT / "outputs/pose")
    parser.add_argument("--plan", type=Path, default=PLAN)
    args = parser.parse_args()
    report = run_pose_study(args.output, args.plan)
    print(json.dumps({"output": report["output_directory"], "players": report["players"], "criteria_passed": report["criteria_passed"],
                      "comparisons": report["comparisons"]}, indent=2))


if __name__ == "__main__":
    main()
