"""Turn Combine tracking rows into drill phase and player feature summaries.

These are workshop starting points, not final competition features. Inspect the plots, check the phase boundaries,
and change the definitions for the drill and position that you choose.
"""
import math
from collections import defaultdict
from datetime import datetime

from bdb2027.features import compute_attempt_features, feature_registry, register_feature

FULL_TURN_DEGREES = 360.0
HALF_TURN_DEGREES = 180.0
DEFAULT_MOVING_SPEED_MINIMUM = 1.0
DEFAULT_TURN_RATE_MINIMUM = 60.0
SMOOTHING_WIDTH = 3
AFTER_TURN_WINDOW_SECONDS = 1.0


def parse_instant(value):
    """Return a numeric timestamp or a datetime for one tracking time value."""
    try:
        return float(value)
    except (TypeError, ValueError):
        return datetime.fromisoformat(str(value).replace("Z", "+00:00"))


def seconds_between(start, end):
    """Return the seconds between two parsed time values."""
    if isinstance(start, float) and isinstance(end, float):
        return end - start
    return (end - start).total_seconds()


def optional_float(value):
    """Return a float, or None for a missing value."""
    return None if value is None else float(value)


def attempt_key(row):
    """Return the stable key of one Combine drill attempt."""
    return row["nfl_id"], row.get("event_id"), row.get("drill_name"), row.get("attempt")


def group_attempt_frames(rows):
    """Group streamed Combine tracking rows into normalized frame lists.

    Each frame is a dict with time (seconds from attempt start), speed, direction, x, and y. Rows with missing time
    or speed are omitted. The function keeps all rows of the filtered drill in memory. Use a drill filter when you
    call the loader. A future implementation can stream ordered attempts one at a time.
    """
    grouped = defaultdict(list)
    for row in rows:
        if row.get("time") is None or row.get("s") is None:
            continue
        grouped[attempt_key(row)].append({
            "instant": parse_instant(row["time"]),
            "speed": float(row["s"]),
            "direction": optional_float(row.get("dir")),
            "x": optional_float(row.get("x")),
            "y": optional_float(row.get("y")),
        })
    attempts = {}
    for key, frames in grouped.items():
        ordered = sorted(frames, key=lambda frame: frame["instant"])
        start = ordered[0]["instant"]
        attempts[key] = [{
            "time": seconds_between(start, frame["instant"]),
            "speed": frame["speed"],
            "direction": frame["direction"],
            "x": frame["x"],
            "y": frame["y"],
        } for frame in ordered]
    return attempts


def heading_change(previous_degrees, current_degrees):
    """Return the signed heading change in degrees, wrapped to -180 through 180."""
    return (current_degrees - previous_degrees + HALF_TURN_DEGREES) % FULL_TURN_DEGREES - HALF_TURN_DEGREES


def heading_rates(frames, moving_speed_minimum=DEFAULT_MOVING_SPEED_MINIMUM):
    """Return the absolute heading rate of each frame in degrees per second, or None where undefined."""
    rates = [None]
    for previous, current in zip(frames, frames[1:], strict=False):
        moving = previous["speed"] >= moving_speed_minimum and current["speed"] >= moving_speed_minimum
        has_direction = previous["direction"] is not None and current["direction"] is not None
        time_step = current["time"] - previous["time"]
        if moving and has_direction and time_step > 0:
            rates.append(abs(heading_change(previous["direction"], current["direction"])) / time_step)
        else:
            rates.append(None)
    return rates


def smoothed_rates(rates, width=SMOOTHING_WIDTH):
    """Return the centered mean of defined neighboring rates."""
    half = width // 2
    smoothed = []
    for index, rate in enumerate(rates):
        neighbors = [value for value in rates[max(0, index - half):index + half + 1] if value is not None]
        smoothed.append(None if rate is None else sum(neighbors) / len(neighbors))
    return smoothed


def movement_start_index(frames, moving_speed_minimum=DEFAULT_MOVING_SPEED_MINIMUM):
    """Return the first frame index at or above the moving speed minimum, or None."""
    for index, frame in enumerate(frames):
        if frame["speed"] >= moving_speed_minimum:
            return index
    return None


def turn_frame_index(frames, moving_speed_minimum=DEFAULT_MOVING_SPEED_MINIMUM, turn_rate_minimum=DEFAULT_TURN_RATE_MINIMUM):
    """Return the frame with the largest smoothed heading rate, or None when no sharp turn is present."""
    smoothed = smoothed_rates(heading_rates(frames, moving_speed_minimum))
    candidates = [(rate, index) for index, rate in enumerate(smoothed) if rate is not None]
    if not candidates:
        return None
    best_rate = max(rate for rate, _ in candidates)
    best_index = min(index for rate, index in candidates if rate == best_rate)
    return best_index if best_rate >= turn_rate_minimum else None


