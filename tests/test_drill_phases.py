"""Tests for generic drill phase measurements."""
from bdb2027.drill_phases import (
    attempt_summaries,
    group_attempt_frames,
    heading_change,
    phase_summary,
    player_feature_summary,
    turn_frame_index,
)


def turning_frames():
    """Return synthetic frames with one sharp turn."""
    frames = []
    for index in range(30):
        direction = 0 if index < 10 else 90 if index >= 15 else (index - 9) * 18
        speed = 2.0 + index * 0.05
        frames.append({"time": index * 0.1, "speed": speed, "direction": direction, "x": None, "y": None})
    return frames


def test_heading_change_wraps_to_signed_degrees():
    assert heading_change(350, 10) == 20
    assert heading_change(10, 350) == -20


def test_turn_frame_index_detects_the_sharp_turn():
    index = turn_frame_index(turning_frames())
    assert 8 <= index <= 12


def test_phase_summary_returns_turn_measurements():
    summary = phase_summary(turning_frames())
    assert summary["valid"] is True
    assert summary["speed_at_turn"] is not None
    assert summary["top_speed_after_turn"] > summary["speed_at_turn"]
    assert summary["speed_gain_after_turn"] > 0


def test_group_attempt_frames_normalizes_iso_time():
    rows = [
        {
            "nfl_id": "1",
            "event_id": "E",
            "drill_name": "D",
            "attempt": "1",
            "time": "2024-03-01T10:00:00.000",
            "s": "1.0",
            "dir": "0",
            "x": "0",
            "y": "0",
        },
        {
            "nfl_id": "1",
            "event_id": "E",
            "drill_name": "D",
            "attempt": "1",
            "time": "2024-03-01T10:00:00.100",
            "s": "2.0",
            "dir": "10",
            "x": "1",
            "y": "0",
        },
    ]
    frames = group_attempt_frames(rows)[("1", "E", "D", "1")]
    assert [frame["time"] for frame in frames] == [0.0, 0.1]
    assert frames[1]["speed"] == 2.0


def test_player_feature_summary_averages_valid_attempts():
    attempts = [
        {"nfl_id": "1", "valid": True, "top_speed": 8.0, "speed_at_turn": 5.0, "speed_gain_after_turn": 3.0},
        {"nfl_id": "1", "valid": True, "top_speed": 6.0, "speed_at_turn": 4.0, "speed_gain_after_turn": 2.0},
        {"nfl_id": "1", "valid": False, "top_speed": 100.0, "speed_at_turn": None, "speed_gain_after_turn": None},
    ]
    assert player_feature_summary(attempts) == [{
        "nfl_id": "1", "attempts": 3, "valid_attempts": 2, "mean_top_speed": 7.0,
        "mean_speed_at_turn": 4.5, "mean_speed_gain_after_turn": 2.5,
    }]


def test_attempt_summaries_returns_rows():
    rows = [
        {"nfl_id": "1", "event_id": "E", "drill_name": "D", "attempt": "1", "time": float(index) / 10,
         "s": str(frame["speed"]), "dir": str(frame["direction"]), "x": "0", "y": "0"}
        for index, frame in enumerate(turning_frames())
    ]
    summaries = attempt_summaries(rows)
    assert len(summaries) == 1
    assert summaries[0]["valid"] is True
