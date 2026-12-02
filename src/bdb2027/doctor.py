"""Preflight environment and data checks for the Big Data Bowl 2027 starter."""
import os
import shlex
import shutil
import sys
from importlib.util import find_spec
from pathlib import Path

from bdb2027.config import data_root as default_data_root
from bdb2027.config import load_dotenv
from bdb2027.data_map import RELATIVE_PATHS, REQUIRED_COLUMNS, inspect_file

MINIMUM_PYTHON = (3, 12)
MINIMUM_FREE_GIB = 2.5
GIB_BYTES = 1024 ** 3

EXTRA_MODULES = {
    "dev": ("httpx2", "pytest", "ruff"),
    "data": ("kaggle",),
    "analysis": ("pandas", "matplotlib"),
    "web": ("fastapi", "uvicorn"),
}

KAGGLE_API_TOKEN_VARIABLE = "KAGGLE_API_TOKEN"
KAGGLE_USERNAME_VARIABLE = "KAGGLE_USERNAME"
KAGGLE_KEY_VARIABLE = "KAGGLE_KEY"


def detect_mode(root):
    """Return 'fixture' when pointing at a fixture root, otherwise 'real'."""
    path = Path(root).resolve()
    return "fixture" if "fixture" in path.parts else "real"


def _existing_ancestor(path):
    """Return the nearest existing directory for disk usage checks."""
    current = Path(path).resolve()
    while not current.exists() and current != current.parent:
        current = current.parent
    return current


def _check_python(python_version):
    version = tuple(python_version[:3])
    ok = version >= MINIMUM_PYTHON
    version_text = ".".join(str(part) for part in version)
    return {
        "name": "python_version",
        "ok": ok,
        "required": True,
        "detail": f"Python {version_text} (requires >= {MINIMUM_PYTHON[0]}.{MINIMUM_PYTHON[1]})",
        "fix": None if ok else "python3.12 -m venv .venv && .venv/bin/python -m pip install -e '.[dev,data,analysis,web]'",
    }


def _check_extras(has_module):
    missing_extras = []
    for extra, modules in EXTRA_MODULES.items():
        if any(not has_module(module) for module in modules):
            missing_extras.append(extra)
    ok = not missing_extras
    detail = "all extras installed (dev, data, analysis, web)" if ok else f"missing extras: {', '.join(missing_extras)}"
    return {
        "name": "installed_extras",
        "ok": ok,
        "required": True,
        "detail": detail,
        "fix": None if ok else ".venv/bin/python -m pip install -e '.[dev,data,analysis,web]'",
    }


def _check_kaggle_credentials(env, mode):
    has_token = bool(env.get(KAGGLE_API_TOKEN_VARIABLE))
    has_pair = bool(env.get(KAGGLE_USERNAME_VARIABLE) and env.get(KAGGLE_KEY_VARIABLE))
    ok = has_token or has_pair
    if has_token:
        detail = f"{KAGGLE_API_TOKEN_VARIABLE} is set"
    elif has_pair:
        detail = f"{KAGGLE_USERNAME_VARIABLE} and {KAGGLE_KEY_VARIABLE} are set"
    else:
        detail = "Kaggle credentials not set"
    return {
        "name": "kaggle_credentials",
        "ok": ok,
        "required": mode == "real",
        "detail": detail,
        "fix": None if ok else "cp .env.example .env  # then set KAGGLE_API_TOKEN or KAGGLE_USERNAME and KAGGLE_KEY",
    }


def _check_disk_space(root, free_bytes):
    available = shutil.disk_usage(_existing_ancestor(root)).free if free_bytes is None else free_bytes
    available_gib = available / GIB_BYTES
    ok = available_gib >= MINIMUM_FREE_GIB
    return {
        "name": "disk_space",
        "ok": ok,
        "required": True,
        "detail": f"{available_gib:.2f} GiB free (requires >= {MINIMUM_FREE_GIB:.1f} GiB)",
        "fix": None if ok else "Free at least 2.5 GiB of disk space before downloading competition files",
    }


def _data_fix_command(root, mode):
    quoted = shlex.quote(str(root))
    if mode == "fixture":
        return f".venv/bin/python scripts/write_fixture_data.py --data-root {quoted}"
    return f".venv/bin/python scripts/download_data.py --data-root {quoted}"


