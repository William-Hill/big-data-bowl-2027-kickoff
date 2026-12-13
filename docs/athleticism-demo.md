# Athleticism beyond draft position

This example uses the complete local workflow.
It tests one conventional Combine measurement against rookie production.
The plan was committed at `badd17a` before its first calculation.
The result is exploratory.

## Run the experiment

1. Install the dependencies.

   ```sh
   .venv/bin/python -m pip install -e '.[dev,web,research]'
   ```

2. Run the synthetic tests.

   ```sh
   .venv/bin/python -m pytest tests/test_athleticism.py -q
   ```

3. Set `BDB2027_DATA_ROOT` to your accepted competition data.
4. Start the local server.

   ```sh
   .venv/bin/uvicorn bdb2027.web.app:app --host 127.0.0.1 --port 8005
   ```

5. Open `http://127.0.0.1:8005/athleticism.html`.
6. Follow the six stages.
7. Download the evidence.

The service has no authentication. Use localhost for competition data.
The synthetic button uses a temporary dataset of 72 fictional players.
The stock Bench fixture lacks the fields for this new outcome.

## What each stage does

| Stage | Actual work | Evidence |
| --- | --- | --- |
| Specify | Read the fixed hypothesis, outcome, baseline, thresholds, and prior exposure. | `docs/athleticism-plan.json` |
| Check synthetic data | Recover a known added signal. Reject an injected duplicate. Check explicit zero-yard events. | Fixture results |
| Build the cohort | Stream the source CSV. Check keys and joins. Select rookie routes. Apply the exclusions. | Cohort, diagnostics, input hashes |
| Compare the models | Predict each class from the other two classes. Calculate paired errors and uncertainty. | Predictions, class results, sensitivity |
| Review the evidence | Apply every acceptance criterion. State the football and data limits. | Decision and limitations |
| Save the record | Download the complete report. Retain the exact source and input hashes. | Local JSON and Markdown reports |

The modules expose the same calculation to the CLI and web adapters.
The loaders retain the original CSV files.
The comparison uses identical players for both models.
Each execution gets a new run identifier.
The service does not substitute a cached result.

## The observed result

The initial cohort contains 106 receivers in both the Combine and NFL WR groups.
The exclusions remove 30 players without a draft pick, seven without a vertical jump, and 17 below the route threshold.
The primary comparison contains 52 players and 13,119 routes.

| Measure | Primary: at least 50 routes | Sensitivity: at least 100 routes |
| --- | ---: | ---: |
| Players | 52 | 43 |
| Draft-only MAE | 0.4106 | 0.4205 |
| Draft plus vertical MAE | 0.4057 | 0.4335 |
| Relative error improvement | 1.2% | −3.1% |
| Error improvement, 95% interval | −0.0221 to +0.0331 | −0.0242 to −0.0027 |

MAE and its improvement use yards per route.
Positive improvement means lower error.
The primary adjusted correlation is 0.1923.
Its approximate 95% interval is −0.0940 to +0.4492; n=52.
Both comparisons fail the planned support criteria.

Quarterback play and route context remain football limitations.
Missing measurements and incomplete draft coverage remain data limitations.
Class validation is retrospective.
For example, the 2023 prediction uses models fit on later classes.
The bootstrap interval conditions on those predictions and omits some uncertainty from model fitting.

## Keep three checks separate

Data checks test keys, joins, missing values, and calculations.
The browser check compares displayed values and the downloaded evidence with the server calculation.
These are observable checks of this workflow.

General agent reliability needs separate repeated tasks and independent expected answers.
This experiment does not measure that reliability.
Human review remains pending.

Statistical checks assess the football hypothesis.
Their failure does not mean the data pipeline failed.

## Record the platform

```sh
npm --prefix scripts/video ci
BENCH_URL=http://127.0.0.1:8005 node scripts/video/record-athleticism.mjs full
BENCH_URL=http://127.0.0.1:8005 node scripts/video/record-athleticism.mjs teaser
```

The recorder needs Chrome, FFmpeg, and FFprobe.
It executes the platform stages through actual button clicks.
It adds captions to the capture.
It preserves normal playback speed.
It verifies the report download and retains each video's run identifier.
The teaser must stay below 30 seconds.

Open `/athleticism-video.html` for both videos.
The workshop deck includes the teaser.
Videos and player-level artifacts remain under ignored `outputs/athleticism/` paths.

## Reproduce the calculation

```sh
.venv/bin/python scripts/athleticism_experiment.py --data-root "$BDB2027_DATA_ROOT"
```

Each run retains `prepared.json`, `report.json`, their digests, and `report.md`.
The report includes the plan, cohort, source hashes, input hashes, predictions, and limitations.
Use the recorded source revision and matching input hashes to reproduce the recorded calculation.

## Starter hypotheses

| Hypothesis | First task for an attendee |
| --- | --- |
| Earlier draft picks receive more rookie opportunity. | Define opportunity before the first query. |
| Athleticism adds information beyond draft position. | Inspect the vertical-jump example and its failed criteria. |
| Exceptional movement offsets smaller body size. | Define the football role and the size comparison. |
| College production adds more than athleticism alone. | Verify the dates and meaning of the NGS scores. |
| Players above draft expectations share a movement trait. | Reserve validation data before selecting the trait. |

The vertical-jump example tests one version of the second hypothesis.
The remaining rows are starting questions.
See `draft-value-research.md` for the source review.
