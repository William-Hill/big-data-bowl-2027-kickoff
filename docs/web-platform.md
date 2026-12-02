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
.venv/bin/python -m pip install -e '.[dev,data,analysis,web]'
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
