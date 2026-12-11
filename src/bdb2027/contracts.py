"""Check measurements and keys before a workshop calculation."""
import math


def checked_number(value, label):
    """Return a finite number or None for a missing measurement."""
    if value is None:
        return None
    number = float(value)
    if not math.isfinite(number):
        raise ValueError(f"{label} must be finite or missing.")
    return number


def check_unique_key(key, seen, label):
    """Reject a missing or repeated key, then record it."""
    if any(value is None or value == "" for value in key) or key in seen:
        raise ValueError(f"{label} keys must be present and unique.")
    seen.add(key)
