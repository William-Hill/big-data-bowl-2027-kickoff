"""Tests for file inspection and the data map."""
from bdb2027.data_map import (
    data_map_markdown,
    drill_catalog,
    inspect_competition_files,
    small_table_join_report,
    write_data_map,
)


def test_inspect_competition_files_finds_nine_fixture_files(bdb2027_data_root):
    rows = inspect_competition_files(bdb2027_data_root)
    assert len(rows) == 9
    assert all(row["exists"] for row in rows)
    assert all(not row["missing_columns"] for row in rows)


def test_small_table_join_report_counts_fixture_keys(bdb2027_data_root):
    report = small_table_join_report(bdb2027_data_root)
    assert report["players_rows"] == 60
    assert report["combine_results_rows"] == 60
    assert report["players_in_combine_results"] == 60
    assert report["seasons"] == ["2023", "2024", "2025"]


def test_write_data_map_writes_markdown(bdb2027_data_root, tmp_path):
    output = write_data_map(tmp_path / "docs" / "data-map.md", bdb2027_data_root, check_joins=True)
    text = output.read_text(encoding="utf-8")
    assert "players.csv" in text
    assert "Small-table key checks" in text
    assert "## Drill catalog" in text
    assert "PASS_RUSH_DRILL" in text
    # Aggregate counts only: no player names in the generated data map.
    assert "Rookie A" not in text


def test_drill_catalog_reports_counts_and_position_groups(bdb2027_data_root):
    catalog = drill_catalog(bdb2027_data_root)
    by_name = {entry["drill_name"]: entry for entry in catalog}
    assert "PASS_RUSH_DRILL" in by_name
    assert by_name["PASS_RUSH_DRILL"]["players"] == 18
    assert by_name["PASS_RUSH_DRILL"]["attempts"] == 18
    assert by_name["PASS_RUSH_DRILL"]["position_groups"] == ["DL", "OL"]


def test_drill_catalog_distinguishes_events_with_same_attempt_number(bdb2027_data_root):
    tracking_csv = bdb2027_data_root / "raw" / "bdb2027" / "combine_tracking.csv"
    with tracking_csv.open("a", encoding="utf-8") as handle:
        handle.write(
            "2023,E999,50001,PLAYER,2023-03-01T12:00:00.000,SKILL_DRILLS_DL,PASS_RUSH_DRILL,1,10.0,20.0,3.0,0.5,0.3,90.0\n"
        )
    by_name = {entry["drill_name"]: entry for entry in drill_catalog(bdb2027_data_root)}
    assert by_name["PASS_RUSH_DRILL"]["players"] == 18
    assert by_name["PASS_RUSH_DRILL"]["attempts"] == 19


def test_write_data_map_skips_catalog_when_required_columns_missing(bdb2027_data_root, tmp_path):
    tracking_csv = bdb2027_data_root / "raw" / "bdb2027" / "combine_tracking.csv"
    tracking_csv.write_text("draft_year,event_id,nfl_id,drill_name\n2023,E1,50001,PASS_RUSH_DRILL\n", encoding="utf-8")
    output = write_data_map(tmp_path / "docs" / "data-map.md", bdb2027_data_root, check_joins=False)
    text = output.read_text(encoding="utf-8")
    assert "## Drill catalog" not in text
    assert "attempt" in text


def test_data_map_markdown_reports_missing_columns():
    text = data_map_markdown([{"relative_path": "x.csv", "exists": False, "size_bytes": None, "missing_columns": ["nfl_id"]}])
    assert "nfl_id" in text
