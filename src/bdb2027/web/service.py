"""Experiment service behind the web interface.

The service is the deep module. The FastAPI adapter only translates HTTP into
these method calls. Tests can exercise this module without a browser or server.
"""
from pathlib import Path

from bdb2027.config import data_root as configured_data_root
from bdb2027.files import COMBINE_TRACKING_RELATIVE_PATH, GAMES_RELATIVE_PATH, PLAYERS_RELATIVE_PATH
from bdb2027.first_link import drill_feature_rows, first_link_report, join_feature_rows, summarize_player_play
from bdb2027.io import data_file_path
from bdb2027.tables import load_combine_results, load_players
from bdb2027.tracking import iterate_combine_tracking_rows

FEATURE_OPTIONS = {
    "mean_speed_gain_after_turn": {
        "label": "Speed gain after turn",
        "unit": "yards per second",
        "description": "Top speed in the second after the sharpest turn minus speed at the turn.",
    },
    "mean_speed_at_turn": {
        "label": "Speed at turn",
        "unit": "yards per second",
        "description": "Speed at the sharpest detected turn.",
    },
    "mean_top_speed": {
        "label": "Top speed",
        "unit": "yards per second",
        "description": "Mean top speed across valid drill attempts.",
    },
}

OUTCOME_OPTIONS = {
    "mean_player_get_off": {
        "label": "Pass-rush get-off",
        "unit": "seconds",
        "description": "Mean get-off on regular-season pass-rush rows. Lower is faster.",
    },
    "mean_separation_at_pass_forward": {
        "label": "Separation at pass forward",
        "unit": "yards",
        "description": "Mean separation for route runners when the pass goes forward.",
    },
}

DEFAULT_DRILL = "PASS_RUSH_DRILL"
SEASONS = (2023, 2024, 2025)
MAX_TABLE_ROWS = 200


class ExperimentError(ValueError):
    """Raise a caller-correctable experiment error."""


class ExperimentDataMissing(ExperimentError):
    """Raise when the selected data root lacks the required files."""


class ExperimentService:
    """Run cached first-link experiments against one Big Data Bowl data root."""

    def __init__(self, data_root_directory=None):
        self.data_root = Path(configured_data_root(data_root_directory))
        self._drill_names = None
        self._experiment_cache = {}

    def status(self):
        """Return data availability without scanning the large tracking files."""
        required = [PLAYERS_RELATIVE_PATH, COMBINE_TRACKING_RELATIVE_PATH, GAMES_RELATIVE_PATH]
        present = [name for name in required if data_file_path(name, self.data_root).is_file()]
        missing = [name for name in required if not data_file_path(name, self.data_root).is_file()]
        mode = "missing"
        if present:
            mode = "fixture" if self.data_root.name == "fixture" else "data"
        return {
            "data_root": str(self.data_root),
            "mode": mode,
            "ready": not missing,
            "present_files": present,
            "missing_files": missing,
            "seasons": list(SEASONS),
            "warning": "Competition data stays out of the repository. Deployments use fixture data unless a volume is attached.",
        }

    def options(self):
        """Return drill, feature, outcome, and filter options."""
        self._require_ready()
        return {
            "drills": self._available_drills(),
            "default_drill": DEFAULT_DRILL,
            "features": [{"id": key, **value} for key, value in FEATURE_OPTIONS.items()],
            "outcomes": [{"id": key, **value} for key, value in OUTCOME_OPTIONS.items()],
            "seasons": list(SEASONS),
            "draft_years": self._available_draft_years(),
        }

    def run(self, drill_name=DEFAULT_DRILL, feature_name="mean_speed_gain_after_turn", outcome_name="mean_player_get_off",
            draft_year=None, season=None):
        """Run one experiment and return report metadata plus joined player rows."""
        self._require_ready()
        if feature_name not in FEATURE_OPTIONS:
            raise ExperimentError(f"Unknown feature {feature_name!r}.")
        if outcome_name not in OUTCOME_OPTIONS:
            raise ExperimentError(f"Unknown outcome {outcome_name!r}.")
        if drill_name not in self._available_drills():
            raise ExperimentError(f"Unknown drill {drill_name!r} in this data root.")
        draft_year = self._optional_int(draft_year, "draft_year")
        season = self._optional_int(season, "season")
        if season is not None and season not in SEASONS:
            raise ExperimentError(f"Season {season} is not in the game-tracking seasons {SEASONS}.")
        if draft_year is not None and draft_year not in self._available_draft_years():
            raise ExperimentError(f"Draft year {draft_year} is not in this data root.")

        key = (drill_name, feature_name, outcome_name, draft_year, season)
        if key not in self._experiment_cache:
            self._experiment_cache[key] = self._run_uncached(*key)
        return self._experiment_cache[key]

    def _run_uncached(self, drill_name, feature_name, outcome_name, draft_year, season):
        draft_years = None if draft_year is None else {draft_year}
        seasons = None if season is None else [season]
        feature_rows = drill_feature_rows(drill_name, self.data_root, draft_years=draft_years)
        outcome_rows = summarize_player_play(self.data_root, seasons=seasons)
        combine_rows = load_combine_results(self.data_root, columns=["nfl_id", "forty"], draft_years=draft_years)
        players = load_players(
            self.data_root,
            columns=["nfl_id", "display_name", "nfl_position", "college_name", "draft_year"],
            draft_years=draft_years,
        )
        joined = join_feature_rows(feature_rows, outcome_rows, combine_rows)
        rows = []
        for row in joined:
            player = players.get(row["nfl_id"], {})
            rows.append({
                **row,
                "display_name": player.get("display_name", row["nfl_id"]),
                "position": player.get("nfl_position"),
                "college": player.get("college_name"),
                "draft_year": player.get("draft_year"),
            })
        descending = outcome_name == "mean_separation_at_pass_forward"
        rows.sort(key=lambda row: (row.get(outcome_name) is None, row.get(outcome_name) or 0), reverse=descending)
        report = first_link_report(joined, feature_name, outcome_name)
        return {
            "report": report,
            "feature": {"id": feature_name, **FEATURE_OPTIONS[feature_name]},
            "outcome": {"id": outcome_name, **OUTCOME_OPTIONS[outcome_name]},
            "drill": drill_name,
            "filters": {"draft_year": draft_year, "season": season},
            "rows": rows[:MAX_TABLE_ROWS],
            "row_count": len(rows),
            "table_truncated": len(rows) > MAX_TABLE_ROWS,
            "evidence_note": "Exploratory correlation only. Use position, opportunity count, and missing-data checks before any claim.",
        }

    def _available_drills(self):
        if self._drill_names is None:
            rows = iterate_combine_tracking_rows(self.data_root, columns=["drill_name"])
            self._drill_names = sorted({row["drill_name"] for row in rows if row.get("drill_name")})
        return self._drill_names

    def _available_draft_years(self):
        players = load_players(self.data_root, columns=["draft_year"])
        return sorted({int(row["draft_year"]) for row in players.values() if row.get("draft_year") is not None})

    def _require_ready(self):
        status = self.status()
        if not status["ready"]:
            missing = ", ".join(status["missing_files"])
            raise ExperimentDataMissing(f"The data root {self.data_root} is missing required files: {missing}.")

    @staticmethod
    def _optional_int(value, name):
        if value in (None, ""):
            return None
        try:
            return int(value)
        except (TypeError, ValueError) as error:
            raise ExperimentError(f"{name} must be an integer.") from error
