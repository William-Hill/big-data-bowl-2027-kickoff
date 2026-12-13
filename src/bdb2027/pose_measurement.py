"""Measure a synthetic pose window without hiding missing observations."""
import math

JOINTS = ("pelvis", "left_foot", "right_foot")


def lateral_offset(frame):
    """Return normalized lateral displacement, or None for a missing joint."""
    points = [frame.get(joint) for joint in JOINTS]
    if any(point is None for point in points):
        return None
    if any(not isinstance(point, (list, tuple)) or len(point) != 3 or any(type(value) not in (int, float) or not math.isfinite(value)
                                 for value in point) for point in points):
        raise ValueError("Each joint needs three finite coordinates.")
    pelvis, left, right = points
    spacing = abs(right[0] - left[0])
    if spacing < 0.05:
        raise ValueError("Lateral foot spacing must be at least 0.05 meters.")
    return abs(pelvis[0] - (left[0] + right[0]) / 2) / spacing


def measure_window(frames, fps=60, duration=1, maximum_gap_intervals=1.5):
    """Return the naive peak and an accepted peak only for a complete window."""
    if (any(type(value) not in (int, float) or not math.isfinite(value)
            for value in (fps, duration, maximum_gap_intervals))
            or fps <= 0 or duration <= 0 or maximum_gap_intervals < 1):
        raise ValueError("The sampling and window rules must be positive.")
    values, reasons = [], []
    previous = None
    for frame in frames:
        index, instant = frame["frame"], frame["time"]
        if type(index) is not int or type(instant) not in (int, float) or not math.isfinite(instant):
            raise ValueError("Frame indices and timestamps must be finite and numeric.")
        if not 0 <= instant <= duration or abs(index / fps - instant) > 1e-9:
            raise ValueError("The frame index and timestamp do not match the declared sampling.")
        if previous is not None:
            if instant <= previous:
                raise ValueError("Frame timestamps must be unique and increasing.")
            if instant - previous > maximum_gap_intervals / fps + 1e-9:
                reasons.append("internal_gap")
        previous = instant
        value = lateral_offset(frame)
        if value is None:
            reasons.append("missing_joint")
        else:
            values.append(value)
    if not frames or abs(frames[0]["time"]) > 1e-9 or abs(frames[-1]["time"] - duration) > 1e-9:
        reasons.append("endpoint_missing")
    naive = max(values) if values else None
    if naive is None:
        reasons.append("no_measurements")
    reasons = sorted(set(reasons))
    return {"naive_peak": naive, "accepted_peak": None if reasons else naive,
            "available": not reasons, "reasons": reasons, "observed_frames": len(frames)}


def check_pose_fixture():
    """Check independent geometric answers and explicit rejection paths."""
    frames = [
        {"frame": index, "time": index / 60, "pelvis": [0.5 if index == 30 else 0.1, 0, 1],
         "left_foot": [-0.5, 0, 0], "right_foot": [0.5, 0, 0]}
        for index in range(61)
    ]
    if measure_window(frames)["accepted_peak"] != 0.5:
        raise ValueError("The known geometric answer failed.")
    gap = measure_window([frame for frame in frames if frame["frame"] != 30])
    missing = measure_window([{**frame, "pelvis": None} if frame["frame"] == 30 else frame for frame in frames])
    if gap["naive_peak"] != 0.1 or gap["available"] or missing["available"]:
        raise ValueError("The incomplete-window checks failed.")
    if measure_window(frames[:-1])["available"]:
        raise ValueError("The endpoint check failed.")
    try:
        measure_window([frames[0], *frames])
    except ValueError:
        pass
    else:
        raise ValueError("The duplicate-frame check failed.")
    return {"passed": True, "players": 1, "checks": [
        "The complete window returns the known geometric peak.",
        "A missing peak changes the naive value and stops the guarded measurement.",
        "A missing joint or endpoint stops the guarded measurement.",
        "A duplicate frame stops execution.",
    ], "scope": "Synthetic code checks only. These checks do not validate a football metric or general agent reliability."}
