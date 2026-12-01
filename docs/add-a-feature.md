# Add a drill feature

All Combine movement features live in one registry (`bdb2027.features`). Once you register a feature, it appears automatically in `drill_feature_rows`, the Experiment Bench (`/api/options` and `/api/experiment`), scripts, and the starter notebook.

## Example: deceleration into the turn

Add this function to `src/bdb2027/drill_phases.py` (or any module imported before running an experiment):

```python
from bdb2027.features import register_feature


@register_feature(
    "mean_deceleration_into_turn",
    label="Deceleration into turn",
    unit="yards per second squared",
    description="Speed drop per second during the 0.5 s before the sharpest turn.",
)
def deceleration_into_turn(frames, summary):
    turn_time = summary.get("turn_time")
    speed_at_turn = summary.get("speed_at_turn")
    if turn_time is None or speed_at_turn is None:
        return None
    before = [f for f in frames if turn_time - 0.5 <= f["time"] < turn_time]
    if not before:
        return None
    peak = max(before, key=lambda frame: frame["speed"])
    elapsed = turn_time - peak["time"]
    return (peak["speed"] - speed_at_turn) / elapsed if elapsed > 0 else None
```

## Verify it

1. Run `.venv/bin/python -m pytest` and add a unit test for your feature.
2. Start the Experiment Bench (`make bench`) and choose **Deceleration into turn** from the feature dropdown.
3. Inspect the sample size `n`, the 95% confidence interval, and the 40-yard-dash baseline before interpreting any exploratory correlation.

## Caveats to record

- **Football caveat:** Different drills and positions reward different braking profiles; a sharp cut for a WR is not the same action as a pass-rush bend for an edge rusher.
- **Data caveat:** Combine tracking is sampled at 10 Hz, so a 0.5 s window contains at most five frames and is sensitive to single-frame speed smoothing or turn-frame jitter.
