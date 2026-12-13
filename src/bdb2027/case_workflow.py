"""Expose aggregate evidence from the existing experiment modules."""
import json
from datetime import UTC, datetime

from bdb2027.interior_line_study import run_interior_line
from bdb2027.opportunity_study import run_participation
from bdb2027.pedigree import audit_pedigree
from bdb2027.pose_study import pose_summary, run_pose_study
from bdb2027.study_runner import PROJECT_ROOT, _digest, _json_digest

CATALOG = PROJECT_ROOT / "docs/experiment-catalog.json"
OUTPUT = PROJECT_ROOT / "outputs/cases"


def catalog():
    """Read the workshop index and fixed case descriptions."""
    return json.loads(CATALOG.read_text())


def execute_case(kind, root, execution_id, fixture, output=OUTPUT, recruiting_sources=None):
    """Calculate again, retain private evidence, and return an aggregate report."""
    folder = output / execution_id
    folder.mkdir(parents=True, exist_ok=True)
    case = catalog()["cases"][kind]
    if kind == "pose":
        report = run_pose_study(folder / "calculation")
        summary = pose_summary(report)
    elif kind == "opportunity":
        report, _ = run_participation(root, folder / "calculation")
        result = report["results"][0]
        supported = result["supported"]
        summary = {
            "decision": "Exploratory support" if supported else "Insufficient evidence",
            "headline": "Earlier picks generally got more chances to play." if supported else "The planned criteria did not pass.",
            "metrics": [["Players", result["n"]], ["Recorded appearances", sum(row["plays"] for row in report["cohort"])]],
            "interpretation": "This measures chances to play. It does not show that earlier picks played better.",
            "comparisons": [
                {"name": {"draft": "Draft position", "forty": "Forty time", "college": "College score"}[row["id"]],
                 "players": row["n"], "error_reduction_percent": round(100 * row["relative_improvement"], 2) if row["available"] else None,
                 "decision": "Passes exploratory criteria" if row["supported"] else "Does not pass"}
                for row in report["results"]
            ],
            "diagnostics": report["diagnostics"],
            "statistics": [{key: value for key, value in row.items() if key not in {"predictions"}} for row in report["results"]],
        }
        if result["available"]:
            summary["metrics"].append(["Lower prediction error", f"{100 * result['relative_improvement']:.2f}%"])
            names = {"DB": "defensive backs", "DL": "defensive linemen", "OL": "offensive linemen", "TE": "tight ends", "WR": "receivers"}
            worse = [f"{names[row['group']]} ({row['n']} players)" for row in result["groups"]
                     if row["extended_mae"] > row["baseline_mae"]]
            if worse:
                summary["interpretation"] += f" The model becomes less accurate for {', '.join(worse)}."
    elif kind == "interior":
        report, _ = run_interior_line(root, folder / "calculation")
        result = report["primary"]
        available = result["available"]
        decision = {"exploratory_support": "Exploratory support", "insufficient_evidence": "Insufficient evidence"}[result["decision"]]
        headline = "The comparison does not meet the planned criteria."
        if not available:
            headline = "The sample cannot support the planned comparison."
        elif result["decision"] == "exploratory_support":
            headline = "The comparison meets the exploratory criteria."
        if result["n"] < report["plan"]["minimum_players"]:
            decision = "Too few players"
        summary = {
            "decision": decision, "headline": headline,
            "metrics": [["Eligible players", result["n"]], ["Required players", report["plan"]["minimum_players"]],
                        ["Eligible plays", result["plays"]]],
            "interpretation": "The test compares players. Thousands of plays do not create more player examples.",
            "comparisons": [
                {"name": f"At least {report[label]['minimum_plays']} plays", "players": report[label]["n"],
                 "error_reduction_percent": round(100 * report[label]["relative_improvement"], 2) if report[label]["available"] else None,
                 "decision": report[label].get("reason", report[label]["decision"])}
                for label in ("primary", "sensitivity")
            ],
            "diagnostics": report["diagnostics"],
            "statistics": {label: {key: value for key, value in report[label].items() if key not in {"cohort", "predictions"}}
                           for label in ("primary", "sensitivity")},
        }
    else:
        sources = recruiting_sources or PROJECT_ROOT / "outputs/pedigree/inputs"
        report = audit_pedigree(root, sources)
        counts = report["summary"]
        checked = counts.get("source_checked_profiles", 0)
        conflict_count = counts.get("profiles_with_source_conflicts", 0)
        conflicts = [
            {"name": row["source_checked_profile"]["name"], "issues": row["issues"]}
            for row in report["records"] if row["source_checked_profile"] and row["issues"]
        ]
        summary = {
            "decision": "Source review required",
            "headline": "Resolve the source and identity questions before a performance test.",
            "metrics": [["NFL players", counts["players"]], ["Recruiting records", counts["source_rows"]],
                        ["Conflicts in checked profiles", f"{conflict_count} of {checked}" if checked else "None checked"]],
            "interpretation": "A high-school rating and a junior-college rating describe different assessment stages.",
            "comparisons": [
                {"name": label, "players": counts.get(key, 0), "error_reduction_percent": None, "decision": "Identity review required"}
                for label, key in (
                    ("One candidate", "single_candidate"), ("Multiple candidates", "multiple_candidates"), ("No candidate", "unmatched")
                )
            ],
            "diagnostics": {"coverage": counts, "selected_profile_conflicts": conflicts},
            "statistics": {"performance_test": "Not run", "model_ready_players": sum(row["ready_for_model"] for row in report["records"]),
                           "source_sha256": report["source_sha256"]},
        }
    private_path = folder / "private-report.json"
    private_path.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    public = {
        "execution_id": execution_id, "case": kind, "executed_at": datetime.now(UTC).isoformat(),
        "cached_result": False, "summary": summary, "fixture": fixture,
        "plan": json.loads((PROJECT_ROOT / "docs" / case["plan_file"]).read_text()),
        "manifest": report["manifest"], "limits": case["limits"], "human_review": "pending",
        "reproduce": f'PYTHONPATH=src python -m {case["module"]} --data-root "$BDB2027_DATA_ROOT"',
        "private_report_sha256": _digest(private_path), "catalog_sha256": _digest(CATALOG),
        "evidence_scope": "Aggregate results only. Player rows and predictions remain in the private local report.",
    }
    if kind == "pedigree":
        public["reproduce"] += " --output outputs/pedigree --download"
    if kind == "pose":
        public["reproduce"] = 'PYTHONPATH=src python -m bdb2027.pose_study --output outputs/pose'
        public["evidence_scope"] = "Synthetic geometry only. No competition data, football effect, or agent-reliability estimate."
    public["evidence_sha256"] = _json_digest(public)
    (folder / "evidence.json").write_text(json.dumps(public, indent=2, allow_nan=False) + "\n")
    return public
