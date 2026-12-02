"""Tests for the outcome registry, position-group filtering, and opportunity counts."""
import pytest
from fastapi.testclient import TestClient

from bdb2027.first_link import summarize_player_play
from bdb2027.fixtures import ROOKIE_A
from bdb2027.outcomes import (
    POSITION_GROUPS,
    outcome_options,
    position_group_for,
    register_outcome,
    unregister_outcome,
)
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


def test_shared_count_column_does_not_double_count_and_required_columns_load(bdb2027_data_root):
    baseline = summarize_player_play(bdb2027_data_root)[ROOKIE_A]
    shared_id = "mean_double_get_off_test"
    extra_col_id = "mean_has_coverage_assignment_test"
    register_outcome(
        shared_id,
        label="Double get-off test",
        unit="seconds",
        description="Test outcome sharing pass_rush_rows.",
        position_groups=("DL",),
        count_column="pass_rush_rows",
        extract=lambda row: None if row.get("player_get_off") is None else float(row["player_get_off"]) * 2.0,
    )
    register_outcome(
        extra_col_id,
        label="Coverage assignment presence test",
        unit="indicator",
        description="Test outcome declaring a custom required column.",
        position_groups=("DB", "DL"),
        count_column="custom_cov_rows",
        required_columns=("coverage_assignment",),
        extract=lambda row: 1.0 if "coverage_assignment" in row else None,
    )
    try:
        updated = summarize_player_play(bdb2027_data_root)[ROOKIE_A]
        assert updated["pass_rush_rows"] == baseline["pass_rush_rows"]
        assert updated["mean_player_get_off"] == baseline["mean_player_get_off"]
        assert updated[shared_id] == baseline["mean_player_get_off"] * 2.0
        assert updated[extra_col_id] == 1.0
    finally:
        unregister_outcome(shared_id)
        unregister_outcome(extra_col_id)
