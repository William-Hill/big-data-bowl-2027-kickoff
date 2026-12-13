"""Execute and cache a workshop plan with input and source fingerprints."""
import hashlib
import json
import platform
import shlex
import shutil
import subprocess
import sys
import threading
from datetime import UTC, datetime
from pathlib import Path
from tempfile import NamedTemporaryFile

from bdb2027.files import (
    COMBINE_RESULTS_RELATIVE_PATH,
    COMBINE_TRACKING_RELATIVE_PATH,
    GAMES_RELATIVE_PATH,
    PLAYER_PLAY_RELATIVE_PATH,
    PLAYERS_RELATIVE_PATH,
)
from bdb2027.first_link import write_joined_csv
from bdb2027.io import data_file_path
from bdb2027.study import compare_players
from bdb2027.study_inputs import build_cohort

MODULE_ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = MODULE_ROOT.parents[1] if (MODULE_ROOT.parents[1] / "pyproject.toml").is_file() else Path.cwd()
DEFAULT_PLAN = PROJECT_ROOT / "docs/workshop-analysis-plan.json"
DEFAULT_OUTPUT = PROJECT_ROOT / "outputs/workshop"
INPUT_FILES = (
    PLAYERS_RELATIVE_PATH, COMBINE_RESULTS_RELATIVE_PATH,
    COMBINE_TRACKING_RELATIVE_PATH, GAMES_RELATIVE_PATH, PLAYER_PLAY_RELATIVE_PATH,
)
RUN_LOCK = threading.Lock()


def _digest(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


LOADED_SOURCE_HASHES = {str(path.relative_to(MODULE_ROOT)): _digest(path) for path in sorted(MODULE_ROOT.rglob("*.py"))}


def _json_digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, allow_nan=False).encode()).hexdigest()


def read_plan(path=DEFAULT_PLAN):
    """Read and validate the supported workshop specification."""
    plan = json.loads(Path(path).read_text())
    if plan["status"] != "exploratory" or plan["feature"] != "mean_speed_at_turn":
        raise ValueError("The workshop supports an exploratory speed-at-turn plan.")
    for key in ("minimum_plays", "sensitivity_minimum_plays", "minimum_players"):
        if type(plan[key]) is not int or plan[key] < 1:
            raise ValueError(f"{key} must be a positive integer.")
    if plan["minimum_players"] < 5:
        raise ValueError("The minimum cohort must contain at least five players.")
    if not plan["seasons"] or any(type(year) is not int or year not in (2023, 2024, 2025) for year in plan["seasons"]):
        raise ValueError("Use seasons from 2023 through 2025.")
    if not plan["drill"] or not plan["position"]:
        raise ValueError("Specify a drill and a position.")
    return plan


def study_manifest(data_root, plan, plan_path, extra_sources=(), input_files=INPUT_FILES):
    """Return input and source hashes. Reject source changes after startup."""
    current_sources = {str(path.relative_to(MODULE_ROOT)): _digest(path) for path in sorted(MODULE_ROOT.rglob("*.py"))}
    if current_sources != LOADED_SOURCE_HASHES:
        raise ValueError("Source files changed after process startup. Restart this study process before execution.")
    source_hashes = {f"bdb2027/{key}": value for key, value in current_sources.items()}
    for relative in ("scripts/workshop_experiment.py", "pyproject.toml", *extra_sources):
        path = PROJECT_ROOT / relative
        if path.is_file():
            source_hashes[relative] = _digest(path)
    inputs = {name: _digest(data_file_path(name, data_root)) for name in input_files}
    revision = "unavailable"
    if shutil.which("git"):
        result = subprocess.run(["git", "rev-parse", "HEAD"], cwd=PROJECT_ROOT, capture_output=True, text=True, check=False)
        if result.returncode == 0:
            revision = result.stdout.strip()
    return {
        "input_sha256": inputs,
        "source_sha256": source_hashes,
        "plan_sha256": _json_digest(plan),
        "plan_file_sha256": _digest(Path(plan_path)),
        "git_revision": revision,
        "source_note": "The file hashes identify the executed source, including any uncommitted changes.",
        "python_version": platform.python_version(),
        "method": "Deterministic OLS and leave-one-player-out validation; no random seed required.",
    }


