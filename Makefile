.PHONY: setup fixture check doctor test lint quickstart bench data

setup:
	python3 -m venv .venv
	.venv/bin/python -m pip install --upgrade pip
	.venv/bin/python -m pip install -e '.[dev,data,analysis,web]'

fixture:
	.venv/bin/python scripts/write_fixture_data.py --data-root data/fixture

check:
	.venv/bin/python scripts/check_data.py --data-root data/fixture --joins

doctor:
	@if [ -f scripts/doctor.py ]; then .venv/bin/python scripts/doctor.py --data-root data/fixture; else echo "doctor preflight not installed yet (see issue #2)"; fi

test:
	.venv/bin/python -m pytest

lint:
	.venv/bin/python -m ruff check src tests scripts

quickstart:
	$(MAKE) setup
	$(MAKE) fixture
	$(MAKE) check
	$(MAKE) doctor
	$(MAKE) test

bench: fixture
	BDB2027_DATA_ROOT=data/fixture .venv/bin/uvicorn bdb2027.web.app:app --reload --port 8000

data:
	.venv/bin/python scripts/download_data.py
	.venv/bin/python scripts/check_data.py --joins
