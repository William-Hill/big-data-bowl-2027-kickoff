"""Execute a staged experiment and preserve its evidence."""
import hashlib
import json
import re
import shlex
import sys
import threading
import time
import uuid
from datetime import UTC, datetime
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from bdb2027.athleticism_fixture import write_athleticism_fixture
from bdb2027.athleticism_inputs import build_athleticism_cohort
from bdb2027.athleticism_statistics import compare_athleticism
from bdb2027.files import (
    COMBINE_RESULTS_RELATIVE_PATH,
    GAMES_RELATIVE_PATH,
    PLAYER_PLAY_RELATIVE_PATH,
    PLAYERS_RELATIVE_PATH,
)
from bdb2027.io import data_file_path
from bdb2027.study_runner import PROJECT_ROOT, study_manifest

DEFAULT_PLAN = PROJECT_ROOT / "docs/athleticism-plan.json"
DEFAULT_OUTPUT = PROJECT_ROOT / "outputs/athleticism"
INPUTS = (PLAYERS_RELATIVE_PATH, COMBINE_RESULTS_RELATIVE_PATH, GAMES_RELATIVE_PATH, PLAYER_PLAY_RELATIVE_PATH)
LOCK = threading.Lock()


def _digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, allow_nan=False).encode()).hexdigest()


