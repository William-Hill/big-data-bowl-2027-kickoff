"""Verify the fixed experiment through its loader, model, and web interfaces."""
import csv
import json
import math
from copy import deepcopy
from functools import partial
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from bdb2027 import athleticism_runner as runner
from bdb2027.athleticism_fixture import write_athleticism_fixture
from bdb2027.athleticism_inputs import build_athleticism_cohort
from bdb2027.athleticism_statistics import compare_athleticism
from bdb2027.opportunity_study import build_participation, compare_participation, run_participation
from bdb2027.web.app import create_app


@pytest.fixture
def root(tmp_path):
    write_athleticism_fixture(tmp_path)
    return tmp_path


@pytest.fixture
def plan():
    return runner.read_athleticism_plan()


def _edit(root, filename, transform):
    path = root / "raw/bdb2027" / filename
    with path.open() as stream:
        rows = list(csv.DictReader(stream))
    rows = transform(rows)
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def test_known_signal_and_explicit_zero_rules_pass(root, plan):
    rows, diagnostics = build_athleticism_cohort(root, plan)
    result = compare_athleticism(rows, plan)
    assert len(rows) == 72
    assert diagnostics["explicit_zero_yard_rows"] == 144
    assert all(row["routes"] == 62 for row in rows)
    assert result["decision"] == "exploratory_support"
    assert result["extended_mae"] < 0.03
    assert result["relative_improvement"] > 0.8
    assert len(result["predictions"]) == 72
    assert {item["nfl_id"] for item in result["predictions"]} == {row["nfl_id"] for row in rows}
    assert all(fold["n"] == 24 and fold["training_n"] == 48 for fold in result["folds"])


def test_excluded_class_outcomes_do_not_change_its_predictions(root, plan):
    rows, _ = build_athleticism_cohort(root, plan)
    first = compare_athleticism(rows, plan)
    changed = deepcopy(rows)
    for row in changed:
        if row["draft_year"] == 2025:
            row["yards_per_route"] += 50
    second = compare_athleticism(changed, plan)
    a = [row for row in first["predictions"] if row["draft_year"] == 2025]
    b = [row for row in second["predictions"] if row["draft_year"] == 2025]
    assert [(row["baseline"], row["extended"]) for row in a] == [(row["baseline"], row["extended"]) for row in b]


def test_opposite_direction_cannot_support_the_hypothesis(root, plan):
    rows, _ = build_athleticism_cohort(root, plan)
    for row in rows:
        row["yards_per_route"] *= -1
    result = compare_athleticism(rows, plan)
    assert result["partial_r"] < 0
    assert result["decision"] == "insufficient_evidence"


def test_collinear_and_small_cohorts_are_explicitly_inconclusive(root, plan):
    rows, _ = build_athleticism_cohort(root, plan)
    assert compare_athleticism(rows[:10], plan)["available"] is False
    for row in rows:
        row["vertical"] = 30
    assert compare_athleticism(rows, plan)["available"] is False


def test_missing_completed_yards_are_excluded_instead_of_zero(root, plan):
    def change(rows):
        rows[0]["rec_yards"] = "NA"
        return rows
    _edit(root, "player_play.csv", change)
    rows, diagnostics = build_athleticism_cohort(root, plan)
    assert diagnostics["excluded_plays"]["unresolved_missing_receiving_yards"] == 1
    assert rows[0]["routes"] == 61


def test_other_seasons_and_nullified_routes_cannot_enter_the_outcome(root, plan):
    def change(rows):
        original = rows[0]
        rows.extend([
            {**original, "game_id": "fixture-2024", "play_id": "later", "rec_yards": "999"},
            {**original, "play_id": "penalty", "play_nullified_by_penalty": "Y", "rec_yards": "999"},
        ])
        return rows
    before, _ = build_athleticism_cohort(root, plan)
    _edit(root, "player_play.csv", change)
    after, diagnostics = build_athleticism_cohort(root, plan)
    assert before == after
    assert diagnostics["excluded_plays"]["outside_rookie_regular_season"] == 1
    assert diagnostics["excluded_plays"]["nullified_or_unknown_penalty"] == 1


def test_duplicate_source_keys_stop_the_loader(root, plan):
    write_athleticism_fixture(root, duplicate=True)
    with pytest.raises(ValueError, match="unique"):
        build_athleticism_cohort(root, plan)


def test_orphan_game_stops_the_join(root, plan):
    def change(rows):
        rows[0]["game_id"] = "absent"
        return rows
    _edit(root, "player_play.csv", change)
    with pytest.raises(ValueError, match="join to a game"):
        build_athleticism_cohort(root, plan)


def test_missing_feature_is_one_recorded_exclusion(root, plan):
    def change(rows):
        rows[0]["vertical"] = "NA"
        return rows
    _edit(root, "combine_results.csv", change)
    rows, diagnostics = build_athleticism_cohort(root, plan)
    assert len(rows) == 71
    assert diagnostics["excluded_players"] == {"missing_vertical": 1}


def test_fixture_uses_the_actual_loader_and_detects_the_duplicate():
    result = runner.check_athleticism_fixture()
    assert result["passed"] and result["duplicate_rejected"]


