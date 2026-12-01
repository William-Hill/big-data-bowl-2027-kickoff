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
    assert by_name["PASS_RUSH_DRILL"]["players"] == 4
    assert by_name["PASS_RUSH_DRILL"]["attempts"] == 4
    assert by_name["PASS_RUSH_DRILL"]["position_groups"] == ["DL"]


def test_data_map_markdown_reports_missing_columns():
    text = data_map_markdown([{"relative_path": "x.csv", "exists": False, "size_bytes": None, "missing_columns": ["nfl_id"]}])
    assert "nfl_id" in text
