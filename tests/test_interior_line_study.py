"""Check the fixed pressure experiment through its saved-report interface."""
import csv
import json

import pytest

from bdb2027.athleticism_fixture import write_interior_line_fixture
from bdb2027.interior_line_study import run_interior_line


@pytest.fixture
def root(tmp_path):
    write_interior_line_fixture(tmp_path)
    return tmp_path


def _edit(root, filename, transform):
    path = root / "raw/bdb2027" / f"{filename}.csv"
    with path.open() as stream:
        rows = list(csv.DictReader(stream))
    rows = transform(rows)
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def test_known_signal_and_evidence(root):
    report, folder = run_interior_line(root, root / "outputs")
    assert report["primary"]["decision"] == "exploratory_support"
    assert report["sensitivity"]["decision"] == "exploratory_support"
    assert report["primary"]["n"] == 72
    assert report["primary"]["plays"] == 72 * 240
    assert report["primary"]["extended_mae"] < 0.25
    assert report["primary"]["relative_improvement"] > 0.7
    assert json.loads((folder / "report.json").read_text()) == report
    assert "pressures per 100" in (folder / "report.md").read_text()
    assert len(report["manifest"]["input_sha256"]) == 4
    assert len({row["nfl_id"] for row in report["primary"]["predictions"]}) == 72


def test_missing_flags_and_wrong_assignments_do_not_become_clean_blocks(root):
    def change(rows):
        rows[0]["pressure_allowed"] = "NA"
        rows[1]["lined_up_position"] = "T"
        rows[2]["route_ran"] = "GO"
        rows[3]["pass_result"] = "R"
        rows[4]["play_nullified_by_penalty"] = "Y"
        rows[5]["team_abbr"] = "OTHER"
        rows[6]["lined_up_position"] = "NA"
        return rows
    _edit(root, "player_play", change)
    report, _ = run_interior_line(root, root / "outputs")
    row = report["primary"]["cohort"][0]
    assert row["plays"] == 233
    assert row["pressures"] == 1
    assert report["diagnostics"]["excluded_plays"]["missing_pressure_flag"] == 1


@pytest.mark.parametrize("table", ["players", "combine_results", "games", "player_play"])
def test_duplicate_source_keys_stop_execution(root, table):
    _edit(root, table, lambda rows: [*rows, rows[0]])
    with pytest.raises(ValueError):
        run_interior_line(root, root / "outputs")


def test_unknown_pressure_flag_stops_execution(root):
    def change(rows):
        rows[0]["pressure_allowed"] = "maybe"
        return rows
    _edit(root, "player_play", change)
    with pytest.raises(ValueError, match="Pressure flags"):
        run_interior_line(root, root / "outputs")


def test_test_class_outcomes_cannot_change_its_predictions(root):
    original, _ = run_interior_line(root, root / "outputs")
    def change(rows):
        for row in rows:
            if row["game_id"] == "fixture-2025":
                row["pressure_allowed"] = "FALSE" if row["pressure_allowed"] == "TRUE" else "TRUE"
        return rows
    _edit(root, "player_play", change)
    changed, _ = run_interior_line(root, root / "outputs")
    def predictions(report):
        return [(row["baseline"], row["extended"]) for row in report["primary"]["predictions"] if row["draft_year"] == 2025]
    assert predictions(original) == predictions(changed)


def test_opposite_direction_fails_even_when_error_improves(root):
    def change(rows):
        for row in rows:
            row["pressure_allowed"] = "FALSE" if row["pressure_allowed"] == "TRUE" else "TRUE"
        return rows
    _edit(root, "player_play", change)
    report, _ = run_interior_line(root, root / "outputs")
    assert report["primary"]["relative_improvement"] > 0.7
    assert report["primary"]["partial"]["r"] < 0
    assert report["primary"]["decision"] == "insufficient_evidence"


def test_small_primary_and_missing_sensitivity_remain_visible(root):
    _edit(root, "player_play", lambda rows: [row for row in rows if int(row["play_id"]) < 150 and int(row["nfl_id"]) % 100 < 8])
    report, _ = run_interior_line(root, root / "outputs")
    assert report["primary"]["n"] == 24
    assert report["primary"]["available"] is False
    assert report["sensitivity"]["n"] == 0
    assert report["sensitivity"]["available"] is False


def test_missing_measurements_exclude_players_without_zero_imputation(root):
    def change(rows):
        rows[0]["short_shuttle"] = "NA"
        return rows
    _edit(root, "combine_results", change)
    report, _ = run_interior_line(root, root / "outputs")
    assert report["primary"]["n"] == 71
    assert report["diagnostics"]["excluded_players"]["missing_short_shuttle"] == 1


def test_a_later_season_does_not_change_rookie_counts(root):
    def change(rows):
        other = {**rows[0], "game_id": "fixture-2024"}
        return [*rows, other]
    _edit(root, "player_play", change)
    report, _ = run_interior_line(root, root / "outputs")
    assert report["primary"]["plays"] == 72 * 240
    assert report["diagnostics"]["excluded_plays"]["outside_rookie_regular_season"] == 1


@pytest.mark.parametrize("field,value", [("game_id", "unknown-game"), ("play_id", "")])
def test_unresolved_game_or_play_identity_stops_execution(root, field, value):
    def change(rows):
        rows[0][field] = value
        return rows
    _edit(root, "player_play", change)
    with pytest.raises(ValueError):
        run_interior_line(root, root / "outputs")