def frames_after_turn(frames, turn_index, window_seconds=AFTER_TURN_WINDOW_SECONDS):
    """Return the frames after the turn frame and inside the time window."""
    turn_time = frames[turn_index]["time"]
    return [frame for frame in frames if turn_time < frame["time"] <= turn_time + window_seconds]


def phase_summary(frames, moving_speed_minimum=DEFAULT_MOVING_SPEED_MINIMUM, turn_rate_minimum=DEFAULT_TURN_RATE_MINIMUM):
    """Return drill phase measurements for one attempt.

    The phase boundary is the largest smoothed heading-rate peak. This simple definition fits sharp-cut drills better
    than gradual-transition drills. Treat it as a first draft.
    """
    if not frames:
        return {"frames": 0, "valid": False, "reason": "no_frames"}
    start_index = movement_start_index(frames, moving_speed_minimum)
    turn_index = turn_frame_index(frames, moving_speed_minimum, turn_rate_minimum)
    after_turn = [] if turn_index is None else frames_after_turn(frames, turn_index)
    speed_at_turn = None if turn_index is None else frames[turn_index]["speed"]
    top_speed_after_turn = None if not after_turn else max(frame["speed"] for frame in after_turn)
    return {
        "frames": len(frames),
        "valid": turn_index is not None,
        "reason": None if turn_index is not None else "no_detected_turn",
        "duration_seconds": frames[-1]["time"] - frames[0]["time"],
        "movement_start_time": None if start_index is None else frames[start_index]["time"],
        "turn_time": None if turn_index is None else frames[turn_index]["time"],
        "top_speed": max(frame["speed"] for frame in frames),
        "speed_at_turn": speed_at_turn,
        "top_speed_after_turn": top_speed_after_turn,
        "speed_gain_after_turn": None if speed_at_turn is None or top_speed_after_turn is None else top_speed_after_turn - speed_at_turn,
    }


def attempt_summaries(rows):
    """Return one summary row for each Combine attempt in streamed tracking rows."""
    summaries = []
    for (nfl_id, event_id, drill_name, attempt), frames in sorted(group_attempt_frames(rows).items()):
        summary = phase_summary(frames)
        feature_values = compute_attempt_features(frames, summary)
        summaries.append({
            "nfl_id": nfl_id,
            "event_id": event_id,
            "drill_name": drill_name,
            "attempt": attempt,
            **summary,
            **feature_values,
        })
    return summaries


def mean_or_none(values):
    """Return the arithmetic mean of values, or None for an empty sequence."""
    values = list(values)
    return None if not values else sum(values) / len(values)


def player_feature_summary(attempt_rows):
    """Return one row for each player with means across valid attempts."""
    grouped = defaultdict(list)
    for row in attempt_rows:
        grouped[row["nfl_id"]].append(row)
    registry = feature_registry()
    features = []
    for nfl_id, rows in sorted(grouped.items()):
        valid = [row for row in rows if row.get("valid")]
        entry = {
            "nfl_id": nfl_id,
            "attempts": len(rows),
            "valid_attempts": len(valid),
        }
        for feature_id, spec in registry.items():
            values = [
                row[feature_id] if feature_id in row else spec["compute"]([], row)
                for row in valid
            ]
            entry[feature_id] = mean_or_none(value for value in values if value is not None)
        features.append(entry)
    return features


def finite_or_none(value):
    """Return None when a value is missing, NaN, or infinite."""
    return None if value is None or not math.isfinite(value) else value


register_feature(
    "mean_speed_gain_after_turn",
    label="Speed gain after turn",
    unit="yards per second",
    description="Top speed in the second after the sharpest turn minus speed at the turn.",
    compute=lambda frames, summary: summary.get("speed_gain_after_turn"),
)
register_feature(
    "mean_speed_at_turn",
    label="Speed at turn",
    unit="yards per second",
    description="Speed at the sharpest detected turn.",
    compute=lambda frames, summary: summary.get("speed_at_turn"),
)
register_feature(
    "mean_top_speed",
    label="Top speed",
    unit="yards per second",
    description="Mean top speed across valid drill attempts.",
    compute=lambda frames, summary: summary.get("top_speed"),
)
