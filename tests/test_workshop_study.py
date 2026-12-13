"""Verify cohort contracts and incremental comparisons on synthetic data."""
import csv
import json
import math
from copy import deepcopy
from itertools import product
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from bdb2027.study import compare_players
from bdb2027.study_inputs import build_cohort
from bdb2027.study_runner import read_plan, run_study
from bdb2027.web.app import create_app


def synthetic_players():
    """Return independent predictors and an exactly linear outcome."""
    rows = []
    for index in range(24):
        forty = 4.3 + (index % 6) * 0.08
        feature = 2.0 + (index // 6) * 0.6
        rows.append({
            "nfl_id": str(index + 1), "forty": forty, "feature": feature,
            "separation": 1 + 0.5 * forty + 0.7 * feature,
            "plays": 24, "position": "WR",
        })
    return rows


def test_added_signal_reduces_error_for_the_same_held_out_players():
    result = compare_players(synthetic_players())
    assert result["n"] == 24
    assert result["feature_correlation"]["n"] == result["forty_correlation"]["n"] == 24
    assert result["partial_correlation"]["r"] == pytest.approx(1)
    assert result["validation"]["extended_mae_yards"] == pytest.approx(0, abs=1e-10)
    assert result["validation"]["baseline_mae_yards"] > 0.3
    assert {row["nfl_id"] for row in result["validation"]["predictions"]} == set(result["cohort_ids"])


def test_partial_correlation_and_interval_match_an_orthogonal_example():
    rows = [
        {"nfl_id": str(index), "forty": 4.5 + 0.1 * baseline, "feature": 3 + feature,
         "separation": 12 + 2 * baseline + 3 * feature + 4 * noise, "plays": 24}
        for index, (baseline, feature, noise) in enumerate(product([-1, 1], repeat=3))
    ]
    result = compare_players(rows)["partial_correlation"]
    assert result["r"] == pytest.approx(0.6)
    expected = [math.tanh(math.atanh(0.6) + sign * 1.96 / math.sqrt(8 - 4)) for sign in [-1, 1]]
    assert result["interval_95"] == pytest.approx(expected)


def test_absent_measurements_are_not_replaced_by_zero():
    rows = synthetic_players()
    rows[0]["forty"] = None
    rows[1]["feature"] = None
    rows[2]["plays"] = 2
    result = compare_players(rows)
    assert result["n"] == 21
    assert result["excluded"] == {"missing_forty": 1, "missing_feature": 1, "insufficient_plays": 1}
    assert all(result[key]["n"] == 21 for key in ("feature_correlation", "forty_correlation", "partial_correlation"))


def test_duplicate_player_join_fails_instead_of_inflating_the_sample():
    rows = synthetic_players()
    with pytest.raises(ValueError, match="unique"):
        compare_players(rows + [rows[0]])


@pytest.mark.parametrize("key,value", [("forty", 0), ("feature", float("inf")), ("separation", -1)])
def test_invalid_measurements_fail_the_contract(key, value):
    rows = synthetic_players()
    rows[0][key] = value
    with pytest.raises(ValueError):
        compare_players(rows)


def test_collinear_feature_cannot_produce_an_incremental_claim():
    rows = synthetic_players()
    for row in rows:
        row["feature"] = row["forty"] * 2
    result = compare_players(rows)
    assert result["partial_correlation"]["r"] is None
    assert result["validation"]["available"] is False
    assert result["decision"] == "insufficient_evidence"


def test_empty_cohort_is_an_explicit_inconclusive_result():
    result = compare_players([])
    assert result["n"] == 0
    assert result["partial_correlation"]["interval_95"] is None
    assert result["decision"] == "insufficient_evidence"


def test_held_out_outcome_does_not_affect_its_own_prediction():
    rows = synthetic_players()
    first = compare_players(rows)
    changed = deepcopy(rows)
    changed[0]["separation"] += 100
    second = compare_players(changed)
    old = next(row for row in first["validation"]["predictions"] if row["nfl_id"] == "1")
    new = next(row for row in second["validation"]["predictions"] if row["nfl_id"] == "1")
    assert old["baseline"] == new["baseline"]
    assert old["extended"] == new["extended"]


def _write_csv(path, columns, rows):
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


@pytest.fixture
def study_root(bdb2027_data_root):
    """Replace fixture tables with a synthetic receiver cohort."""
    raw = bdb2027_data_root / "raw/bdb2027"
    rows = synthetic_players()
    _write_csv(raw / "players.csv", ["nfl_id", "nfl_position", "draft_year"], [
        {"nfl_id": row["nfl_id"], "nfl_position": "WR", "draft_year": 2023} for row in rows
    ])
    _write_csv(raw / "combine_results.csv", ["nfl_id", "forty", "draft_year"], [
        {"nfl_id": row["nfl_id"], "forty": row["forty"], "draft_year": 2023} for row in rows
    ])
    _write_csv(raw / "games.csv", ["game_id", "season", "season_type"], [
        {"game_id": "game", "season": 2023, "season_type": "REG"},
        {"game_id": "preseason", "season": 2023, "season_type": "PRE"},
    ])
    frames = []
    for row in rows:
        for index, heading in enumerate([0, 0, 45, 90, 90]):
            frames.append({
                "nfl_id": row["nfl_id"], "event_id": "combine", "drill_name": "COMEBACK_ROUTE_RIGHT",
                "attempt": 1, "time": index / 10, "s": row["feature"], "dir": heading,
                "entity_type": "PLAYER", "draft_year": 2023, "x": index, "y": index,
            })
    _write_csv(raw / "combine_tracking.csv", list(frames[0]), frames)
    plays = []
    for row in rows:
        for index in range(24):
            plays.append({
                "nfl_id": row["nfl_id"], "game_id": "game", "play_id": index,
                "team_abbr": "A", "possession_team": "A", "pass_result": "C",
                "play_nullified_by_penalty": "N", "route_ran": "IN",
                "separation_at_pass_forward": row["separation"],
            })
    plays += [
        {**plays[0], "play_id": "penalty", "play_nullified_by_penalty": "Y", "separation_at_pass_forward": 99},
        {**plays[0], "play_id": "run", "pass_result": "NA", "separation_at_pass_forward": 99},
        {**plays[0], "play_id": "no-route", "route_ran": "NA", "separation_at_pass_forward": 99},
        {**plays[0], "play_id": "defense", "possession_team": "B", "separation_at_pass_forward": 99},
        {**plays[0], "play_id": "no-separation", "separation_at_pass_forward": ""},
        {**plays[0], "play_id": "penalty-no-route", "play_nullified_by_penalty": "Y", "route_ran": "NA"},
        {**plays[0], "game_id": "preseason", "separation_at_pass_forward": 99},
    ]
    _write_csv(raw / "player_play.csv", list(plays[0]), plays)
    return bdb2027_data_root


def test_pipeline_excludes_ineligible_plays_and_matches_known_answers(study_root):
    rows, diagnostics = build_cohort(study_root, read_plan())
    assert len(rows) == 24
    actual = {row["nfl_id"]: row for row in rows}
    for expected in synthetic_players():
        row = actual[expected["nfl_id"]]
        assert row["plays"] == 24
        assert row["feature"] == pytest.approx(expected["feature"])
        assert row["separation"] == pytest.approx(expected["separation"])
    assert diagnostics["excluded_plays"] == {
        "nullified_or_unknown_penalty": 2, "no_pass_or_recorded_route": 2,
        "not_known_offense": 1, "missing_separation": 1,
    }


@pytest.mark.parametrize("filename,pattern", [("player_play.csv", "Player-play"), ("combine_tracking.csv", "Tracking frame")])
def test_raw_duplicate_keys_fail(study_root, filename, pattern):
    path = study_root / "raw/bdb2027" / filename
    lines = path.read_text().splitlines()
    path.write_text("\n".join([*lines, lines[1]]) + "\n")
    with pytest.raises(ValueError, match=pattern):
        build_cohort(study_root, read_plan())


def test_run_retains_evidence_and_invalidates_cache_after_data_change(study_root, tmp_path):
    output = tmp_path / "results"
    first = run_study(study_root, output)
    cached = run_study(study_root, output)
    assert not first["cache_hit"] and cached["cache_hit"]
    assert first["primary"] == cached["primary"]
    assert first["sensitivity"]["n"] == 0
    for name in ["cohort.csv", "plan.json", "manifest.json", "diagnostics.json", "report.md", "report.json"]:
        assert (output / first["run_id"] / name).is_file()
    path = study_root / "raw/bdb2027/combine_results.csv"
    path.write_text(path.read_text().replace("4.3,", "4.31,", 1))
    changed = run_study(study_root, output)
    assert changed["run_id"] != first["run_id"]
    assert not changed["cache_hit"]


def test_plan_change_creates_a_new_run(study_root, tmp_path):
    plan = read_plan()
    path = tmp_path / "plan.json"
    path.write_text(json.dumps(plan))
    first = run_study(study_root, tmp_path / "results", path)
    plan["minimum_plays"] = 50
    path.write_text(json.dumps(plan))
    second = run_study(study_root, tmp_path / "results", path)
    assert first["run_id"] != second["run_id"]
    assert second["primary"]["n"] == 0


@pytest.mark.parametrize("contents", ['{"partial":', "null", "{}"])
def test_invalid_cached_report_is_replaced(study_root, tmp_path, contents):
    output = tmp_path / "results"
    first = run_study(study_root, output)
    path = output / first["run_id"] / "report.json"
    path.write_text(contents)
    recovered = run_study(study_root, output)
    assert recovered["cache_hit"] is False
    assert recovered["primary"] == first["primary"]
    assert json.loads(path.read_text()) == recovered
    assert run_study(study_root, output)["cache_hit"] is True


@pytest.mark.parametrize("contents", [None, "{", "{}", '{"status":"confirmatory"}'])
def test_invalid_plan_returns_a_readable_api_error(study_root, tmp_path, monkeypatch, contents):
    import bdb2027.web.app as web_app

    path = tmp_path / "invalid-plan.json"
    if contents is not None:
        path.write_text(contents)
    monkeypatch.setattr(web_app, "read_plan", lambda: read_plan(path))
    client = TestClient(create_app(str(study_root)), raise_server_exceptions=False)
    response = client.get("/api/study/plan")
    assert response.status_code == 400
    assert "study plan" in response.json()["detail"]


def test_failed_report_publish_keeps_the_previous_file(tmp_path, monkeypatch):
    import bdb2027.study_runner as runner

    path = tmp_path / "report.json"
    path.write_text('{"previous": true}')
    def reject_publish(_source, _destination):
        assert json.loads(path.read_text()) == {"previous": True}
        raise OSError("The publication failed.")
    monkeypatch.setattr(Path, "replace", reject_publish)
    with pytest.raises(OSError, match="publication failed"):
        runner._write_json(path, {"new": True})
    assert json.loads(path.read_text()) == {"previous": True}
    assert list(tmp_path.iterdir()) == [path]


def test_stale_process_cannot_claim_new_source_fingerprints(study_root, tmp_path, monkeypatch):
    import bdb2027.study_runner as runner

    monkeypatch.setattr(runner, "LOADED_SOURCE_HASHES", {})
    with pytest.raises(ValueError, match="Restart"):
        runner.run_study(study_root, tmp_path / "results")


def test_bench_study_endpoint_uses_the_same_calculation(study_root, tmp_path, monkeypatch):
    import bdb2027.web.app as web_app

    monkeypatch.setattr(web_app, "run_study", lambda root: run_study(root, tmp_path / "api-results"))
    client = TestClient(create_app(str(study_root)))
    assert client.get("/api/study/plan").json()["status"] == "exploratory"
    response = client.post("/api/study/run")
    assert response.status_code == 200
    report = response.json()
    assert report["primary"]["n"] == 24
    assert report["primary"]["validation"]["extended_mae_yards"] == pytest.approx(0, abs=1e-10)


def test_bench_study_reports_missing_schema_as_a_contract_failure(bdb2027_data_root, tmp_path, monkeypatch):
    import bdb2027.web.app as web_app

    path = bdb2027_data_root / "raw/bdb2027/player_play.csv"
    with path.open() as stream:
        reader = csv.DictReader(stream)
        rows = list(reader)
        fields = [key for key in reader.fieldnames if key != "route_ran"]
    _write_csv(path, fields, [{key: row[key] for key in fields} for row in rows])
    monkeypatch.setattr(web_app, "run_study", lambda root: run_study(root, tmp_path / "api-results"))
    response = TestClient(create_app(str(bdb2027_data_root))).post("/api/study/run")
    assert response.status_code == 400
    assert "route_ran" in response.json()["detail"]
