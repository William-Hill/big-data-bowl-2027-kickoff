"""Tests for the first exploratory link."""
from bdb2027.first_link import first_link_report, fisher_z_interval, join_feature_rows, pearson_correlation, summarize_player_play
from bdb2027.fixtures import ROOKIE_A


def test_pearson_correlation_returns_expected_positive_value():
    correlation, rows = pearson_correlation([(1, 2), (2, 4), (3, 6), (None, 8)])
    assert rows == 3
    assert round(correlation, 6) == 1.0


def test_pearson_correlation_needs_three_rows_and_variance():
    assert pearson_correlation([(1, 2), (2, 4)]) == (None, 2)
    assert pearson_correlation([(1, 1), (1, 2), (1, 3)]) == (None, 3)


def test_summarize_player_play_counts_rows(bdb2027_data_root):
    summary = summarize_player_play(bdb2027_data_root)
    assert summary[ROOKIE_A]["player_play_rows"] == 1
    assert summary[ROOKIE_A]["pass_play_rows"] == 1
    assert summary[ROOKIE_A]["man_coverage_rows"] == 1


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
    assert summary[ROOKIE_A]["mean_player_get_off"] == 0.82
    assert summary[ROOKIE_A]["pass_rush_rows"] == 1
