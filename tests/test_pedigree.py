"""Preserve missing, ambiguous, and conflicting recruiting records."""
import csv
import json

import pytest

from bdb2027.pedigree import audit_pedigree

pa = pytest.importorskip("pyarrow")
pq = pytest.importorskip("pyarrow.parquet")


def test_candidate_matches_are_not_approved_features(tmp_path):
    raw = tmp_path / "raw/bdb2027"
    raw.mkdir(parents=True)
    players = [
        ["1", "Example One", "2023", "College A", "Conference A"],
        ["2", "Example Two", "2023", "College B", "Conference B"],
        ["3", "No Match", "2023", "College C", "Conference C"],
    ]
    with (raw / "players.csv").open("w") as stream:
        writer = csv.writer(stream)
        writer.writerow(["nfl_id", "display_name", "draft_year", "college_name", "college_conference"])
        writer.writerows(players)
    sources = tmp_path / "sources"
    sources.mkdir()
    rows = [
        {"season": 2018, "recruit_id": "a", "player_name": "Alias One", "stars": 3, "grade": 85.0, "position": "WR", "team": "X"},
        {"season": 2018, "recruit_id": "b", "player_name": "Example Two", "stars": None, "grade": None, "position": "G", "team": "Y"},
        {"season": 2018, "recruit_id": "c", "player_name": "Example Two", "stars": 4, "grade": 92.0, "position": "G", "team": "Z"},
    ]
    pq.write_table(pa.Table.from_pylist(rows), sources / "cfb_recruits_2018.parquet")
    pilot = tmp_path / "pilot.json"
    pilot.write_text(json.dumps({"profiles": [
        {"name": "Example One", "draft_year": 2023, "aliases": ["Alias One"], "recruit_id": "a",
         "recruit_class": 2018, "stars": 2, "rating": 0.78},
    ]}))
    report = audit_pedigree(tmp_path, sources, pilot)
    assert report["summary"]["single_candidate"] == 1
    assert report["summary"]["multiple_candidates"] == 1
    assert report["summary"]["unmatched"] == 1
    assert report["summary"]["profiles_with_source_conflicts"] == 1
    assert "pilot_star_conflict_or_missing" in report["records"][0]["issues"]
    assert report["records"][1]["candidates"][0]["stars"] is None
    assert not any(row["ready_for_model"] for row in report["records"])
    assert len(report["source_sha256"]) == 1

    rows[0]["season"] = 2020
    pq.write_table(pa.Table.from_pylist(rows), sources / "cfb_recruits_2018.parquet")
    with pytest.raises(ValueError, match="season"):
        audit_pedigree(tmp_path, sources, pilot)
