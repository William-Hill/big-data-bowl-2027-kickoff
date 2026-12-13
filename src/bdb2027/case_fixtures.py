"""Check the workshop cases with fictional data before real execution."""
import csv
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory

from bdb2027.athleticism_fixture import _write, write_interior_line_fixture
from bdb2027.interior_line_study import run_interior_line
from bdb2027.opportunity_study import run_participation
from bdb2027.pedigree import audit_pedigree


def check_case_fixture(kind):
    """Run the selected calculation on known inputs and an explicit error case."""
    if kind == "pose":
        from bdb2027.pose_measurement import check_pose_fixture
        return check_pose_fixture()
    with TemporaryDirectory(prefix="bdb-case-") as directory:
        root = Path(directory)
        if kind == "pedigree":
            return _check_pedigree(root)
        raw = write_interior_line_fixture(root)
        runner = run_interior_line
        if kind == "opportunity":
            runner = run_participation
            with (raw / "combine_results.csv").open() as stream:
                rows = list(csv.DictReader(stream))
            _write(raw / "combine_results.csv", [{**row, "forty": 5.2, "ngs_college_production_score": 60} for row in rows])
            with (raw / "players.csv").open() as stream:
                picks = {row["nfl_id"]: float(row["draft_overall_pick"]) for row in csv.DictReader(stream)}
            with (raw / "player_play.csv").open() as stream:
                rows = [row for row in csv.DictReader(stream)
                        if int(row["play_id"]) < int(240 - 35 * math.log(picks[row["nfl_id"]]))]
            _write(raw / "player_play.csv", rows)
        report, _ = runner(root, root / "outputs")
        passed = report["results"][0]["supported"] if kind == "opportunity" else report["primary"]["decision"] == "exploratory_support"
        if not passed:
            raise ValueError("The known synthetic signal did not pass.")
        with (raw / "player_play.csv").open() as stream:
            reader = csv.DictReader(stream)
            first, columns = next(reader), reader.fieldnames
        with (raw / "player_play.csv").open("a", newline="") as stream:
            csv.DictWriter(stream, fieldnames=columns).writerow(first)
        try:
            runner(root, root / "outputs")
        except ValueError as error:
            if "unique" not in str(error):
                raise
        else:
            raise ValueError("The duplicate key did not stop execution.")
    return {"passed": True, "players": 72, "checks": [
        "The calculation recovers the known synthetic signal.",
        "The loader rejects an injected duplicate player-play key.",
    ], "scope": "These checks test code behavior. They do not establish a football claim or general agent reliability."}


def _check_pedigree(root):
    import pyarrow as pa
    import pyarrow.parquet as pq

    raw = root / "raw/bdb2027"
    raw.mkdir(parents=True)
    _write(raw / "players.csv", [
        {"nfl_id": str(index), "display_name": name, "draft_year": 2023,
         "college_name": "Fixture College", "college_conference": "Fixture Conference"}
        for index, name in enumerate(("Fixture Alpha", "Fixture Beta", "Fixture Gamma"))
    ])
    sources = root / "sources"
    sources.mkdir()
    rows = [
        {"season": 2018, "recruit_id": "a", "player_name": "Fixture Alpha", "stars": 3, "grade": 85.0, "position": "G", "team": "A"},
        {"season": 2018, "recruit_id": "b", "player_name": "Fixture Beta", "stars": None, "grade": None, "position": "G", "team": "B"},
        {"season": 2018, "recruit_id": "c", "player_name": "Fixture Beta", "stars": 4, "grade": 92.0, "position": "G", "team": "C"},
    ]
    pq.write_table(pa.Table.from_pylist(rows), sources / "cfb_recruits_2018.parquet")
    pilot = root / "pilot.json"
    pilot.write_text(json.dumps({"profiles": [{
        "name": "Fixture Alpha", "draft_year": 2023, "aliases": [], "recruit_id": "a",
        "recruit_class": 2018, "stars": 2, "rating": 0.78,
    }]}))
    report = audit_pedigree(root, sources, pilot)
    counts = report["summary"]
    if any(counts.get(key) != 1 for key in ("single_candidate", "multiple_candidates", "unmatched", "profiles_with_source_conflicts")):
        raise ValueError("The synthetic source audit failed.")
    if report["records"][1]["candidates"][0]["stars"] is not None or any(row["ready_for_model"] for row in report["records"]):
        raise ValueError("An unresolved rating entered the model.")
    return {"passed": True, "players": 3, "checks": [
        "The audit finds the known source conflict.",
        "The audit preserves ambiguous identities and missing stars.",
        "No unresolved candidate enters a model.",
    ], "scope": "These checks test the audit code. They do not verify the real player identities."}
