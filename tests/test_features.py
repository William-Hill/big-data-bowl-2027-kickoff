"""Tests for the drill feature registry and its integration with ExperimentService."""
from fastapi.testclient import TestClient

from bdb2027.features import feature_options, get_feature, register_feature, unregister_feature
from bdb2027.web.app import create_app
from bdb2027.web.service import ExperimentService


def test_builtin_features_are_registered():
    ids = [option["id"] for option in feature_options()]
    assert "mean_speed_gain_after_turn" in ids
    assert "mean_speed_at_turn" in ids
    assert "mean_top_speed" in ids
    spec = get_feature("mean_top_speed")
    assert spec is not None
    assert callable(spec["compute"])


def test_registering_toy_feature_works_through_service_and_api(bdb2027_data_root):
    feature_id = "mean_toy_double_top_speed"
    register_feature(
        feature_id,
        label="Toy double top speed",
        unit="yards per second",
        description="Double the attempt top speed for registry testing.",
        compute=lambda frames, summary: None if summary.get("top_speed") is None else summary["top_speed"] * 2.0,
    )
    try:
        service = ExperimentService(bdb2027_data_root)
        options = service.options()
        option_ids = [item["id"] for item in options["features"]]
        assert feature_id in option_ids

        result = service.run(
            drill_name="PASS_RUSH_DRILL",
            feature_name=feature_id,
            outcome_name="mean_player_get_off",
        )
        assert result["feature"]["id"] == feature_id
        assert result["feature"]["label"] == "Toy double top speed"
        assert result["report"]["feature_name"] == feature_id
        assert result["rows"]
        for row in result["rows"]:
            if row["mean_top_speed"] is not None:
                assert row[feature_id] == row["mean_top_speed"] * 2.0

        client = TestClient(create_app(bdb2027_data_root))
        api_options = client.get("/api/options")
        assert api_options.status_code == 200
        assert any(item["id"] == feature_id for item in api_options.json()["features"])

        api_experiment = client.get(
            "/api/experiment",
            params={"drill": "PASS_RUSH_DRILL", "feature": feature_id, "outcome": "mean_player_get_off"},
        )
        assert api_experiment.status_code == 200
        assert api_experiment.json()["feature"]["id"] == feature_id
    finally:
        unregister_feature(feature_id)


def test_registered_feature_receives_frame_coordinates(bdb2027_data_root):
    feature_id = "mean_x_span"
    register_feature(
        feature_id,
        label="X-axis span",
        unit="yards",
        description="Horizontal displacement across an attempt.",
        compute=lambda frames, _summary: max(f["x"] for f in frames) - min(f["x"] for f in frames),
    )
    try:
        service = ExperimentService(bdb2027_data_root)
        result = service.run(
            drill_name="PASS_RUSH_DRILL",
            feature_name=feature_id,
            outcome_name="mean_player_get_off",
        )
        assert result["rows"]
        assert all(row[feature_id] is not None and row[feature_id] >= 0.0 for row in result["rows"])
    finally:
        unregister_feature(feature_id)
