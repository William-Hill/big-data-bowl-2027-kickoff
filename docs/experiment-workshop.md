# Run a football question through a reproducible data process

The workshop teaches attendees to define a metric, check the data, run a fixed comparison, and explain the evidence.
The agent helps implement and inspect the work.
People remain responsible for definitions, interpretation, and review.
Every football result below is exploratory.
The recordings repeat existing analyses on the same data.
The class checks test existing draft classes.
They do not test a future NFL season.

## The experiment record

| Question | Analysis | Result | Teaching purpose |
| --- | --- | --- | --- |
| Does speed through a route break relate to separation? | Inspect six route drills. Selected examples contain 31 and 28 receivers. | Exploratory leads only. Later fixed comparisons replace the early claims. | Record prior exposure and avoid selecting attractive results. |
| Does comeback turn speed add information beyond forty time? | Compare the same 62 receivers. Exclude each player from fitting. Repeat with 55 receivers under stricter rules. | Adjusted r is -0.098, with interval -0.342 to +0.157. Error changes from 0.326 to 0.324 yards. The hypothesis does not pass. | Define the observation unit and review the movement detector. |
| Does a planned movement feature predict separation, get-off, or pressure protection? | Search 69 candidates with a fixed player split and a correction for multiple comparisons. | Twenty-nine comparisons have enough players. Every adjusted interval includes zero. No candidate advances to validation. | Keep the whole ledger. Do not promote the strongest-looking result. |
| Does vertical jump add information about rookie receiving production beyond draft pick? | Predict yards per route for 52 receivers and 13,119 routes. Exclude each draft class from fitting. | Error falls 1.2%, below the planned 5%. Its interval includes zero. The stricter check has 43 receivers and worsens error. | Separate correct calculations from supported football claims. |
| Do earlier picks receive more chances to play? | Predict rookie pass-play appearances for 328 players from position, then add draft pick. | Error falls 11.57%. The exploratory criteria pass. Defensive-line error increases; n=79 in that group. | Define opportunity separately from performance. |
| Do forty time or college-production scores add information about chances to play? | Keep the two additional comparisons in the same planned family. | Error falls 1.32% for forty time, n=278, and 1.49% for college score, n=327. Neither passes. | An association alone does not establish useful prediction. |
| Do faster guards and centers allow pressure less often? | Require measured shuttle times and 100 eligible rookie pass-protection plays per player. | Eighteen players qualify, with 7,742 plays. The plan requires 30 players. The model comparison stops. The stricter check has 16 players. | Check the sample before fitting a model. |
| Can school and recruiting history support another study? | Audit 47,984 source rows against 510 player identities and four selected profiles. | There are 403 single candidates, 49 multiple candidates, and 58 unmatched players. Two selected profiles have source conflicts. No performance test runs. | Resolve identity, missing values, and assessment dates first. |

The Mingo–Dell comparison is a public illustration of opportunity and production.
It is not another population experiment.
See [the fan-readable examples](workshop-findings.md).

The source documents are [the turn-speed run sheet](workshop-run-sheet.md), [the search ledger](hypothesis-search-results.md),
[the vertical-jump report](athleticism-demo.md), [the opportunity report](opportunity-results.md),
[the guard/center report](interior-line-results.md), and [the pedigree audit](pedigree-research.md).

## Connect each step to data engineering

| Step | OSEMN connection | Platform action | Saved evidence |
| --- | --- | --- | --- |
| Specify | Before OSEMN | Read the question, population, baseline, outcome, and criteria. | Fixed plan and prior-exposure note |
| Obtain and define | Obtain | Identify source files, units, keys, dates, and permitted use. | Input hashes and data contract |
| Check and build | Scrub | Test fictional inputs. Reject duplicate keys. Preserve missing values. Build the eligible cohort. | Synthetic checks, cohort, and exclusions |
| Compare | Explore and Model | Compare identical players. Keep test-class outcomes outside fitting. Stop if the sample fails. | Predictions, uncertainty, sensitivity, or a recorded stop |
| Review | iNterpret | Inspect the football meaning and data limits. | Decision and review status |
| Preserve | Across OSEMN | Download the evidence and record the execution. | Source version, configuration, checks, hashes, and reproduction command |

