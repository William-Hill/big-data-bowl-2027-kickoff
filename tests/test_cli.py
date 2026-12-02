"""Tests for the `bdb2027` CLI entry point."""
import json

from bdb2027.cli import main


def test_cli_options_lists_drills_features_and_outcomes(bdb2027_data_root, capsys):
    exit_code = main(["options", "--data-root", str(bdb2027_data_root)])
    assert exit_code == 0
    out = capsys.readouterr().out
    assert "PASS_RUSH_DRILL" in out
    assert "mean_speed_gain_after_turn" in out
    assert "mean_player_get_off" in out

    exit_code = main(["options", "--data-root", str(bdb2027_data_root), "--position-group", "DL", "--json"])
    assert exit_code == 0
    payload = json.loads(capsys.readouterr().out)
    assert [item["id"] for item in payload["outcomes"]] == ["mean_player_get_off"]


def test_cli_experiment_plain_and_json_output(bdb2027_data_root, capsys):
    exit_code = main([
        "experiment",
        "--data-root", str(bdb2027_data_root),
        "--drill", "PASS_RUSH_DRILL",
        "--feature", "mean_speed_gain_after_turn",
        "--outcome", "mean_player_get_off",
        "--position-group", "DL",
    ])
    assert exit_code == 0
    out = capsys.readouterr().out
    assert "Sample size: n=" in out
    assert "Feature r:" in out
    assert "Forty baseline r:" in out
    assert "Exploratory" in out

    exit_code = main([
        "experiment",
        "--data-root", str(bdb2027_data_root),
        "--drill", "PASS_RUSH_DRILL",
        "--feature", "mean_top_speed",
        "--outcome", "mean_player_get_off",
        "--json",
    ])
    assert exit_code == 0
    report = json.loads(capsys.readouterr().out)
    assert report["feature_name"] == "mean_top_speed"
    assert report["outcome_name"] == "mean_player_get_off"
    assert "forty_baseline" in report


def test_cli_returns_nonzero_on_invalid_feature(bdb2027_data_root, capsys):
    exit_code = main(["experiment", "--data-root", str(bdb2027_data_root), "--feature", "nonexistent"])
    assert exit_code == 1
    assert "Unknown feature" in capsys.readouterr().err
