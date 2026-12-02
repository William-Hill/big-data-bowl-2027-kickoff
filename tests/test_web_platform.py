"""Tests for the web experiment service and FastAPI adapter."""
import pytest
from fastapi.testclient import TestClient

from bdb2027.web.app import create_app, static_directory
from bdb2027.web.service import ExperimentError, ExperimentService


def test_service_options_use_fixture_data(bdb2027_data_root):
    service = ExperimentService(bdb2027_data_root)

    options = service.options()

    assert "PASS_RUSH_DRILL" in options["drills"]
    assert {feature["id"] for feature in options["features"]} == {
        "mean_speed_gain_after_turn",
        "mean_speed_at_turn",
        "mean_top_speed",
    }
    assert options["draft_years"] == [2023, 2024, 2025]


def test_service_run_returns_report_and_joined_rows(bdb2027_data_root):
    service = ExperimentService(bdb2027_data_root)

    result = service.run()

    assert result["report"]["feature"]["rows"] == 12
    assert result["report"]["feature"]["interval_95"] is not None
    assert result["report"]["players"] == 18
    assert result["row_count"] == 18
    first = result["rows"][0]
    assert first["display_name"]
    assert first["position"]
    assert "mean_speed_gain_after_turn" in first
    assert "mean_player_get_off" in first


def test_service_rejects_an_unknown_feature(bdb2027_data_root):
    service = ExperimentService(bdb2027_data_root)

    with pytest.raises(ExperimentError, match="Unknown feature"):
        service.run(feature_name="not_a_feature")


def test_api_serves_status_options_and_experiment(bdb2027_data_root):
    client = TestClient(create_app(str(bdb2027_data_root)))

    status = client.get("/api/status")
    options = client.get("/api/options")
    result = client.get("/api/experiment", params={"drill": "PASS_RUSH_DRILL"})

    assert status.status_code == 200
    assert status.json()["ready"] is True
    assert options.status_code == 200
    assert result.status_code == 200
    assert result.json()["report"]["feature"]["rows"] == 12


def test_api_returns_400_for_an_unknown_feature(bdb2027_data_root):
    client = TestClient(create_app(str(bdb2027_data_root)))

    response = client.get("/api/experiment", params={"feature": "not_a_feature"})

    assert response.status_code == 400
    assert "Unknown feature" in response.json()["detail"]


def test_api_rejects_a_draft_year_outside_the_data(bdb2027_data_root):
    client = TestClient(create_app(str(bdb2027_data_root)))

    response = client.get("/api/experiment", params={"draft_year": 1999})

    assert response.status_code == 400
    assert "Draft year 1999" in response.json()["detail"]


def test_api_serves_the_static_shell(bdb2027_data_root):
    client = TestClient(create_app(str(bdb2027_data_root)))

    response = client.get("/")

    assert response.status_code == 200
    assert "Big Data Bowl" in response.text
    assert 'id="position-group"' in response.text
    assert 'id="copy-link"' in response.text
    assert (static_directory() / "app.js").is_file()
    assert (static_directory() / "styles.css").is_file()


def test_linked_selection_uses_api_nfl_id_and_position_group_url_sync(bdb2027_data_root):
    client = TestClient(create_app(str(bdb2027_data_root)))
    result = client.get(
        "/api/experiment",
        params={"drill": "PASS_RUSH_DRILL", "outcome": "mean_player_get_off", "position_group": "DL"},
    )
    assert result.status_code == 200
    rows = result.json()["rows"]
    assert len(rows) == 12
    nfl_ids = [row["nfl_id"] for row in rows]
    assert all(nfl_id is not None for nfl_id in nfl_ids)
    assert len(set(nfl_ids)) == len(nfl_ids)

    app_js = (static_directory() / "app.js").read_text(encoding="utf-8")
    assert "row.gsis_id" not in app_js
    assert app_js.count('data-player-id="${escapeHtml(row.nfl_id)}"') == 2
    assert 'params.get("position_group")' in app_js
    assert 'params.set("position_group"' in app_js
