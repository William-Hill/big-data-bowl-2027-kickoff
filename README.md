# Big Data Bowl 2027 kickoff starter

[![CI](https://github.com/William-Hill/big-data-bowl-2027-kickoff/actions/workflows/ci.yml/badge.svg)](https://github.com/William-Hill/big-data-bowl-2027-kickoff/actions/workflows/ci.yml)

A clone-ready starter for the RenderATL × Cognition workshop. The repo helps each attendee inspect the competition data, measure one Combine drill, build one exploratory link, and start a public notebook.

The competition data is not in this repo. The license is CC BY-NC 4.0. Each attendee must accept the Kaggle rules and download the data.

## What the repo gives you

- Streaming CSV loaders for the nine competition files.
- A safe Kaggle download script.
- Synthetic fixture files for tests and development.
- Generic drill phase measurements at 10 Hz.
- A first exploratory link script.
- A notebook skeleton and a writeup outline.
- A FastAPI Experiment Bench for interactive hypothesis checks.
- Agent instructions for Devin Cloud sessions.

## Before the workshop

1. Create a Kaggle account.
2. Join the `nfl-big-data-bowl-2027` competition.
3. Create a Kaggle API token.
4. Install Python 3.12 or newer.
5. Clone this repo.

## Quickstart

From a fresh clone, run:

```sh
git clone https://github.com/William-Hill/big-data-bowl-2027-kickoff.git
cd big-data-bowl-2027-kickoff
make quickstart && make bench
```

Open `http://localhost:8000` to explore the Experiment Bench on synthetic fixture data. Once your Kaggle credentials are in `.env`, run `make data` to download and verify the competition files.

## Setup

Clone:

```sh
git clone https://github.com/William-Hill/big-data-bowl-2027-kickoff.git
```


Run these commands from the repo root:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -e '.[dev,data,analysis,research,web,cache]'
cp .env.example .env
```

Edit `.env`. Set `KAGGLE_API_TOKEN`, or set `KAGGLE_USERNAME` and `KAGGLE_KEY`. Keep the default `BDB2027_DATA_ROOT=data` when the data must live inside this repo.

## Download and check the data

```sh
.venv/bin/python scripts/download_data.py
.venv/bin/python scripts/check_data.py --joins
```

The download needs about 2.2 GiB of disk space. The check writes `docs/data-map.md`.

## Test with synthetic data

The fixture files are fictional. They copy the file layout, not the real measurements.

```sh
.venv/bin/python scripts/write_fixture_data.py --data-root data/fixture
.venv/bin/python scripts/check_data.py --data-root data/fixture --joins
.venv/bin/python scripts/doctor.py --data-root data/fixture
.venv/bin/python -m pytest
```

## Run the Experiment Bench

```sh
.venv/bin/python scripts/write_fixture_data.py --data-root data/fixture
BDB2027_DATA_ROOT=data/fixture .venv/bin/uvicorn bdb2027.web.app:app --reload
```

Open `http://localhost:8000`. The app uses fixture data by default. Read `docs/web-platform.md` for the API, Docker path, Render deployment path, and teaching sequence.

## Run experiments from the CLI

```sh
.venv/bin/bdb2027 options --data-root data/fixture
.venv/bin/bdb2027 experiment --data-root data/fixture --drill PASS_RUSH_DRILL --feature mean_speed_gain_after_turn --outcome mean_player_get_off --position-group DL
```

Add `--json` to print machine-readable output.

## Teaching files

- `MISSION.md`, `RESOURCES.md`, `lessons/`, and `learning-records/` use the workshop teaching format.
- `docs/architecture.md` maps the deep modules and seams.
- `docs/devin-workflows.md` covers current Devin Cloud sessions, Bots, Memory, MCP, and Local Hands.
- `docs/renderatl-university-content.json` is a draft content record for RenderATL University.

## Workshop path

### Lab 1: Map the data

Run the download and schema checks. Read `docs/data-map.md`. Ask Devin to explain the joins between the nine files.

### Lab 2: Split one drill into phases

Choose one exact `drill_name` from `combine_tracking.csv`. Match the drill to the position and outcome. Then run:

```sh
.venv/bin/python scripts/first_link.py PASS_RUSH_DRILL --outcome mean_player_get_off
```

The command writes `outputs/first-link.csv`. Inspect the phase logic in `src/bdb2027/drill_phases.py`. Plot one attempt before you trust the feature.

### Lab 3: Build the first link

Change `--feature`, `--outcome`, or the outcome definitions in `src/bdb2027/first_link.py`. Report the sample size. Compare the movement feature with the negated forty-yard dash baseline.

### Lab 4: Start the competition notebook

Open `notebooks/big_data_bowl_2027_starter.ipynb`. Move the useful parts into a public Kaggle notebook. Follow `docs/writeup-outline.md`. Keep the writeup under 2,000 words and under 10 tables or figures.

## Rules that matter

- Teams can have up to five people.
- Each team can make one submission.
- Entries must use the tracking data.
- The public notebook and writeup are required.
- Do not commit competition CSV files.
- Do not put Kaggle credentials in git.
- Treat every workshop result as exploratory.

## Repo layout

| Path | Purpose |
|---|---|
| `src/bdb2027/files.py` | Safe streaming CSV row access |
| `src/bdb2027/tables.py` | Loaders for the smaller tables |
| `src/bdb2027/tracking.py` | Loaders for Combine and game tracking |
| `src/bdb2027/drill_phases.py` | Generic drill phase measurements |
| `src/bdb2027/first_link.py` | Exploratory feature-to-outcome link |
| `scripts/download_data.py` | Kaggle download and extraction |
| `scripts/check_data.py` | Schema checks and data map |
| `scripts/first_link.py` | First-link command |
| `src/bdb2027/web/` | FastAPI service, adapter, and static interface |
| `tests/` | Tests on synthetic fixture files |
| `docs/web-platform.md` | Web platform run and deployment guide |
| `docs/workshop-plan.md` | Facilitator plan |
| `docs/writeup-outline.md` | Competition writeup skeleton |

## License

The starter code uses the MIT license. The competition data has its own license and rules.
