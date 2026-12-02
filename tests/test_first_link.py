"""Tests for the first exploratory link."""
from bdb2027.first_link import (
    drill_feature_rows,
    first_link_report,
    fisher_z_interval,
    join_feature_rows,
    partial_correlation,
    pearson_correlation,
    summarize_player_play,
)
from bdb2027.fixtures import PASS_RUSH_DRILL, ROOKIE_A


def test_pearson_correlation_returns_expected_positive_value():
    correlation, rows = pearson_correlation([(1, 2), (2, 4), (3, 6), (None, 8)])
    assert rows == 3
    assert round(correlation, 6) == 1.0


def test_pearson_correlation_needs_three_rows_and_variance():
    assert pearson_correlation([(1, 2), (2, 4)]) == (None, 2)
    assert pearson_correlation([(1, 1), (1, 2), (1, 3)]) == (None, 3)


def test_summarize_player_play_counts_rows(bdb2027_data_root):
    summary = summarize_player_play(bdb2027_data_root)
    assert summary[ROOKIE_A]["player_play_rows"] > 0
    assert summary[ROOKIE_A]["pass_play_rows"] == summary[ROOKIE_A]["player_play_rows"]
    assert summary[ROOKIE_A]["man_coverage_rows"] + summary[ROOKIE_A]["zone_coverage_rows"] == summary[ROOKIE_A]["player_play_rows"]


def test_join_feature_rows_combines_sources():
    joined = join_feature_rows(
        [{"nfl_id": "1", "mean_speed_gain_after_turn": 2.0}],
        {"1": {"player_play_rows": 20, "pass_play_rows": 10, "zone_coverage_rows": 6}},
        {"1": {"forty": "4.50"}},
    )
    assert joined[0]["forty"] == 4.5
    assert joined[0]["player_play_rows"] == 20
    report = first_link_report(joined)
    assert report["players"] == 1


def test_fisher_z_interval_contains_the_point_estimate():
    low, high = fisher_z_interval(0.5, 10)
    assert low < 0.5 < high


def test_summarize_player_play_returns_performance_means(bdb2027_data_root):
    summary = summarize_player_play(bdb2027_data_root)
    assert 0.45 <= summary[ROOKIE_A]["mean_player_get_off"] <= 1.5
    assert summary[ROOKIE_A]["pass_rush_rows"] > 0


def test_fixture_supports_the_documented_first_link_path(bdb2027_data_root):
    features = drill_feature_rows(PASS_RUSH_DRILL, bdb2027_data_root)
    outcomes = summarize_player_play(bdb2027_data_root)
    joined = join_feature_rows(features, outcomes, {})
    report = first_link_report(joined)
    assert len(joined) == 18
    assert all(row["valid_attempts"] == 1 for row in joined)
    assert report["feature"]["rows"] == 12
    assert report["feature"]["correlation"] is not None
    assert report["feature"]["interval_95"] is not None
    assert "feature_given_forty" in report


def test_partial_correlation_matches_hand_computed_example():
    # z = [-2, -1, 0, 1, 2], e_x = [1, -1, 0, -1, 1] (orthogonal to z), e_y = [1, -1, 0, -1, 1]
    # x = z + e_x, y = z + e_y => residuals after controlling for z are identical, so r_{xy.z} = 1.0
    triples = [(-1.0, -1.0, -2.0), (-2.0, -2.0, -1.0), (0.0, 0.0, 0.0), (0.0, 0.0, 1.0), (3.0, 3.0, 2.0)]
    r_partial, n = partial_correlation(triples)
    assert n == 5
    assert round(r_partial, 6) == 1.0

    # Orthogonal residuals: z = [-1, -1, 1, 1], e_x = [-1, 1, -1, 1], e_y = [-1, 1, 1, -1]
    # x = 2*z + e_x, y = 2*z + e_y => r_xy = 4/5, r_xz = 2/sqrt(5), r_yz = 2/sqrt(5) => r_{xy.z} = 0.0
    orthogonal = [(-3.0, -3.0, -1.0), (-1.0, -1.0, -1.0), (1.0, 3.0, 1.0), (3.0, 1.0, 1.0), (None, 1.0, 1.0)]
    r_zero, n_zero = partial_correlation(orthogonal)
    assert n_zero == 4
    assert abs(r_zero) < 1e-9

    # Non-trivial hand-computed case: z = [-1, -1, -1, 1, 1, 1] (mean 0),
    # e_x = [1, -1, 0, 1, -1, 0] (orthogonal to z, ss=4), e_y = [1, 0, -1, 1, 0, -1] (orthogonal to z, ss=4),
    # dot(e_x, e_y) = 2 => r_{xy.z} = 2 / sqrt(4 * 4) = 0.5 exactly.
    rows = [
        {"feat": 0.0, "out": 0.0, "forty": 1.0},
        {"feat": -2.0, "out": -1.0, "forty": 1.0},
        {"feat": -1.0, "out": -2.0, "forty": 1.0},
        {"feat": 2.0, "out": 2.0, "forty": -1.0},
        {"feat": 0.0, "out": 1.0, "forty": -1.0},
        {"feat": 1.0, "out": 0.0, "forty": -1.0},
    ]
    report = first_link_report(rows, feature_name="feat", outcome_name="out")
    given_forty = report["feature_given_forty"]
    assert given_forty["rows"] == 6
    assert abs(given_forty["correlation"] - 0.5) < 1e-6
    low, high = given_forty["interval_95"]
    assert low < 0.5 < high
