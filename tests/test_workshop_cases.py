"""Exercise the local workshop sequence and its aggregate evidence."""
import csv
import hashlib
import json
from functools import partial

import pytest
from fastapi.testclient import TestClient

from bdb2027 import case_workflow
from bdb2027.athleticism_fixture import _write, write_interior_line_fixture
from bdb2027.case_fixtures import _check_pedigree
from bdb2027.study_runner import _json_digest
from bdb2027.web.app import create_app


@pytest.mark.parametrize("kind", ["opportunity", "interior", "pedigree", "pose"])
def test_real_workflow_calls_and_private_evidence(tmp_path, monkeypatch, kind):
    if kind == "pedigree":
        pytest.importorskip("pyarrow")
        _check_pedigree(tmp_path)
    elif kind != "pose":
        raw = write_interior_line_fixture(tmp_path)
        with (raw / "combine_results.csv").open() as stream:
            rows = list(csv.DictReader(stream))
        _write(raw / "combine_results.csv", [{**row, "forty": 5.1, "ngs_college_production_score": 60} for row in rows])
    output = tmp_path / "executions"
    original = case_workflow.execute_case
    monkeypatch.setattr(case_workflow, "execute_case", partial(original, output=output, recruiting_sources=tmp_path / "sources"))
    client = TestClient(create_app(tmp_path))
    assert client.post(f"/api/cases/{kind}/run/unknown").status_code == 404
    checked = client.post(f"/api/cases/{kind}/check")
    assert checked.status_code == 200, checked.text
    fixture = checked.json()
    assert fixture["passed"] is True
    token = fixture["execution_id"]
    assert client.get(f"/api/cases/evidence/{token}").status_code == 404
    response = client.post(f"/api/cases/{kind}/run/{token}")
    assert response.status_code == 200, response.text
    report = response.json()
    assert report["cached_result"] is False
    assert report["human_review"] == "pending"
    if kind == "interior":
        assert report["summary"]["decision"] == "Exploratory support"
    elif kind == "pedigree":
        assert report["summary"]["metrics"][-1][1] == "None checked"
    elif kind == "pose":
        assert report["summary"]["decision"] == "Synthetic counterexample passes"
        assert report["summary"]["metrics"][0][1] == 24
        assert report["manifest"]["data_origin"].startswith("Generated fictional")
    assert client.post(f"/api/cases/{kind}/run/{token}").status_code == 409
    download = client.get(f"/api/cases/evidence/{token}")
    assert download.json() == report
    assert "attachment" in download.headers["content-disposition"]
    def inspect(value):
        if isinstance(value, dict):
            assert not ({"nfl_id", "cohort", "predictions", "records"} & value.keys())
            for child in value.values():
                inspect(child)
        if isinstance(value, list):
            for child in value:
                inspect(child)
    inspect(report)
    saved = json.loads((output / token / "evidence.json").read_text())
    assert saved == report
    digest = report.pop("evidence_sha256")
    assert _json_digest(report) == digest
    assert hashlib.sha256((output / token / "private-report.json").read_bytes()).hexdigest() == report["private_report_sha256"]


def test_cross_origin_mutations_and_unknown_cases_are_rejected(tmp_path):
    client = TestClient(create_app(tmp_path))
    assert client.post("/api/cases/interior/check", headers={"Origin": "https://other.example"}).status_code == 403
    assert client.post("/api/cases/unknown/check").status_code == 422
    assert client.get("/api/cases/video/unknown").status_code == 422
    catalog = client.get("/api/cases/catalog").json()
    assert len(catalog["history"]) == 8
    assert catalog["cases"]["pedigree"]["kind"] == "Source audit; no performance test"
    assert client.get("/case-lab.html").status_code == 200
    assert client.get("/experiment-library.html").status_code == 200


def test_input_failure_does_not_export_evidence(tmp_path):
    client = TestClient(create_app(tmp_path / "missing"))
    checked = client.post("/api/cases/interior/check")
    assert checked.status_code == 200
    token = checked.json()["execution_id"]
    assert client.post(f"/api/cases/interior/run/{token}").status_code == 400
    assert client.get(f"/api/cases/evidence/{token}").status_code == 404
    assert client.post(f"/api/cases/interior/run/{token}").status_code == 409
