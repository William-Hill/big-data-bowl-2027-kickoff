"""Check candidate selection, reserved-player isolation, and source contracts."""
import csv
import json
from copy import deepcopy
from pathlib import Path

import numpy as np
import pytest
from scipy.stats import false_discovery_control

from bdb2027.drill_phases import group_attempt_frames
from bdb2027.search_inputs import build_search_inputs, candidate_family, movement_features
from bdb2027.search_runner import DEFAULT_SEARCH_PLAN, discover, validate
from bdb2027.search_statistics import player_partition, select_candidate, validate_candidate


@pytest.fixture
def plan():
    return json.loads(DEFAULT_SEARCH_PLAN.read_text())


def _synthetic_inputs(plan):
    rng = np.random.default_rng(91)
    rows = []
    for index in range(240):
        forty = float(rng.normal(4.6, 0.2))
        feature = float(rng.normal(4, 1))
        year = 2023 + index % 3
        rows.append({
            "nfl_id": str(index + 1), "forty": forty, "feature": feature,
            "draft_year": year, "interior": 0, "plays": 100,
            "outcome": 2 - 0.4 * forty + 0.8 * feature + 0.1 * (year - 2023) + float(rng.normal(0, 0.08)),
        })
    noise = [{**row, "feature": float(rng.normal(4, 1))} for row in rows]
    candidates = [
        {"id": name, "group": "WR", "minimum_plays": 20} for name in ("signal", "noise", "empty")
    ]
    return {
        "candidates": candidates, "cohorts": {"signal": rows, "noise": noise, "empty": []},
        "exclusions": {row["id"]: {} for row in candidates},
    }


def test_plan_has_sixty_unique_candidates(plan):
    family = candidate_family(plan)
    assert len(family) == len({row["id"] for row in family}) == 60


def test_reserved_outcomes_do_not_change_selection(plan):
    inputs = _synthetic_inputs(plan)
    first = select_candidate(inputs, plan)
    changed = deepcopy(inputs)
    for rows in changed["cohorts"].values():
        for row in rows:
            if player_partition(row["nfl_id"], plan) == "validation":
                row["outcome"] = 10000 - row["outcome"]
                row["feature"] = -10000
    assert select_candidate(changed, plan) == first
    assert first["selected_id"] == "signal"


def test_known_added_signal_survives_reserved_validation(plan):
    inputs = _synthetic_inputs(plan)
    selection = select_candidate(inputs, plan)
    result = validate_candidate(inputs, plan, selection)
    assert result["supported"]
    assert result["primary"]["partial"]["interval_95"][0] > 0.9
    assert result["primary"]["mae_improvement_interval_95"][0] > 0
    assert not set(result["discovery_ids"]) & set(result["validation_ids"])
    assert result["sensitivity"]["supported"]


def test_wrong_validation_direction_fails_without_a_replacement(plan):
    inputs = _synthetic_inputs(plan)
    selection = select_candidate(inputs, plan)
    for row in inputs["cohorts"]["signal"]:
        if player_partition(row["nfl_id"], plan) == "validation":
            row["outcome"] = 20 - row["outcome"]
    result = validate_candidate(inputs, plan, selection)
    assert not result["supported"]
    assert result["selected_id"] == "signal"
    assert result["primary"]["partial"]["r"] < 0


def test_validation_outcome_does_not_change_frozen_predictions(plan):
    inputs = _synthetic_inputs(plan)
    selection = select_candidate(inputs, plan)
    first = validate_candidate(inputs, plan, selection)
    changed = deepcopy(inputs)
    for row in changed["cohorts"]["signal"]:
        if player_partition(row["nfl_id"], plan) == "validation":
            row["outcome"] += 10
    second = validate_candidate(changed, plan, selection)
    for left, right in zip(first["primary"]["predictions"], second["primary"]["predictions"], strict=True):
        assert left["baseline"] == right["baseline"]
        assert left["extended"] == right["extended"]


def test_multiplicity_adjustment_matches_scipy_and_counts_ineligible_candidates(plan):
    selection = select_candidate(_synthetic_inputs(plan), plan)
    results = selection["results"]
    p_values = [row.get("discovery", {}).get("partial", {}).get("p_two_sided", 1) for row in results]
    expected = false_discovery_control(p_values, method="by")
    assert [row["discovery_q_by"] for row in results] == pytest.approx(expected)


def test_followup_correction_counts_the_previous_search(plan):
    plan["additional_prior_tests"] = 60
    results = select_candidate(_synthetic_inputs(plan), plan)["results"]
    p_values = [row.get("discovery", {}).get("partial", {}).get("p_two_sided", 1) for row in results]
    expected = false_discovery_control([*p_values, *([1] * 60)], method="by")
    assert [row["discovery_q_by"] for row in results] == pytest.approx(expected[:len(results)])