def _safe_inspect_competition_files(root):
    rows = []
    for relative_path in RELATIVE_PATHS:
        try:
            row = inspect_file(relative_path, root)
            row["unreadable"] = False
        except (StopIteration, OSError, UnicodeDecodeError):
            path = Path(root) / relative_path
            try:
                exists = path.is_file()
                size_bytes = path.stat().st_size if exists else None
            except OSError:
                exists = False
                size_bytes = None
            row = {
                "relative_path": relative_path,
                "exists": exists,
                "size_bytes": size_bytes,
                "columns": [],
                "missing_columns": sorted(REQUIRED_COLUMNS.get(relative_path, set())),
                "unreadable": True,
            }
        rows.append(row)
    return rows


def _check_competition_files(inspection_rows, root, mode):
    missing = [row["relative_path"] for row in inspection_rows if not row["exists"]]
    present_count = len(inspection_rows) - len(missing)
    ok = not missing
    detail = f"{present_count}/{len(inspection_rows)} competition files present"
    if missing:
        detail += f" (missing: {', '.join(missing[:3])}{'...' if len(missing) > 3 else ''})"
    return {
        "name": "competition_files",
        "ok": ok,
        "required": True,
        "detail": detail,
        "fix": None if ok else _data_fix_command(root, mode),
    }


def _check_required_columns(inspection_rows, root, mode):
    checked = [row for row in inspection_rows if row["exists"]]
    unreadable = [row["relative_path"] for row in checked if row.get("unreadable")]
    problems = [(row["relative_path"], row["missing_columns"]) for row in checked if row["missing_columns"]]
    ok = len(checked) == len(REQUIRED_COLUMNS) and not problems and not unreadable
    if unreadable:
        detail = f"unreadable or empty CSV header in {len(unreadable)} file(s): {', '.join(unreadable[:2])}"
    elif problems:
        summary = "; ".join(f"{path}: {', '.join(cols)}" for path, cols in problems[:2])
        detail = f"missing required columns in {len(problems)} file(s): {summary}"
    elif len(checked) < len(REQUIRED_COLUMNS):
        detail = f"checked {len(checked)}/{len(REQUIRED_COLUMNS)} files; missing files prevent full column check"
    else:
        detail = f"all required columns present across {len(checked)} files"
    return {
        "name": "required_columns",
        "ok": ok,
        "required": True,
        "detail": detail,
        "fix": None if ok else _data_fix_command(root, mode),
    }


def run_doctor(data_root_directory=None, *, environ=None, python_version=None, free_bytes=None, has_module=None):
    """Run all preflight checks and return a structured report."""
    if environ is None:
        load_dotenv()
        env = dict(os.environ)
    else:
        env = dict(environ)
    root = default_data_root(data_root_directory)
    mode = detect_mode(root)
    version = sys.version_info if python_version is None else python_version
    module_check = (lambda name: find_spec(name) is not None) if has_module is None else has_module
    inspection_rows = _safe_inspect_competition_files(root)

    checks = [
        _check_python(version),
        _check_extras(module_check),
        _check_kaggle_credentials(env, mode),
        _check_disk_space(root, free_bytes),
        _check_competition_files(inspection_rows, root, mode),
        _check_required_columns(inspection_rows, root, mode),
    ]
    overall_ok = all(check["ok"] for check in checks if check["required"])
    return {
        "mode": mode,
        "data_root": str(root),
        "ok": overall_ok,
        "checks": checks,
    }


def format_doctor_report(report):
    """Render a human-readable summary of doctor checks without secrets."""
    lines = [
        f"Big Data Bowl 2027 doctor (mode: {report['mode']}, data_root: {report['data_root']})",
    ]
    for check in report["checks"]:
        if check["ok"]:
            status = "PASS"
        elif check["required"]:
            status = "FAIL"
        else:
            status = "WARN"
        lines.append(f"[{status}] {check['name']}: {check['detail']}")
        if not check["ok"] and check["fix"]:
            lines.append(f"       Fix: {check['fix']}")
    return "\n".join(lines)
