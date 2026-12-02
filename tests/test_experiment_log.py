"""Tests for experiment JSONL logging and CSV export."""
import csv
import io
import json

from fastapi.testclient import TestClient

from bdb2027.web.app import create_app
from bdb2027.web.service import ExperimentService


def test_service_logs_experiments_and_exports_csv(bdb2027_data_root, tmp_path):
    log_path = tmp_path / "outputs" / "experiments.jsonl"
    service = ExperimentService(bdb2027_data_root, log_path=log_path)

    service.run(drill_name="PASS_RUSH_DRILL", feature_name="mean_speed_gain_after_turn", outcome_name="mean_player_get_off")
    service.run(drill_name="PASS_RUSH_DRILL", feature_name="mean_top_speed", outcome_name="mean_player_get_off")

    assert log_path.is_file()
    lines = [json.loads(line) for line in log_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    assert len(lines) == 2
    latest = lines[-1]
    assert latest["parameters"]["feature"] == "mean_top_speed"
    assert latest["data_mode"] in {"fixture", "data"}
    assert "n" in latest and "r" in latest and "interval_95" in latest
    assert "forty_baseline" in latest and "timestamp" in latest and "git_sha" in latest

    recent = service.recent_experiments(limit=10)
    assert len(recent) == 2
    assert recent[0]["parameters"]["feature"] == "mean_top_speed"

    csv_text = service.export_csv(drill_name="PASS_RUSH_DRILL", feature_name="mean_top_speed", outcome_name="mean_player_get_off")
    parsed = list(csv.DictReader(io.StringIO(csv_text)))
    assert len(parsed) == 18
    assert "mean_top_speed" in parsed[0]
    assert "mean_player_get_off" in parsed[0]
    # Exporting does not add an extra log entry.
    assert len(service.recent_experiments(limit=10)) == 2


def test_api_serves_experiment_log_and_csv_export(bdb2027_data_root, tmp_path):
    log_path = tmp_path / "experiments.jsonl"
    client = TestClient(create_app(str(bdb2027_data_root), log_path=str(log_path)))

    run_resp = client.get("/api/experiment", params={"drill": "PASS_RUSH_DRILL"})
    assert run_resp.status_code == 200

    log_resp = client.get("/api/experiments")
    assert log_resp.status_code == 200
    assert len(log_resp.json()["experiments"]) == 1

    csv_resp = client.get("/api/experiment.csv", params={"drill": "PASS_RUSH_DRILL"})
    assert csv_resp.status_code == 200
    assert "text/csv" in csv_resp.headers["content-type"]
    rows = list(csv.DictReader(io.StringIO(csv_resp.text)))
    assert len(rows) == 18


def test_service_degrades_gracefully_without_git_executable(bdb2027_data_root, tmp_path, monkeypatch):
    import bdb2027.web.service as service_module

    def missing_git(*_args, **_kwargs):
        raise FileNotFoundError("git not found")

    monkeypatch.setattr(service_module.subprocess, "run", missing_git)
    log_path = tmp_path / "experiments.jsonl"
    service = ExperimentService(bdb2027_data_root, log_path=log_path)
    result = service.run(drill_name="PASS_RUSH_DRILL")
    assert result["row_count"] == 18
    recent = service.recent_experiments(limit=5)
    assert len(recent) == 1
    assert recent[0]["git_sha"] == "unknown"


def test_export_csv_includes_all_rows_beyond_max_table_rows(bdb2027_data_root, tmp_path, monkeypatch):
    import bdb2027.web.service as service_module

    monkeypatch.setattr(service_module, "MAX_TABLE_ROWS", 2)
    service = ExperimentService(bdb2027_data_root, log_path=tmp_path / "experiments.jsonl")
    result = service.run(drill_name="PASS_RUSH_DRILL")
    assert result["table_truncated"] is True
    assert len(result["rows"]) == 2
    assert result["row_count"] == 18

    csv_text = service.export_csv(drill_name="PASS_RUSH_DRILL")
    parsed = list(csv.DictReader(io.StringIO(csv_text)))
    assert len(parsed) == 18