def test_line_position_controls_preserve_a_known_added_signal(plan):
    inputs = _synthetic_inputs(plan)
    inputs["candidates"] = [inputs["candidates"][0]]
    inputs["candidates"][0]["group"] = "OL"
    rng = np.random.default_rng(7)
    for index, row in enumerate(inputs["cohorts"]["signal"]):
        row["is_tackle"] = int(index // 3 % 3 == 0)
        row["is_center"] = int(index // 3 % 3 == 1)
        row["outcome"] = 0.9 + 0.02 * (row["feature"] - 4) + 0.004 * row["is_tackle"] + float(rng.normal(0, 0.002))
    result = validate_candidate(inputs, plan, select_candidate(inputs, plan))
    assert result["supported"]
    assert result["outcome_unit"] == "fraction"
    assert result["primary"]["out_of_range_predictions"] == {"baseline": 0, "extended": 0}


def test_duplicate_players_fail_before_selection(plan):
    inputs = _synthetic_inputs(plan)
    inputs["cohorts"]["signal"].append(inputs["cohorts"]["signal"][0])
    with pytest.raises(ValueError, match="unique"):
        select_candidate(inputs, plan)


def test_analytic_validation_matches_explicit_refits(plan):
    inputs = _synthetic_inputs(plan)
    result = select_candidate(inputs, plan)
    rows = [row for row in inputs["cohorts"]["signal"] if player_partition(row["nfl_id"], plan) == "discovery"]
    x = np.array([[1, row["forty"], row["draft_year"] == 2024, row["draft_year"] == 2025, row["feature"]] for row in rows])
    y = np.array([row["outcome"] for row in rows])
    errors = []
    for index in range(len(y)):
        keep = np.arange(len(y)) != index
        beta = np.linalg.lstsq(x[keep], y[keep], rcond=None)[0]
        errors.append(abs(y[index] - x[index] @ beta))
    summary = next(row["discovery"] for row in result["results"] if row["id"] == "signal")
    assert summary["extended_loo_mae"] == pytest.approx(np.mean(errors))


def _frames():
    return [
        {"time": index / 10, "speed": 0.5 if index == 0 else 2 + (index - 1) * 0.2,
         "direction": 0, "x": index / 10, "y": 0}
        for index in range(12)
    ]


def test_top_speed_does_not_require_a_turn():
    features = movement_features(_frames())
    assert features["top_speed"] == pytest.approx(4)
    assert features["early_speed_gain"] == pytest.approx(2)
    assert features["speed_at_turn"] is None


def test_incomplete_or_censored_start_has_no_early_gain():
    assert movement_features(_frames()[:-1])["early_speed_gain"] is None
    frames = _frames()
    frames[0]["speed"] = 2
    assert movement_features(frames)["early_speed_gain"] is None


def test_a_late_turn_has_no_complete_reacceleration_window():
    frames = _frames()
    for frame in frames[9:]:
        frame["direction"] = 90
    result = movement_features(frames)
    assert result["speed_at_turn"] is not None
    assert result["speed_gain_after_turn"] is None


@pytest.mark.parametrize("missing_speed", [False, True])
@pytest.mark.parametrize("gap", [range(11, 16), range(11, 20)])
def test_reacceleration_rejects_gaps_inside_and_across_the_window(missing_speed, gap):
    rows = [
        {"nfl_id": "fixture", "event_id": "1", "drill_name": "cut", "attempt": "1",
         "time": index / 10, "s": 0.5 if index == 0 else 2 + index * 0.2,
         "dir": 0 if index < 8 else 90, "x": index / 10, "y": 0}
        for index in range(21)
    ]
    complete = movement_features(next(iter(group_attempt_frames(rows).values())))
    assert complete["speed_gain_after_turn"] == pytest.approx(2)
    broken = [dict(row, s=None) if index in gap else row for index, row in enumerate(rows)]
    if not missing_speed:
        broken = [row for row in broken if row["s"] is not None]
    measured = movement_features(next(iter(group_attempt_frames(broken).values())))
    assert measured["speed_at_turn"] == complete["speed_at_turn"]
    assert measured["top_speed"] == complete["top_speed"]
    assert measured["speed_gain_after_turn"] is None


def test_early_gain_rejects_an_internal_gap_despite_a_recorded_endpoint():
    frames = _frames()
    frames[4]["time"] = 0.8
    frames[5]["time"] = 0.82
    frames[6]["time"] = 0.84
    frames[7]["time"] = 0.86
    frames[8]["time"] = 0.88
    assert movement_features(frames)["early_speed_gain"] is None


def _write(path, rows):
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


@pytest.fixture
def search_root(bdb2027_data_root, plan):
    raw = bdb2027_data_root / "raw/bdb2027"
    _write(raw / "players.csv", [
        {"nfl_id": "1", "nfl_position": "WR", "draft_year": 2023},
        {"nfl_id": "2", "nfl_position": "DT", "draft_year": 2024},
    ])
    _write(raw / "combine_results.csv", [{"nfl_id": "1", "forty": 4.5}, {"nfl_id": "2", "forty": 5}])
    _write(raw / "games.csv", [{"game_id": "game", "season": 2023, "season_type": "REG"}])
    frames = []
    for identifier, drill in [("1", "COMEBACK_ROUTE_RIGHT"), ("2", "PASS_RUSH_DRILL")]:
        for index, frame in enumerate(_frames()):
            frames.append({
                "nfl_id": identifier, "event_id": "event", "drill_name": drill, "attempt": 1,
                "time": frame["time"], "s": frame["speed"], "dir": 90 if index > 4 else 0,
                "x": frame["x"], "y": 0, "entity_type": "PLAYER",
            })
    _write(raw / "combine_tracking.csv", frames)
    row = {
        "nfl_id": "1", "game_id": "game", "play_id": "1", "team_abbr": "A", "possession_team": "A",
        "pass_result": "C", "play_nullified_by_penalty": "N", "route_ran": "HITCH",
        "team_coverage_man_zone": "MAN_COVERAGE", "separation_at_pass_forward": 2, "player_get_off": "NA",
    }
    _write(raw / "player_play.csv", [
        row,
        {**row, "play_id": "2", "route_ran": "GO", "team_coverage_man_zone": "ZONE_COVERAGE", "separation_at_pass_forward": 4},
        {**row, "play_id": "3", "play_nullified_by_penalty": "Y", "separation_at_pass_forward": 99},
        {**row, "play_id": "4", "pass_result": "NA", "separation_at_pass_forward": 99},
        {**row, "play_id": "5", "team_abbr": "B", "separation_at_pass_forward": 99},
        {**row, "nfl_id": "2", "team_abbr": "B", "route_ran": "NA", "separation_at_pass_forward": "NA", "player_get_off": 0.8},
    ])
    plan["minimum_plays"] = dict.fromkeys(plan["minimum_plays"], 1)
    return bdb2027_data_root


def test_cohorts_use_context_filters_and_correct_outcome_sign(search_root, plan):
    inputs = build_search_inputs(search_root, plan)
    prefix = "WR/COMEBACK_ROUTE_RIGHT/top_speed/"
    assert inputs["cohorts"][prefix + "all_routes"][0]["outcome"] == 3
    assert inputs["cohorts"][prefix + "man_coverage"][0]["outcome"] == 2
    assert inputs["cohorts"][prefix + "matched_route"][0]["outcome"] == 2
    assert inputs["cohorts"]["DL/PASS_RUSH_DRILL/top_speed/pass_rush"][0]["outcome"] == -0.8
    assert inputs["diagnostics"]["excluded_rows"] == {"nullified_or_not_pass": 2, "wrong_side_or_no_route": 1}


@pytest.mark.parametrize("filename,label", [("player_play.csv", "Player-play"), ("combine_tracking.csv", "Tracking frame")])
def test_search_rejects_duplicate_source_keys(search_root, plan, filename, label):
    path = search_root / "raw/bdb2027" / filename
    lines = path.read_text().splitlines()
    path.write_text("\n".join([*lines, lines[1]]) + "\n")
    with pytest.raises(ValueError, match=label):
        build_search_inputs(search_root, plan)


def test_recorded_selection_and_inputs_cannot_change_before_validation(search_root, plan, tmp_path):
    path = tmp_path / "plan.json"
    path.write_text(json.dumps(plan))
    run = discover(search_root, path, tmp_path / "search")
    assert run["candidates"] == 60
    assert validate(run["run_directory"])["status"] == "no_candidate_selected"
    validation_path = Path(run["run_directory"]) / "validation.json"
    validation_path.write_text(json.dumps({"status": "no_candidate_selected", "supported": True}))
    with pytest.raises(ValueError, match="validation result changed"):
        validate(run["run_directory"])

    selection_path = Path(run["run_directory"]) / "selection.json"
    selection = json.loads(selection_path.read_text())
    selection["selected_id"] = "replacement"
    selection_path.write_text(json.dumps(selection))
    with pytest.raises(ValueError, match="selection changed"):
        validate(run["run_directory"])


def test_pressure_outcome_excludes_missing_flags(search_root):
    raw = search_root / "raw/bdb2027"
    for filename in ("players.csv", "combine_tracking.csv", "player_play.csv"):
        with (raw / filename).open() as stream:
            rows = list(csv.DictReader(stream))
        for row in rows:
            if filename == "players.csv":
                row["nfl_position"] = "G" if row["nfl_id"] == "1" else "T"
            elif filename == "combine_tracking.csv":
                row["drill_name"] = "FIVE_YARD_WAVE_DRILL_SLIDE_AND_SHUFFLE"
            else:
                row["pressure_allowed"] = "TRUE" if row["play_id"] == "2" else "FALSE"
        if filename == "player_play.csv":
            rows.append({**rows[0], "play_id": "6", "pressure_allowed": "NA"})
        _write(raw / filename, rows)
    plan = json.loads(DEFAULT_SEARCH_PLAN.with_name("pass-protection-search-plan.json").read_text())
    plan["minimum_plays"]["pass_protection"] = 1
    inputs = build_search_inputs(search_root, plan)
    assert len(inputs["candidates"]) == 9
    cohort = inputs["cohorts"]["OL/FIVE_YARD_WAVE_DRILL_SLIDE_AND_SHUFFLE/top_speed/pass_protection"]
    assert cohort[0]["outcome"] == 0.5
    assert cohort[0]["plays"] == 2
    assert inputs["diagnostics"]["excluded_rows"]["missing_outcome"] == 1