def test_pipeline_rejects_changed_preparation_and_retains_complete_evidence(root, tmp_path):
    output = tmp_path / "results"
    prepared = runner.prepare_athleticism(root, output)
    report = runner.evaluate_athleticism(root, prepared["run_id"], output)
    assert runner.read_athleticism_report(report["run_id"], output) == report
    assert report["human_review"] == "pending"
    assert report["agent_reliability_evaluation"] == "not_performed"
    assert len(report["manifest"]["input_sha256"]) == 4
    assert report["cache_hit"] is False
    path = output / report["run_id"] / "prepared.json"
    changed = json.loads(path.read_text())
    changed["cohort"][0]["yards_per_route"] = 999
    path.write_text(json.dumps(changed))
    with pytest.raises(ValueError, match="cohort changed"):
        runner.evaluate_athleticism(root, prepared["run_id"], output)


def test_source_data_change_requires_new_preparation(root, tmp_path):
    output = tmp_path / "results"
    prepared = runner.prepare_athleticism(root, output)
    path = root / "raw/bdb2027/players.csv"
    path.write_text(path.read_text() + "\n")
    with pytest.raises(ValueError, match="changed after preparation"):
        runner.evaluate_athleticism(root, prepared["run_id"], output)


def test_web_stages_and_evidence_match_the_calculation(root, tmp_path, monkeypatch):
    output = tmp_path / "web-results"
    for name in ("prepare_athleticism", "evaluate_athleticism", "read_athleticism_report"):
        monkeypatch.setattr(runner, name, partial(getattr(runner, name), output_root=output))
    client = TestClient(create_app(root))
    assert client.get("/athleticism.html").status_code == 200
    assert client.get("/api/athleticism/plan").json()["feature"] == "vertical"
    assert client.post("/api/athleticism/fixture").json()["passed"]
    prepared = client.post("/api/athleticism/prepare").json()
    result = client.post(f"/api/athleticism/run/{prepared['run_id']}").json()
    assert result["primary"]["decision"] == "exploratory_support"
    assert client.get(f"/api/athleticism/report/{prepared['run_id']}").json() == result
    assert client.post("/api/athleticism/run/not-a-run").status_code == 400
    assert len(list(Path(output).glob("*/report.json"))) == 1
    other = tmp_path / "other-data"
    write_athleticism_fixture(other)
    with (other / "raw/bdb2027/players.csv").open("a") as stream:
        stream.write("\n")
    other_client = TestClient(create_app(other))
    assert other_client.get(f"/api/athleticism/report/{prepared['run_id']}").status_code == 400


@pytest.fixture
def participation_root(root):
    def add_measurements(rows):
        for row in rows:
            index = int(row["nfl_id"]) % 100
            row["forty"] = 4.3 + (index % 4) * 0.15
            row["ngs_college_production_score"] = 50 + (index % 5) * 8
        return rows

    def select_plays(rows):
        selected = []
        for row in rows:
            index = int(row["nfl_id"]) % 100
            pick, forty = 10 + (index // 4) * 30, 4.3 + (index % 4) * 0.15
            count = round(math.expm1(4.5 - 0.3 * math.log(pick) - 0.9 * (forty - 4.3)))
            if int(row["play_id"]) < count:
                selected.append(row)
        return selected

    _edit(root, "combine_results.csv", add_measurements)
    _edit(root, "player_play.csv", select_plays)
    return root


def test_participation_workflow_recovers_known_signals(participation_root, tmp_path):
    report, folder = run_participation(participation_root, tmp_path / "participation")
    results = {row["id"]: row for row in report["results"]}
    assert results["draft"]["supported"]
    assert results["forty"]["supported"]
    assert all(row["n"] == 72 for row in results.values())
    assert json.loads((folder / "report.json").read_text()) == report


def test_participation_contract_excludes_absence_and_rejects_duplicates(participation_root):
    absent = "202300"
    _edit(participation_root, "player_play.csv", lambda rows: [row for row in rows if row["nfl_id"] != absent])
    cohort, audit = build_participation(participation_root)
    assert len(cohort) == 71
    assert audit["excluded_players"]["no_recorded_rookie_pass_participation"] == 1
    assert all(row["plays"] > 0 for row in cohort)
    _edit(participation_root, "player_play.csv", lambda rows: rows + [rows[0]])
    with pytest.raises(ValueError, match="unique"):
        build_participation(participation_root)


def test_participation_class_predictions_exclude_that_class(participation_root):
    cohort, _ = build_participation(participation_root)
    first = compare_participation(cohort, "forty", 123)
    changed = deepcopy(cohort)
    for row in changed:
        if row["year"] == 2025:
            row["plays"] += 100
    second = compare_participation(changed, "forty", 123)
    keys = {row["nfl_id"] for row in cohort if row["year"] == 2025}
    a = [(row["baseline"], row["extended"]) for row in first["predictions"] if row["nfl_id"] in keys]
    b = [(row["baseline"], row["extended"]) for row in second["predictions"] if row["nfl_id"] in keys]
    assert a == b
