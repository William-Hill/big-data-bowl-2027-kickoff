"""Configuration helpers for the workshop starter."""
import os
from pathlib import Path

DATA_ROOT_VARIABLE = "BDB2027_DATA_ROOT"
DEFAULT_DATA_ROOT = "data"
DOTENV_FILE = ".env"


def load_dotenv(path=DOTENV_FILE):
    """Load simple KEY=value lines from a dotenv file without replacing existing values."""
    dotenv_path = Path(path)
    if not dotenv_path.is_file():
        return {}
    values = {}
    for line in dotenv_path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, value = stripped.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        values[key] = value
        os.environ.setdefault(key, value)
    return values


def setting(name, default=None):
    """Return an environment setting after loading the repository dotenv file."""
    load_dotenv()
    return os.environ.get(name, default)


def data_root(data_root_directory=None):
    """Return the data root path.

    The root contains raw/bdb2027. The default is the data directory of the current working directory.
    """
    if data_root_directory is not None:
        return Path(data_root_directory)
    return Path(setting(DATA_ROOT_VARIABLE, DEFAULT_DATA_ROOT))