def _write_json(path, value):
    text = json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n"
    temporary = None
    try:
        with NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, prefix=f".{path.name}.", delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(text)
        temporary.replace(path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def _result_text(result):
    if result["r"] is None:
        return f"Not estimable (n={result['n']})"
    interval = result["interval_95"]
    uncertainty = "95% interval unavailable" if interval is None else f"95% interval {interval[0]:.3f} to {interval[1]:.3f}"
    return f"r={result['r']:.3f}; {uncertainty}; n={result['n']}"


def report_markdown(report):
    """Render the report from calculated results rather than copied numbers."""
    primary = report["primary"]
    lines = [
        "# Exploratory workshop experiment", "", report["plan"]["question"], "",
        f"Run: `{report['run_id']}`", "", report["plan"]["prior_exposure"], "",
        "## Same-player comparison", "",
        f"- Eligible players: {primary['n']} of {primary['input_players']}.",
        f"- Exclusions: {json.dumps(primary['excluded'], sort_keys=True)}.",
        f"- Turn speed: {_result_text(primary['feature_correlation'])}.",
        f"- Negated forty: {_result_text(primary['forty_correlation'])}.",
        f"- Turn speed after linear adjustment for forty: {_result_text(primary['partial_correlation'])}.",
        "", "## Prediction diagnostic", "",
    ]
    validation = primary["validation"]
    if validation["available"]:
        lines += [
            f"- Forty-only MAE: {validation['baseline_mae_yards']:.3f} yards; n={primary['n']}.",
            f"- Forty plus turn-speed MAE: {validation['extended_mae_yards']:.3f} yards; n={primary['n']}.",
            f"- MAE improvement: {validation['mae_improvement_yards']:.3f} yards; positive means lower error.",
            f"- {validation['uncertainty']}",
        ]
    else:
        lines.append(validation["reason"])
    lines += [
        "", "## Decision", "", primary["decision_note"], "",
        "The feature detector still requires football review; statistical support alone does not validate the intended movement phase.",
        "", "## Planned sensitivity", "",
        f"At least {report['sensitivity']['minimum_plays']} plays: "
        f"{_result_text(report['sensitivity']['partial_correlation'])}.",
        "", "## Limitations", "",
        *[f"- {item}" for item in report["plan"]["limitations"]],
        "", "## Reproduce", "", "```sh", report["command"], "```", "",
    ]
    return "\n".join(lines)


def run_study(data_root, output_root=DEFAULT_OUTPUT, plan_path=DEFAULT_PLAN):
    """Run or retrieve a fingerprinted study and retain local evidence files."""
    with RUN_LOCK:
        plan = read_plan(plan_path)
        manifest = study_manifest(data_root, plan, plan_path)
        run_id = _json_digest(manifest)[:16]
        destination = Path(output_root) / run_id
        report_file = destination / "report.json"
        if report_file.is_file():
            cached = None
            try:
                cached = json.loads(report_file.read_text())
            except (json.JSONDecodeError, UnicodeDecodeError, FileNotFoundError):
                pass
            if isinstance(cached, dict) and cached.get("run_id") == run_id and cached.get("manifest") == manifest:
                return {**cached, "cache_hit": True}
        rows, diagnostics = build_cohort(data_root, plan)
        primary = compare_players(rows, plan["minimum_plays"], plan["minimum_players"])
        sensitivity = compare_players(rows, plan["sensitivity_minimum_plays"], plan["minimum_players"])
        # A source changed during extraction must not receive the old fingerprint.
        if study_manifest(data_root, plan, plan_path) != manifest:
            raise ValueError("Inputs or code changed during the run. Run the study again.")
        report = {
            "run_id": run_id, "status": "exploratory", "plan": plan, "manifest": manifest,
            "created_at": datetime.now(UTC).isoformat(), "primary": primary, "sensitivity": sensitivity,
            "diagnostics": diagnostics, "cache_hit": False,
            "command": shlex.join([
                sys.executable, str(PROJECT_ROOT / "scripts/workshop_experiment.py"),
                "--data-root", str(Path(data_root).resolve()), "--plan", str(Path(plan_path).resolve()),
                "--output", str(Path(output_root).resolve()),
            ]),
        }
        destination.mkdir(parents=True, exist_ok=True)
        write_joined_csv(rows, destination / "cohort.csv")
        _write_json(destination / "plan.json", plan)
        _write_json(destination / "manifest.json", manifest)
        _write_json(destination / "diagnostics.json", diagnostics)
        (destination / "report.md").write_text(report_markdown(report))
        _write_json(report_file, report)
        return report
