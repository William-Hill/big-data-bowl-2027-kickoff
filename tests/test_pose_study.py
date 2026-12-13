"""Check geometry, missing observations, and paired synthetic evidence."""
import json
from copy import deepcopy
from pathlib import Path

import pytest

from bdb2027.pose_measurement import lateral_offset, measure_window
from bdb2027.pose_study import run_pose_study
from bdb2027.study_runner import _digest


@pytest.fixture
def frames():
    return [
        {"frame": index, "time": index / 60, "pelvis": [0.5 if index == 30 else 0.1, 0, 1],
         "left_foot": [-0.5, 0, 0], "right_foot": [0.5, 0, 0]}
        for index in range(61)
    ]


def test_known_geometry_and_coordinate_translation(frames):
    assert measure_window(frames)["accepted_peak"] == 0.5
    moved = deepcopy(frames)
    for frame in moved:
        for joint in ("pelvis", "left_foot", "right_foot"):
            frame[joint][0] += 15
    assert measure_window(moved)["accepted_peak"] == pytest.approx(0.5)
    moved[30]["left_foot"], moved[30]["right_foot"] = moved[30]["right_foot"], moved[30]["left_foot"]
    assert lateral_offset(moved[30]) == pytest.approx(0.5)


@pytest.mark.parametrize("condition", ["peak", "early", "joint", "start", "end"])
def test_incomplete_windows_abstain_even_when_naive_peak_is_correct(frames, condition):
    if condition in {"peak", "early"}:
        removed = 30 if condition == "peak" else 3
        frames = [frame for frame in frames if frame["frame"] != removed]
    elif condition == "joint":
        frames[30]["pelvis"] = None
    elif condition == "start":
        frames = frames[1:]
    else:
        frames = frames[:-1]
    result = measure_window(frames)
    assert result["accepted_peak"] is None and not result["available"]
    assert result["naive_peak"] == (0.1 if condition in {"peak", "joint"} else 0.5)


@pytest.mark.parametrize("corruption", ["duplicate", "order", "nan", "shape", "spacing", "time"])
def test_invalid_inputs_stop_before_a_result(frames, corruption):
    if corruption == "duplicate":
        frames.insert(0, frames[0])
    elif corruption == "order":
        frames.reverse()
    elif corruption == "nan":
        frames[30]["pelvis"][0] = float("nan")
    elif corruption == "shape":
        frames[30]["pelvis"] = 0.5
    elif corruption == "spacing":
        frames[30]["left_foot"] = frames[30]["right_foot"]
    else:
        frames[30]["time"] = 0.4
    with pytest.raises(ValueError):
        measure_window(frames)


def test_empty_window_has_no_peak():
    result = measure_window([])
    assert result["naive_peak"] is None and result["accepted_peak"] is None


def test_stale_source_stops_execution(tmp_path, monkeypatch):
    from bdb2027 import study_runner

    monkeypatch.setattr(study_runner, "LOADED_SOURCE_HASHES", {})
    with pytest.raises(ValueError, match="Restart"):
        run_pose_study(tmp_path)


def test_study_preserves_paired_conditions_and_reproduces_inputs(tmp_path):
    first = run_pose_study(tmp_path / "first")
    first_path = Path(first["output_directory"])
    saved_first = (first_path / "report.json").read_bytes()
    second = run_pose_study(tmp_path / "first")
    assert first["output_directory"] != second["output_directory"]
    assert (first_path / "report.json").read_bytes() == saved_first
    assert first["players"] == first["repetitions"] == 24
    assert first["versions"] == 144 and first["criteria_passed"]
    assert first["comparisons"] == second["comparisons"]
    assert first["manifest"]["input_sha256"] == second["manifest"]["input_sha256"]
    assert first["manifest"]["input_sha256"]["synthetic-inputs.jsonl"] == _digest(first_path / "synthetic-inputs.jsonl")
    assert first["manifest"]["plan_file_sha256"] == _digest(first_path / "plan.json")
    groups = {row["condition"]: row for row in first["comparisons"]}
    assert groups["complete"]["accepted"] == 24
    assert groups["complete"]["maximum_absolute_error"] < 1e-12
    assert groups["early_frames_missing"]["mean_understatement_percent"] == pytest.approx(0)
    assert groups["early_frames_missing"]["rejected"] == 24
    assert groups["peak_frames_missing"]["understated"] == 24
    assert groups["wider_peak_gap"]["mean_understatement_percent"] > groups["peak_frames_missing"]["mean_understatement_percent"]
    populations = [
        {row["player"] for row in first["measurements"] if row["condition"] == condition}
        for condition in groups
    ]
    assert all(players == populations[0] for players in populations)
    assert json.loads((first_path / "report.json").read_text()) == first