This process adapts the [AI-assisted data workflow research](ai-data-workflow-research.md).
It is our teaching synthesis.
OSEMN names the analysis tasks; the surrounding controls make agent-assisted work inspectable.

Keep three evaluations separate.
Data tests assess records and calculations.
Browser checks compare the displayed values and downloads with the server response.
Statistical checks assess the football claim.
General agent reliability needs separate repeated tasks and independently verified answers.

## Demonstration sequence

1. Open `/experiment-library.html`.
2. Use the catalog to distinguish an experiment, a search, an illustration, and a source audit.
3. Show `/study.html` for the sensor question and measurement limits.
4. Show `/athleticism.html` for the complete staged experiment.
5. Show `/case-lab.html?case=opportunity` for the supported opportunity result.
6. Show `/case-lab.html?case=interior` for the sample stop.
7. Show `/case-lab.html?case=pedigree` for the source conflicts.
8. Download the evidence from each run.
9. Explain what each result permits you to claim.

The three new case pages require synthetic checks before real execution.

The [pose lesson](pose-lesson.md) adds a separate synthetic example.
Open `/case-lab.html?case=pose` to test incomplete measurement windows.
It uses 24 fictional players and contains no competition data.

Each execution recalculates the result.
The browser receives aggregate evidence.
Private local files retain player rows and predictions.
The historical catalog does not substitute for a new calculation.

## Record the platform

Install the web, research, and cache extras.
Use the competition root whose rules you accepted.
Run the server on localhost.

```sh
export BDB2027_DATA_ROOT=/absolute/path/to/data-root
PYTHONPATH=src .venv/bin/uvicorn bdb2027.web.app:app --host 127.0.0.1 --port 8010
```

Prepare the public recruiting inputs if they are absent.

```sh
PYTHONPATH=src python -m bdb2027.pedigree --data-root "$BDB2027_DATA_ROOT" --download
npm --prefix scripts/video ci
```

Run the captures after the code stops changing.
The turn-speed route can reuse a saved calculation.
Its receipt and caption identify a replay.
The other captures execute their calculations again.

```sh
BENCH_URL=http://127.0.0.1:8010 node scripts/video/record-cases.mjs turn
BENCH_URL=http://127.0.0.1:8010 node scripts/video/record-athleticism.mjs full
BENCH_URL=http://127.0.0.1:8010 node scripts/video/record-athleticism.mjs teaser
BENCH_URL=http://127.0.0.1:8010 node scripts/video/record-cases.mjs opportunity
BENCH_URL=http://127.0.0.1:8010 node scripts/video/record-cases.mjs interior
BENCH_URL=http://127.0.0.1:8010 node scripts/video/record-cases.mjs pedigree
node scripts/video/assemble-workshop.mjs
```

The scripts require Chrome, FFmpeg, and FFprobe.
They click the real controls and verify the evidence download.
They preserve normal playback speed.
The recordings have captions and no audio.
The promo contains seven excerpts of approximately four seconds each.
The complete video joins five workshop captures.
The search ledger appears in the catalog; the recordings do not rerun all 69 comparisons.

Open `/experiment-library.html#recordings` to play or download the videos.
The workshop deck embeds the promo and retains the detailed experiment examples.
The local video folder is `outputs/cases/video/`.
It contains MP4 files, WebVTT captions, evidence downloads, and recording receipts.
The receipts record source executions, durations, file hashes, and excerpt positions.
The videos and private reports remain outside version control.

## Recorded examples

The turn-speed and vertical-jump captures use source commit `5736428`.
The guard/center capture uses `85685e2`.
The opportunity and pedigree captures use `e71e47d`.
All five execute new calculations.
Their receipts report no cached result.
The clips preserve normal playback speed.

| Clip | Duration | Execution |
| --- | ---: | --- |
| Turn speed | 32.96 seconds | `f0fcb2288159f021` |
| Vertical jump | 114.84 seconds | `5a35b37491cd3a22a6c0` |
| Draft opportunity | 58.44 seconds | `e43a27743243478e94df219964b6dc52` |
| Guard/center shuttle | 57.24 seconds | `ff1921cbd2bd4dfbba68a1901bfac271` |
| Recruiting audit | 56.72 seconds | `0640da3cfc5a4dadb3a74ae805637093` |

The complete video lasts 320.20 seconds.
The promo lasts 27.80 seconds.
