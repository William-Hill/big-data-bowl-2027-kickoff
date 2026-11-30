.PHONY: setup fixture check test lint

setup:
	python3 -m venv .venv
	.venv/bin/python -m pip install --upgrade pip
	.venv/bin/python -m pip install -e '.[dev]'

fixture:
	.venv/bin/python scripts/write_fixture_data.py --data-root data/fixture

check:
	.venv/bin/python scripts/check_data.py --data-root data/fixture --joins

test:
	.venv/bin/python -m pytest

lint:
	.venv/bin/python -m ruff check src tests scripts