def _write(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def read_athleticism_plan(path=DEFAULT_PLAN):
    """Read the fixed plan and validate its execution parameters."""
    plan = json.loads(Path(path).read_text())
    if plan["id"] != "vertical-beyond-draft-v1" or plan["status"] != "exploratory" or plan["feature"] != "vertical":
        raise ValueError("Use the fixed exploratory vertical-jump plan.")
    for key in (
        "minimum_routes", "sensitivity_minimum_routes", "minimum_players",
        "minimum_fold_players", "minimum_training_players", "bootstrap_samples",
    ):
        if type(plan[key]) is not int or plan[key] < 1:
            raise ValueError(f"{key} must be a positive integer.")
    if plan["minimum_players"] < 10 or plan["seasons"] != [2023, 2024, 2025]:
        raise ValueError("Use the three recorded classes and at least ten players.")
    if not 0 < plan["minimum_relative_improvement"] < 1:
        raise ValueError("The error threshold must lie between zero and one.")
    if type(plan["seed"]) is not int or plan["seed"] < 0:
        raise ValueError("The seed must be a nonnegative integer.")
    if plan["sensitivity_minimum_routes"] < plan["minimum_routes"]:
        raise ValueError("The sensitivity must use at least the primary route threshold.")
    return plan


def check_athleticism_fixture(plan=None):
    """Run the real loader and model on known data, including a duplicate failure."""
    started = time.perf_counter()
    plan = plan or read_athleticism_plan()
    with TemporaryDirectory(prefix="bdb-athleticism-") as root:
        write_athleticism_fixture(root)
        cohort, diagnostics = build_athleticism_cohort(root, plan)
        result = compare_athleticism(cohort, plan)
        if len(cohort) != 72 or result["decision"] != "exploratory_support" or diagnostics["explicit_zero_yard_rows"] != 144:
            raise ValueError("The known synthetic example failed.")
        write_athleticism_fixture(root, duplicate=True)
        try:
            build_athleticism_cohort(root, plan)
        except ValueError as error:
            if "unique" not in str(error):
                raise
        else:
            raise ValueError("The loader failed to reject a duplicate.")
    return {
        "passed": True, "players": 72, "known_signal_detected": True, "duplicate_rejected": True,
        "explicit_zeros_checked": 144, "duration_seconds": time.perf_counter() - started,
        "scope": "These checks validate this calculation. They do not measure general agent reliability.",
    }


def _manifest(root, plan, path):
    manifest = study_manifest(
        root, plan, path, extra_sources=("scripts/athleticism_experiment.py",), input_files=INPUTS,
    )
    manifest.update(numpy_version=np.__version__, method=plan["validation"])
    return manifest


def _directory(run_id, output_root):
    if re.fullmatch(r"[0-9a-f]{20}", run_id) is None:
        raise ValueError("The run identifier is invalid.")
    return Path(output_root) / run_id


def prepare_athleticism(root, output_root=DEFAULT_OUTPUT, plan_path=DEFAULT_PLAN):
    """Check synthetic data, then build and save a new real-data cohort."""
    with LOCK:
        started = time.perf_counter()
        plan = read_athleticism_plan(plan_path)
        manifest = _manifest(root, plan, plan_path)
        fixture = check_athleticism_fixture(plan)
        cohort, diagnostics = build_athleticism_cohort(root, plan)
        if _manifest(root, plan, plan_path) != manifest:
            raise ValueError("The inputs changed during extraction.")
        fingerprint = _digest(manifest)
        run_id = fingerprint[:12] + uuid.uuid4().hex[:8]
        prepared = {
            "run_id": run_id, "fingerprint": fingerprint, "plan": plan, "manifest": manifest,
            "fixture": fixture, "cohort": cohort, "diagnostics": diagnostics, "cache_hit": False,
            "created_at": datetime.now(UTC).isoformat(), "prepare_seconds": time.perf_counter() - started,
        }
        destination = _directory(run_id, output_root)
        destination.mkdir(parents=True)
        _write(destination / "prepared.json", prepared)
        (destination / "prepared.sha256").write_text(_digest(prepared))
        return prepared


def evaluate_athleticism(root, run_id, output_root=DEFAULT_OUTPUT, plan_path=DEFAULT_PLAN):
    """Fit the recorded cohort only after its evidence passes integrity checks."""
    with LOCK:
        started = time.perf_counter()
        destination = _directory(run_id, output_root)
        prepared = json.loads((destination / "prepared.json").read_text())
        if _digest(prepared) != (destination / "prepared.sha256").read_text():
            raise ValueError("The prepared cohort changed.")
        plan = read_athleticism_plan(plan_path)
        if _manifest(root, plan, plan_path) != prepared["manifest"] or plan != prepared["plan"]:
            raise ValueError("The plan, source, or data changed after preparation. Build a new cohort.")
        primary = compare_athleticism(prepared["cohort"], plan)
        sensitivity_rows = [row for row in prepared["cohort"] if row["routes"] >= plan["sensitivity_minimum_routes"]]
        sensitivity = compare_athleticism(sensitivity_rows, plan)
        report = {
            **prepared, "primary": primary, "sensitivity": sensitivity,
            "evaluated_at": datetime.now(UTC).isoformat(), "model_seconds": time.perf_counter() - started,
            "human_review": "pending", "agent_reliability_evaluation": "not_performed",
            "method_notes": ["Class validation is retrospective. Earlier classes can use models fit on later classes."],
            "command": shlex.join([
                sys.executable, str(PROJECT_ROOT / "scripts/athleticism_experiment.py"), "--data-root", str(Path(root).resolve()),
            ]),
        }
        _write(destination / "report.json", report)
        (destination / "report.sha256").write_text(_digest(report))
        (destination / "report.md").write_text(athleticism_markdown(report))
        return report


def read_athleticism_report(run_id, output_root=DEFAULT_OUTPUT, *, data_root=None):
    """Read a saved report after its digest check."""
    directory = _directory(run_id, output_root)
    report = json.loads((directory / "report.json").read_text())
    if _digest(report) != (directory / "report.sha256").read_text():
        raise ValueError("The saved report changed.")
    if data_root is not None:
        for name, expected in report["manifest"]["input_sha256"].items():
            with data_file_path(name, data_root).open("rb") as stream:
                actual = hashlib.file_digest(stream, "sha256").hexdigest()
            if actual != expected:
                raise ValueError("This report does not match the server's current dataset.")
    return report


def athleticism_markdown(report):
    """Render the calculated evidence and its reproduction command."""
    primary = report["primary"]
    lines = [
        "# Athleticism beyond draft position", "", report["plan"]["question"], "",
        f"Run: `{report['run_id']}`. Status: exploratory.", "",
        f"Eligible players: {primary['n']}. Decision: {primary['decision']}.",
        f"Exclusions: {report['diagnostics']['excluded_players']}.", "",
    ]
    if primary["available"]:
        lines += [
            f"Draft-only MAE: {primary['baseline_mae']:.4f} yards per route.",
            f"Draft plus vertical MAE: {primary['extended_mae']:.4f} yards per route.",
            f"Relative improvement: {primary['relative_improvement']:.1%}.",
            f"MAE improvement interval: {primary['improvement_interval_95']}.",
            f"Adjusted correlation: {primary['partial_r']:.4f}; 95% interval: {primary['partial_interval_95']}.",
            "", "| Excluded class | Players | Training players | Baseline MAE | Extended MAE |",
            "| --- | ---: | ---: | ---: | ---: |",
            *[f"| {row['year']} | {row['n']} | {row['training_n']} | {row['baseline_mae']:.4f} | {row['extended_mae']:.4f} |"
              for row in primary["folds"]], "",
        ]
    else:
        lines += [primary["reason"], ""]
    lines += [
        f"Sensitivity: n={report['sensitivity']['n']}; decision={report['sensitivity']['decision']}.",
    ]
    sensitivity = report["sensitivity"]
    if sensitivity["available"]:
        lines += [
            f"Sensitivity MAE: {sensitivity['baseline_mae']:.4f} baseline; {sensitivity['extended_mae']:.4f} extended.",
            f"Sensitivity relative improvement: {sensitivity['relative_improvement']:.1%}.",
            f"Sensitivity error improvement interval: {sensitivity['improvement_interval_95']}.",
        ]
    lines += [
        "Human review: pending. General agent reliability: not evaluated.", "",
        *report["plan"]["limitations"], *report["method_notes"],
        "", "## Reproduce", "", "```sh", report["command"], "```", "",
    ]
    return "\n".join(lines)
