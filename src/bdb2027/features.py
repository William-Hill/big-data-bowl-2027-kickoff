"""Registry of Combine drill movement features.

Register a drill feature once here (or via @register_feature) and it becomes
available across drill summaries, the Experiment Bench API, CLI scripts, and
notebooks.
"""
from collections.abc import Callable

_FEATURE_REGISTRY: dict[str, dict] = {}
_BUILTINS_LOADED = False


def _ensure_builtins():
    """Import built-in drill phase features on first registry access."""
    global _BUILTINS_LOADED
    if not _BUILTINS_LOADED:
        _BUILTINS_LOADED = True
        import bdb2027.drill_phases  # noqa: F401


def register_feature(
    feature_id: str,
    *,
    label: str,
    unit: str,
    description: str,
    compute: Callable[[list[dict], dict], float | None] | None = None,
    required_columns: tuple[str, ...] = (),
):
    """Register one drill feature by id. Works as a direct call or decorator."""
    def _attach(func):
        if not callable(func):
            raise TypeError(f"Feature {feature_id!r} requires a callable compute function.")
        _FEATURE_REGISTRY[feature_id] = {
            "label": label,
            "unit": unit,
            "description": description,
            "compute": func,
            "required_columns": tuple(required_columns),
        }
        return func

    if compute is not None:
        return _attach(compute)
    return _attach


def unregister_feature(feature_id: str):
    """Remove a feature from the registry if present."""
    _FEATURE_REGISTRY.pop(feature_id, None)


def feature_registry() -> dict[str, dict]:
    """Return a shallow copy of all registered features."""
    _ensure_builtins()
    return dict(_FEATURE_REGISTRY)


def get_feature(feature_id: str) -> dict | None:
    """Return one registered feature spec, or None if not registered."""
    _ensure_builtins()
    return _FEATURE_REGISTRY.get(feature_id)


def feature_metadata(feature_id: str) -> dict | None:
    """Return public metadata (without the compute callable) for one feature."""
    spec = get_feature(feature_id)
    if spec is None:
        return None
    return {
        "id": feature_id,
        "label": spec["label"],
        "unit": spec["unit"],
        "description": spec["description"],
    }


def feature_options() -> list[dict]:
    """Return public metadata dicts for all registered features."""
    _ensure_builtins()
    return [feature_metadata(feature_id) for feature_id in _FEATURE_REGISTRY]


def feature_required_columns() -> tuple[str, ...]:
    """Return the union of extra combine_tracking columns declared by registered features."""
    _ensure_builtins()
    columns = []
    for spec in _FEATURE_REGISTRY.values():
        for col in spec.get("required_columns", ()):
            if col not in columns:
                columns.append(col)
    return tuple(columns)


def compute_attempt_features(frames: list[dict], summary: dict) -> dict[str, float | None]:
    """Compute every registered feature for one attempt."""
    _ensure_builtins()
    values = {}
    is_valid = bool(summary.get("valid"))
    for feature_id, spec in _FEATURE_REGISTRY.items():
        values[feature_id] = spec["compute"](frames, summary) if is_valid else None
    return values
