"""Tests for the outcome registry, position-group filtering, and opportunity counts."""
import pytest
from fastapi.testclient import TestClient

from bdb2027.outcomes import POSITION_GROUPS, outcome_options, position_group_for
from bdb2027.web.app import create_app
from bdb2027.web.service import ExperimentError, ExperimentService


def test_every_position_group_has_at_least_one_registered_outcome():
    for group in POSITION_GROUPS:
        compatible = outcome_options(position_group=group)
        assert compatible, f"Expected at least one outcome for {group}"
        assert all(group in item["position_groups"] for item in compatible)
        assert all(item["count_column"] for item in compatible)


def test_position_group_mapping_covers_nfl_abbreviations():
    assert position_group_for("EDGE") == "DL"
    assert position_group_for("DT") == "DL"
    assert position_group_for("WR") == "WR"
    assert position_group_for("TE") == "TE"
    assert position_group_for("CB") == "DB"
    assert position_group_for("OT") == "OL"


def test_service_and_api_filter_by_position_group_and_report_opportunity_counts(bdb2027_data_root):
    service = ExperimentService(bdb2027_data_root)
    dl_options = service.options(position_group="DL")
    assert dl_options["position_groups"] == list(POSITION_GROUPS)
    assert [item["id"] for item in dl_options["outcomes"]] == ["mean_player_get_off"]

    dl_run = service.run(drill_name="PASS_RUSH_DRILL", outcome_name="mean_player_get_off", position_group="DL")
    assert dl_run["filters"]["position_group"] == "DL"
    assert dl_run["rows"]
    assert all(row["position_group"] == "DL" for row in dl_run["rows"])
    assert all("opportunity_count" in row and row["opportunity_count"] == row["pass_rush_rows"] for row in dl_run["rows"])

    with pytest.raises(ExperimentError, match="does not apply to position group"):
        service.run(drill_name="PASS_RUSH_DRILL", outcome_name="mean_player_get_off", position_group="WR")

    client = TestClient(create_app(str(bdb2027_data_root)))
    api_options = client.get("/api/options", params={"position_group": "WR"})
    assert api_options.status_code == 200
    assert [item["id"] for item in api_options.json()["outcomes"]] == ["mean_separation_at_pass_forward"]

    api_run = client.get(
        "/api/experiment",
        params={"drill": "PASS_RUSH_DRILL", "outcome": "mean_player_get_off", "position_group": "DL"},
    )
    assert api_run.status_code == 200
    assert api_run.json()["filters"]["position_group"] == "DL"

    bad_combo = client.get(
        "/api/experiment",
        params={"drill": "PASS_RUSH_DRILL", "outcome": "mean_player_get_off", "position_group": "WR"},
    )
    assert bad_combo.status_code == 400
