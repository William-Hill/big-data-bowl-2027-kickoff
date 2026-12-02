"""Tests for Makefile quickstart stage ordering."""
import shutil
import subprocess
from pathlib import Path

import pytest


@pytest.mark.skipif(shutil.which("make") is None, reason="make is not installed")
def test_quickstart_serializes_stages_under_parallel_make():
    repo_root = Path(__file__).resolve().parents[1]
    result = subprocess.run(
        ["make", "-n", "-j4", "quickstart"],
        cwd=repo_root,
        capture_output=True,
        text=True,
        check=True,
    )
    lines = [line.strip() for line in result.stdout.splitlines() if line.strip()]
    stages = ["setup", "fixture", "check", "doctor", "test"]
    indices = [next(i for i, line in enumerate(lines) if line.endswith(f" {stage}")) for stage in stages]
    assert indices == sorted(indices)
