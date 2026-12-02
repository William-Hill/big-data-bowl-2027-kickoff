"""Tests for the doctor preflight checks."""
import importlib.util
from pathlib import Path

from bdb2027.doctor import format_doctor_report, run_doctor
from bdb2027.fixtures import write_fixture_root

DOCTOR_SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "doctor.py"


def _load_doctor_script():
    spec = importlib.util.spec_from_file_location("doctor_script", DOCTOR_SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_doctor_passes_on_complete_real_root_with_credentials(tmp_path):
    root = tmp_path / "real_data"
    write_fixture_root(root)
    secret_token = "super-secret-token-value-12345"
    report = run_doctor(
        root,
        environ={"KAGGLE_API_TOKEN": secret_token},
        python_version=(3, 12, 5),
        free_bytes=10 * 1024 ** 3,
        has_module=lambda _name: True,
    )
    assert report["mode"] == "real"
    assert report["ok"] is True
    assert all(check["ok"] for check in report["checks"])
    rendered = format_doctor_report(report)
    assert secret_token not in rendered
    assert "mode: real" in rendered


def test_doctor_fails_on_missing_file_with_fix_command(tmp_path):
    root = tmp_path / "real data"
    write_fixture_root(root)
    (root / "raw" / "bdb2027" / "players.csv").unlink()
    report = run_doctor(
        root,
        environ={"KAGGLE_USERNAME": "attendee", "KAGGLE_KEY": "secret-key-999"},
        python_version=(3, 12, 5),
        free_bytes=10 * 1024 ** 3,
        has_module=lambda _name: True,
    )
    assert report["ok"] is False
    checks = {check["name"]: check for check in report["checks"]}
    assert checks["competition_files"]["ok"] is False
    assert f"download_data.py --data-root '{root}'" in checks["competition_files"]["fix"]
    assert f"download_data.py --data-root '{root}'" in checks["required_columns"]["fix"]
    rendered = format_doctor_report(report)
    assert "secret-key-999" not in rendered


def test_doctor_fails_on_missing_credentials_in_real_mode(tmp_path):
    root = tmp_path / "real_data"
    write_fixture_root(root)
    report = run_doctor(
        root,
        environ={},
        python_version=(3, 12, 5),
        free_bytes=10 * 1024 ** 3,
        has_module=lambda _name: True,
    )
    assert report["mode"] == "real"
    assert report["ok"] is False
    checks = {check["name"]: check for check in report["checks"]}
    assert checks["kaggle_credentials"]["ok"] is False
    assert checks["kaggle_credentials"]["required"] is True
    assert ".env" in checks["kaggle_credentials"]["fix"]


def test_doctor_passes_in_fixture_mode_without_credentials(tmp_path):
    root = tmp_path / "fixture"
    write_fixture_root(root)
    report = run_doctor(
        root,
        environ={},
        python_version=(3, 12, 5),
        free_bytes=10 * 1024 ** 3,
        has_module=lambda _name: True,
    )
    assert report["mode"] == "fixture"
    assert report["ok"] is True
    checks = {check["name"]: check for check in report["checks"]}
    assert checks["kaggle_credentials"]["ok"] is False
    assert checks["kaggle_credentials"]["required"] is False
    rendered = format_doctor_report(report)
    assert "[WARN] kaggle_credentials" in rendered


def test_doctor_fails_on_missing_required_column(tmp_path):
    root = tmp_path / "fixture"
    write_fixture_root(root)
    players_path = root / "raw" / "bdb2027" / "players.csv"
    players_path.write_text("nfl_id,draft_year\n1,2023\n", encoding="utf-8")
    report = run_doctor(
        root,
        environ={},
        python_version=(3, 12, 5),
        free_bytes=10 * 1024 ** 3,
        has_module=lambda _name: True,
    )
    assert report["ok"] is False
    checks = {check["name"]: check for check in report["checks"]}
    assert checks["required_columns"]["ok"] is False
    assert "nfl_position" in checks["required_columns"]["detail"]


def test_doctor_reports_empty_csv_as_failed_check(tmp_path):
    root = tmp_path / "fixture"
    write_fixture_root(root)
    (root / "raw" / "bdb2027" / "players.csv").write_text("", encoding="utf-8")
    report = run_doctor(
        root,
        environ={},
        python_version=(3, 12, 5),
        free_bytes=10 * 1024 ** 3,
        has_module=lambda _name: True,
    )
    assert report["ok"] is False
    checks = {check["name"]: check for check in report["checks"]}
    assert checks["required_columns"]["ok"] is False
    assert "players.csv" in checks["required_columns"]["detail"]


def test_doctor_script_exit_codes(tmp_path, capsys, monkeypatch):
    from collections import namedtuple

    import bdb2027.doctor as doctor_module

    usage = namedtuple("usage", ["total", "used", "free"])
    monkeypatch.setattr(doctor_module, "find_spec", lambda _name: object())
    monkeypatch.setattr(doctor_module.shutil, "disk_usage", lambda _path: usage(100, 0, 10 * 1024 ** 3))

    script = _load_doctor_script()
    fixture_root = tmp_path / "fixture"
    write_fixture_root(fixture_root)
    assert script.main(["--data-root", str(fixture_root)]) == 0
    captured = capsys.readouterr()
    assert "mode: fixture" in captured.out

    empty_root = tmp_path / "empty"
    assert script.main(["--data-root", str(empty_root)]) == 1


def test_detect_mode_resolves_relative_fixture_path(tmp_path, monkeypatch):
    from bdb2027.doctor import detect_mode

    fixture_dir = tmp_path / "fixture"
    fixture_dir.mkdir()
    monkeypatch.chdir(fixture_dir)
    assert detect_mode(".") == "fixture"
