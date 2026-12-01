"""Tests for the first exploratory link."""
from bdb2027.first_link import (
    drill_feature_rows,
    first_link_report,
    fisher_z_interval,
    join_feature_rows,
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
