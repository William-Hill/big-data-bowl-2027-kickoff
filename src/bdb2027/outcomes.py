"""Registry of player_play outcomes and NFL position groups."""
import math
from collections.abc import Callable

POSITION_GROUPS = ("WR", "TE", "DB", "OL", "DL")

POSITION_TO_GROUP = {
    "WR": "WR",
    "TE": "TE",
    "CB": "DB",
    "S": "DB",
    "FS": "DB",
    "SS": "DB",
    "DB": "DB",
    "OT": "OL",
    "T": "OL",
    "OG": "OL",
    "G": "OL",
    "C": "OL",
    "OL": "OL",
    "DE": "DL",
    "DT": "DL",
    "NT": "DL",
    "EDGE": "DL",
    "OLB": "DL",
    "DL": "DL",
}

_OUTCOME_REGISTRY: dict[str, dict] = {}


def _float_or_none(value):
    if value is None:
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


def position_group_for(nfl_position: str | None) -> str | None:
    """Map an NFL position abbreviation to one of the five competition position groups."""
    if not nfl_position:
        return None
    return POSITION_TO_GROUP.get(str(nfl_position).strip().upper())


def register_outcome(
    outcome_id: str,
    *,
    label: str,
    unit: str,
    description: str,
    position_groups: tuple[str, ...],
    count_column: str,
    higher_is_better: bool = True,
    football_caveat: str = "",
    data_caveat: str = "",
    required_columns: tuple[str, ...] = (),
    extract: Callable[[dict], float | None] | None = None,
):
    """Register one player_play outcome. Works as a direct call or decorator."""
    groups = tuple(position_groups)
    invalid = [group for group in groups if group not in POSITION_GROUPS]
    if invalid:
        raise ValueError(f"Unknown position group(s) for {outcome_id!r}: {', '.join(invalid)}.")

    def _attach(func):
        if not callable(func):
            raise TypeError(f"Outcome {outcome_id!r} requires a callable extract function.")
        _OUTCOME_REGISTRY[outcome_id] = {
            "label": label,
            "unit": unit,
            "description": description,
            "position_groups": groups,
            "count_column": count_column,
            "higher_is_better": higher_is_better,
            "football_caveat": football_caveat,
            "data_caveat": data_caveat,
            "required_columns": tuple(required_columns),
            "extract": func,
        }
        return func

    if extract is not None:
        return _attach(extract)
    return _attach


def unregister_outcome(outcome_id: str):
    """Remove an outcome from the registry if present."""
    _OUTCOME_REGISTRY.pop(outcome_id, None)


def outcome_registry() -> dict[str, dict]:
    """Return a shallow copy of all registered outcomes."""
    return dict(_OUTCOME_REGISTRY)


def get_outcome(outcome_id: str) -> dict | None:
    """Return one registered outcome spec, or None if not registered."""
    return _OUTCOME_REGISTRY.get(outcome_id)


def outcome_metadata(outcome_id: str) -> dict | None:
    """Return public metadata (without extract callable) for one outcome."""
    spec = _OUTCOME_REGISTRY.get(outcome_id)
    if spec is None:
        return None
    return {
        "id": outcome_id,
        "label": spec["label"],
        "unit": spec["unit"],
        "description": spec["description"],
        "position_groups": list(spec["position_groups"]),
        "count_column": spec["count_column"],
        "higher_is_better": spec["higher_is_better"],
        "football_caveat": spec["football_caveat"],
        "data_caveat": spec["data_caveat"],
    }


def outcome_options(position_group: str | None = None) -> list[dict]:
    """Return public metadata dicts for all outcomes compatible with position_group."""
    if position_group is not None and position_group not in POSITION_GROUPS:
        raise ValueError(f"Unknown position_group {position_group!r}. Expected one of {POSITION_GROUPS}.")
    options = []
    for outcome_id, spec in _OUTCOME_REGISTRY.items():
        if position_group is None or position_group in spec["position_groups"]:
            options.append(outcome_metadata(outcome_id))
    return options


def outcome_required_columns() -> tuple[str, ...]:
    """Return the union of extra player_play columns declared by registered outcomes."""
    columns = []
    for spec in _OUTCOME_REGISTRY.values():
        for col in spec.get("required_columns", ()):
            if col not in columns:
                columns.append(col)
    return tuple(columns)


def _extract_pass_rush_get_off(row):
    if row.get("team_abbr") != row.get("possession_team") and row.get("pass_result") is not None:
        return _float_or_none(row.get("player_get_off"))
    return None


def _extract_route_separation(row):
    if row.get("team_abbr") == row.get("possession_team"):
        return _float_or_none(row.get("separation_at_pass_forward"))
    return None


def _extract_coverage_separation_allowed(row):
    if row.get("team_abbr") != row.get("possession_team"):
        return _float_or_none(row.get("separation_at_pass_forward"))
    return None


def _extract_pass_block_get_off(row):
    if row.get("team_abbr") == row.get("possession_team") and row.get("pass_result") is not None:
        return _float_or_none(row.get("player_get_off"))
    return None


register_outcome(
    "mean_player_get_off",
    label="Pass-rush get-off",
    unit="seconds",
    description="Mean get-off on regular-season pass-rush rows. Lower is faster.",
    position_groups=("DL",),
    count_column="pass_rush_rows",
    higher_is_better=False,
    football_caveat="Get-off varies by alignment (interior DT vs wide-9 EDGE), stunt call, and snap-count anticipation.",
    data_caveat="Opportunity counts differ widely between rotational linemen and full-time starters; small row counts add noise.",
    extract=_extract_pass_rush_get_off,
)
register_outcome(
    "mean_separation_at_pass_forward",
    label="Separation at pass forward",
    unit="yards",
    description="Mean separation for route runners when the pass goes forward.",
    position_groups=("WR", "TE"),
    count_column="route_rows",
    higher_is_better=True,
    football_caveat="Separation depends heavily on route depth, coverage shell (man vs zone), and play design.",
    data_caveat="Only plays with a recorded pass-forward timestamp and non-null separation enter the mean.",
    extract=_extract_route_separation,
)
register_outcome(
    "mean_coverage_separation_allowed",
    label="Coverage separation allowed",
    unit="yards",
    description="Mean separation recorded on defensive coverage rows. Lower is tighter coverage.",
    position_groups=("DB",),
    count_column="coverage_rows",
    higher_is_better=False,
    football_caveat="Off-coverage and zone assignments intentionally concede cushion compared with press man.",
    data_caveat="Coverage rows mix targeted and non-targeted snaps and may be sparse for backup defensive backs.",
    extract=_extract_coverage_separation_allowed,
)
register_outcome(
    "mean_pass_block_get_off",
    label="Pass-block get-off",
    unit="seconds",
    description="Mean get-off on regular-season offensive pass-protection rows. Lower is faster.",
    position_groups=("OL",),
    count_column="pass_block_rows",
    higher_is_better=False,
    football_caveat="Pass-set timing differs between vertical sets at tackle and interior slide protection.",
    data_caveat="Players with few qualifying pass-protection rows have noisier means.",
    extract=_extract_pass_block_get_off,
)
