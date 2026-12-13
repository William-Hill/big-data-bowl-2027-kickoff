"""Save the discovery decision before one reserved-player validation."""
import hashlib
import json
from collections import Counter
from pathlib import Path

import numpy
import scipy

from bdb2027.search_inputs import FEATURE_NAMES, build_search_inputs, candidate_family
from bdb2027.search_statistics import select_candidate, validate_candidate
from bdb2027.study_runner import PROJECT_ROOT, study_manifest

DEFAULT_SEARCH_PLAN = PROJECT_ROOT / "docs/hypothesis-search-plan.json"
DEFAULT_SEARCH_OUTPUT = PROJECT_ROOT / "outputs/search"


def _digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, allow_nan=False).encode()).hexdigest()


def _write(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def _read_plan(path):
    plan = json.loads(Path(path).read_text())
    if plan["status"] != "exploratory" or not 0 < plan["discovery_fraction"] < 1:
        raise ValueError("The search requires an exploratory plan and a valid split fraction.")
    for key in ("minimum_discovery_players", "minimum_validation_players", "bootstrap_samples"):
        if type(plan[key]) is not int or plan[key] < 10:
            raise ValueError(f"{key} must be an integer of at least ten.")
    if not 0 < plan["minimum_relative_error_improvement"] < 1:
        raise ValueError("Set a relative error threshold between zero and one.")
    if type(plan.get("additional_prior_tests", 0)) is not int or plan.get("additional_prior_tests", 0) < 0:
        raise ValueError("The count of prior tests must be a non-negative integer.")
    candidates = candidate_family(plan)
    if not candidates or len({row["id"] for row in candidates}) != len(candidates):
        raise ValueError("The candidate family must be nonempty and unique.")
    for row in candidates:
        if row["feature"] not in FEATURE_NAMES or type(row["minimum_plays"]) is not int or row["minimum_plays"] < 1:
            raise ValueError("Each candidate requires a supported feature and a positive opportunity threshold.")
    return plan


def _manifest(root, plan, path):
    manifest = study_manifest(root, plan, path, extra_sources=("scripts/hypothesis_search.py",))
    manifest["libraries"] = {"numpy": numpy.__version__, "scipy": scipy.__version__}
    manifest["method"] = "A fixed discovery split selects one candidate. Reserved players assess the frozen models."
    return manifest


def discovery_markdown(selection):
    """Render every planned candidate, including failed eligibility checks."""
    lines = [
        "# Exploratory discovery ledger", "",
        f"Selected candidate: `{selection['selected_id']}`.", "",
        "The table contains every candidate. No validation outcomes enter candidate selection.", "",
        "| Candidate | Discovery n | Validation n | Adjusted r | BY q | Relative MAE improvement | Status |",
        "| --- | ---: | ---: | ---: | ---: | ---: | --- |",
    ]
    for result in selection["results"]:
        discovery = result.get("discovery")
        values = (
            f"{discovery['partial']['r']:.3f} | {result['discovery_q_by']:.3f} | "
            f"{discovery['relative_loo_improvement']:.1%}" if discovery else "— | 1.000 | —"
        )
        lines.append(
            f"| {result['id']} | {result['n_discovery']} | {result['n_validation']} | {values} | "
            f"{result.get('reason', result['status'])} |"
        )
    return "\n".join(lines) + "\n"


def validation_markdown(result):
    """Render the validation evidence without a replacement candidate."""
    lines = ["# Exploratory validation", "", result.get("interpretation", "No candidate meets the discovery selection rule."), ""]
    if "primary" not in result:
        return "\n".join(lines)
    lines += [f"Candidate: `{result['selected_id']}`.", "", f"Error unit: {result['outcome_unit']}. {result['outcome_sign']}", ""]
    for label in ("primary", "sensitivity"):
        evidence = result[label]
        lines += [f"## {label.capitalize()}", "", f"Players: {evidence['n']}. Status: {evidence['status']}.", ""]
        if evidence["status"] != "evaluated":
            continue
        partial = evidence["partial"]
        lines += [
            f"Adjusted r: {partial['r']:.3f}. 95% interval: {partial['interval_95'][0]:.3f} to {partial['interval_95'][1]:.3f}.",
            f"Baseline MAE: {evidence['baseline_mae']:.4f}. Extended MAE: {evidence['extended_mae']:.4f}.",
            f"Relative error improvement: {evidence['relative_improvement']:.1%}.",
            f"MAE improvement interval: {evidence['mae_improvement_interval_95'][0]:.4f} "
            f"to {evidence['mae_improvement_interval_95'][1]:.4f}.",
            "",
        ]
        if evidence["out_of_range_predictions"] is not None:
            lines += [f"Predictions outside zero to one: {evidence['out_of_range_predictions']}.", ""]
    lines += [
        "The models use discovery-fitted coefficients. The bootstrap interval conditions on those models.",
        "The validation correlation uses a separate fit on validation players.",
        "Earlier analysis inspected parts of this dataset. This is exploratory evidence, not an independent replication.",
        "",
    ]
    return "\n".join(lines)


def discover(root, plan_path=DEFAULT_SEARCH_PLAN, output_root=DEFAULT_SEARCH_OUTPUT):
    """Save the complete search and its selection before validation."""
    plan_path = Path(plan_path).resolve()
    plan = _read_plan(plan_path)
    manifest = _manifest(root, plan, plan_path)
    destination = Path(output_root) / _digest(manifest)[:16]
    receipt_path = destination / "receipt.json"
    if receipt_path.exists():
        receipt = json.loads(receipt_path.read_text())
        selection = json.loads((destination / "selection.json").read_text())
        if _digest(selection) != receipt["selection_sha256"]:
            raise ValueError("The saved selection changed.")
        return {"run_directory": str(destination), "selected_id": selection["selected_id"], "cache_hit": True}
    inputs = build_search_inputs(root, plan)
    selection = select_candidate(inputs, plan)
    if _manifest(root, plan, plan_path) != manifest:
        raise ValueError("The inputs changed during discovery.")
    destination.mkdir(parents=True, exist_ok=True)
    _write(destination / "plan.json", plan)
    _write(destination / "inputs.json", inputs)
    _write(destination / "selection.json", selection)
    _write(destination / "manifest.json", manifest)
    (destination / "discovery.md").write_text(discovery_markdown(selection))
    receipt = {
        "plan_path": str(plan_path), "data_root": str(Path(root).resolve()),
        "inputs_sha256": _digest(inputs), "selection_sha256": _digest(selection), "plan_sha256": _digest(plan),
    }
    _write(receipt_path, receipt)
    return {
        "run_directory": str(destination), "selected_id": selection["selected_id"], "cache_hit": False,
        "candidates": len(selection["results"]), "statuses": dict(Counter(row["status"] for row in selection["results"])),
    }


def validate(run_directory):
    """Verify saved evidence, then evaluate only the recorded selection."""
    directory = Path(run_directory)
    receipt = json.loads((directory / "receipt.json").read_text())
    inputs = json.loads((directory / "inputs.json").read_text())
    selection = json.loads((directory / "selection.json").read_text())
    plan = json.loads((directory / "plan.json").read_text())
    for name, value in (("inputs", inputs), ("selection", selection), ("plan", plan)):
        if _digest(value) != receipt[f"{name}_sha256"]:
            raise ValueError(f"The saved {name} changed.")
    if _manifest(receipt["data_root"], plan, receipt["plan_path"]) != json.loads((directory / "manifest.json").read_text()):
        raise ValueError("The source, plan, or data changed after candidate selection.")
    if select_candidate(inputs, plan) != selection:
        raise ValueError("The recorded selection does not match the discovery rule.")
    result_path = directory / "validation.json"
    result = validate_candidate(inputs, plan, selection)
    if result_path.exists():
        if json.loads(result_path.read_text()) != result:
            raise ValueError("The saved validation result changed.")
        return result
    _write(result_path, result)
    (directory / "validation.md").write_text(validation_markdown(result))
    return result
