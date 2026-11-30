"""Test fixtures."""
import pytest

from bdb2027.fixtures import write_fixture_root


@pytest.fixture
def bdb2027_data_root(tmp_path):
    """Return a temporary data root with the nine synthetic files."""
    return write_fixture_root(tmp_path / "bdb2027-root")
