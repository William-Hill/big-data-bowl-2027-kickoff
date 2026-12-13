# Experiment Bench web platform

The Experiment Bench is a small FastAPI app. It helps attendees compare one Combine movement feature with one playing outcome.

The app has two parts:

1. `bdb2027.web.service` runs the experiment and returns plain data.
2. `bdb2027.web.app` translates HTTP requests into service calls.

The static interface uses HTML, CSS, and JavaScript. It has no build step.

## Run locally

```sh
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -e '.[dev,data,analysis,research,web]'
.venv/bin/python scripts/write_fixture_data.py --data-root data/fixture
BDB2027_DATA_ROOT=data/fixture .venv/bin/uvicorn bdb2027.web.app:app --reload
```

Open `http://localhost:8000`.

## API

| Route | Purpose |
|---|---|
| `GET /api/status` | Report data availability |
| `GET /api/options` | List drills, features, outcomes, and filters |
| `GET /api/experiment` | Run one first-link experiment |
| `GET /api/study/plan` | Read the fixed exploratory workshop plan |
| `POST /api/study/run` | Execute the checked same-player comparison |
| `GET /workshop` | Show the workshop deck with results from the study |
| `GET /api/study/video` | Stream the locally recorded demo, if present |
| `GET /api/athleticism/plan` | Read the fixed vertical-jump plan |
| `POST /api/athleticism/fixture` | Check known answers and a duplicate failure |
| `POST /api/athleticism/prepare` | Check source data and save a new cohort |
| `POST /api/athleticism/run/{run_id}` | Compare models on that cohort |
| `GET /api/athleticism/report/{run_id}` | Download the evidence for the current dataset |
| `GET /api/athleticism/video/{kind}` | Stream the local full or teaser video |

Example:

```sh
curl 'http://localhost:8000/api/experiment?drill=PASS_RUSH_DRILL&feature=mean_speed_gain_after_turn&outcome=mean_player_get_off'
```

## Data modes

The app uses synthetic fixture data when `BDB2027_DATA_ROOT` points to `data/fixture`. The fixture is safe for public deployment.

Use a volume for competition data. Do not commit or publish the competition CSV files.

## Docker

```sh
docker compose up --build
```

Open `http://localhost:8000`.

## Render deployment

The `render.yaml` file describes a Docker web service. Connect the repo in Render. Render uses the Dockerfile and checks `/api/status`.

The default deployment uses fixture data. Attach a private disk or a data service for licensed competition data. Do not put the CSV files in the image.

## Reading partial correlation beyond the 40

`first_link_report` includes `feature_given_forty`: the exploratory partial correlation between the movement feature and the playing outcome after linearly controlling for the 40-yard dash (`forty`), along with its 95% Fisher-z confidence interval and complete-case sample size `n`.

- **Football caveat:** Controlling for the 40-yard dash removes linear straight-line speed, not role, alignment, scheme, or coaching. A non-zero partial `r` can still reflect which positions or archetypes run a drill or earn snaps.
- **Data caveat:** Partial correlation uses only players with non-missing feature, outcome, and 40-yard dash values (`n` can shrink compared with raw `r`, and players who skip the 40 are excluded). With small `n`, the 95% interval is wide and estimates are unstable.

## Teaching use

Use this sequence in the workshop:

1. Run the default experiment.
2. Inspect the sample size before the correlation.
3. Inspect player rows with zero plays.
4. Change the drill.
5. Change the feature.
6. Compare the movement feature with the forty-yard dash baseline.
7. Ask what evidence would falsify the claim.

The interface is an experiment bench. It is not a final competition model.

The `/athleticism.html` page adds a fixed six-stage experiment.
It compares draft position with draft position plus vertical jump.
See `athleticism-demo.md` for the full process and recording commands.

## Reproducible workshop example

The `/study.html` page uses `docs/workshop-analysis-plan.json`.
It compares forty-only and forty-plus-turn-speed models on the same receivers.
The CLI and the page call `bdb2027.study_runner.run_study`.

```sh
.venv/bin/python -m pytest tests/test_workshop_study.py -q
BDB2027_DATA_ROOT=/absolute/path/to/accepted-competition-data \
  .venv/bin/uvicorn bdb2027.web.app:app --host 127.0.0.1 --port 8003
```

Open `http://127.0.0.1:8003/study.html` for the experiment.
Open `http://127.0.0.1:8003/workshop` for the deck.
The deck loads computed results from the local study endpoint.
It requires the server; the recorded video supplies a local fallback for the demonstration.

Each run saves its plan, input hashes, source hashes, cohort, diagnostics, and report under `outputs/workshop/<run_id>/`.
These files stay outside git.
The cache key includes the plan, data, Python version, source files, and git revision.
Restart the server after a Python source change; a stale process refuses a new study.

The regular starter fixture supports the original exploration Bench.
The checked receiver study also requires `route_ran`; an incomplete schema fails explicitly.
Its tests create a complete synthetic receiver cohort with known answers.

Use competition data only after accepting the Kaggle rules.
Keep this server on loopback for local presentations.
This app has no authentication for remote access.
Do not add real data, recordings, or player-level reports to a public deployment.

## Record the example

The recorder requires Google Chrome, FFmpeg, and its locked Playwright dependency.

```sh
npm ci --prefix scripts/video
node scripts/video/record.mjs
```

It checks the rendered result and the downloaded report before it saves `outputs/workshop/demo.mp4`.
The recording must be at most 30 seconds.
Its receipt records the run ID, duration, and video hash.
The recording uses a cached run and shows that status on screen.
