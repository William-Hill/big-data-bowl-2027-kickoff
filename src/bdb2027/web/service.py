"""Experiment service behind the web interface.

The service is the deep module. The FastAPI adapter only translates HTTP into
these method calls. Tests can exercise this module without a browser or server.
"""
import csv
import io
import json
import subprocess
from datetime import UTC, datetime
from pathlib import Path

from bdb2027.config import data_root as configured_data_root
from bdb2027.features import feature_metadata, feature_options, get_feature
from bdb2027.files import COMBINE_TRACKING_RELATIVE_PATH, GAMES_RELATIVE_PATH, PLAYERS_RELATIVE_PATH
from bdb2027.first_link import drill_feature_rows, first_link_report, join_feature_rows, summarize_player_play
from bdb2027.io import data_file_path
from bdb2027.tables import load_combine_results, load_players
from bdb2027.tracking import iterate_combine_tracking_rows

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
DEFAULT_LOG_PATH = Path("outputs/experiments.jsonl")
SEASONS = (2023, 2024, 2025)
MAX_TABLE_ROWS = 200


class ExperimentError(ValueError):
    """Raise a caller-correctable experiment error."""


class ExperimentDataMissing(ExperimentError):
    """Raise when the selected data root lacks the required files."""


class ExperimentService:
    """Run cached first-link experiments against one Big Data Bowl data root."""

    def __init__(self, data_root_directory=None, log_path=None):
        self.data_root = Path(configured_data_root(data_root_directory))
        self.log_path = DEFAULT_LOG_PATH if log_path is None else Path(log_path)
        self._drill_names = None
        self._experiment_cache = {}
        self._full_rows_cache = {}
        self._git_sha_cache = None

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
            "features": feature_options(),
            "outcomes": [{"id": key, **value} for key, value in OUTCOME_OPTIONS.items()],
            "seasons": list(SEASONS),
            "draft_years": self._available_draft_years(),
        }

    def run(self, drill_name=DEFAULT_DRILL, feature_name="mean_speed_gain_after_turn", outcome_name="mean_player_get_off",
            draft_year=None, season=None, *, record_log=True):
        """Run one experiment and return report metadata plus joined player rows."""
        self._require_ready()
        if get_feature(feature_name) is None:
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
        result = self._experiment_cache[key]
        if record_log:
            self._append_log(result)
        return result

    def recent_experiments(self, limit=50):
        """Return recent logged experiment runs, newest first."""
        if not self.log_path.is_file():
            return []
        entries = []
        for line in self.log_path.read_text(encoding="utf-8").splitlines():
            stripped = line.strip()
            if not stripped:
                continue
            try:
                entries.append(json.loads(stripped))
            except json.JSONDecodeError:
                continue
        entries.reverse()
        return entries[:limit]

    def export_csv(self, drill_name=DEFAULT_DRILL, feature_name="mean_speed_gain_after_turn",
                   outcome_name="mean_player_get_off", draft_year=None, season=None):
        """Return all joined player rows of one experiment as CSV text (not capped to display rows)."""
        result = self.run(drill_name, feature_name, outcome_name, draft_year, season, record_log=False)
        key = (
            result["drill"],
            result["feature"]["id"],
            result["outcome"]["id"],
            result["filters"]["draft_year"],
            result["filters"]["season"],
        )
        rows = self._full_rows_cache.get(key, result["rows"])
        buffer = io.StringIO()
        fieldnames = list(rows[0].keys()) if rows else []
        writer = csv.DictWriter(buffer, fieldnames=fieldnames)
        if fieldnames:
            writer.writeheader()
            writer.writerows(rows)
        return buffer.getvalue()

    def _append_log(self, result):
        """Append one JSONL record for an experiment run."""
        report = result["report"]
        entry = {
            "timestamp": datetime.now(UTC).isoformat(),
            "git_sha": self._git_sha(),
            "data_mode": self.status()["mode"],
            "parameters": {
                "drill": result["drill"],
                "feature": result["feature"]["id"],
                "outcome": result["outcome"]["id"],
                "draft_year": result["filters"]["draft_year"],
                "season": result["filters"]["season"],
            },
            "n": report["feature"]["rows"],
            "players": report["players"],
            "r": report["feature"]["correlation"],
            "interval_95": report["feature"]["interval_95"],
            "forty_baseline": report["forty_baseline"],
        }
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        with self.log_path.open("a", encoding="utf-8") as log_file:
            log_file.write(json.dumps(entry, sort_keys=True) + "\n")

    def _git_sha(self):
        if self._git_sha_cache is None:
            try:
                completed = subprocess.run(
                    ["git", "rev-parse", "--short", "HEAD"],
                    capture_output=True,
                    text=True,
                    check=False,
                )
            except OSError:
                self._git_sha_cache = "unknown"
            else:
                self._git_sha_cache = completed.stdout.strip() if completed.returncode == 0 and completed.stdout.strip() else "unknown"
        return self._git_sha_cache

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
        key = (drill_name, feature_name, outcome_name, draft_year, season)
        self._full_rows_cache[key] = rows
        report = first_link_report(joined, feature_name, outcome_name)
        return {
            "report": report,
            "feature": feature_metadata(feature_name),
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
