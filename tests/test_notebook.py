"""Tests verifying the starter notebook runs cleanly on fixture data and uses the registries."""
import json
from pathlib import Path

NOTEBOOK_PATH = Path(__file__).resolve().parents[1] / "notebooks" / "big_data_bowl_2027_starter.ipynb"


def _code_cells():
    notebook = json.loads(NOTEBOOK_PATH.read_text(encoding="utf-8"))
    return [cell for cell in notebook["cells"] if cell.get("cell_type") == "code"]


def test_starter_notebook_outputs_are_stripped_and_uses_registries():
    cells = _code_cells()
    assert cells
    combined_source = "\n".join("".join(cell.get("source", [])) for cell in cells)
    assert "from bdb2027.features import feature_options" in combined_source
    assert "from bdb2027.outcomes import outcome_options" in combined_source
    for cell in cells:
        assert cell.get("outputs") == []
        assert cell.get("execution_count") is None


def test_starter_notebook_executes_top_to_bottom_on_fixture(bdb2027_data_root, monkeypatch):
    monkeypatch.setenv("BDB2027_DATA_ROOT", str(bdb2027_data_root))
    monkeypatch.setenv("MPLBACKEND", "Agg")
    namespace = {}
    for index, cell in enumerate(_code_cells(), start=1):
        source = "".join(cell.get("source", []))
        exec(compile(source, f"{NOTEBOOK_PATH.name}#cell-{index}", "exec"), namespace)
    assert "report" in namespace
    assert namespace["report"]["players"] > 0
    assert "Exploratory" in namespace["report"]["warning"]
