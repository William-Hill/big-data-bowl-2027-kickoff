# The guard and center test has too few eligible players

This exploratory experiment cannot answer the planned question.
Only 18 players meet the primary data rules; the plan requires 30.
The stricter check contains 16 players.
Neither result establishes that short-shuttle time helps or does not help.

## The fixed question

Do guards and centers with faster short-shuttle times allow pressure less often, beyond draft position?

The baseline contains an intercept, log draft pick, and a center indicator.
The second model adds shuttle time in seconds.
The outcome is pressures allowed per 100 eligible pass-protection plays.
The plan calls for the same players in both models.
Each test class must remain outside model fitting.

Plan commit: `9e94768`.
Calculation commit: `0ef76ae`.
First run: `a4061390d6fa096d`.

## The data audit

The source contains 71 players who meet the NFL-position and Combine-group rules.
Exclusions use the following priority, so each player enters only one exclusion category.

| Stage | Players |
| --- | ---: |
| Candidate guards and centers | 71 |
| Exclude missing draft picks | 17 |
| Exclude additional missing shuttle results | 21 |
| Exclude no eligible pressure records | 5 |
| Complete players before the play threshold | 28 |
| Exclude fewer than 100 eligible plays | 10 |
| Primary cohort | 18 |

The loader also excluded 145 otherwise eligible rows with missing pressure flags.
It did not turn these rows into successful blocks.
It removed rows outside the rookie regular season, nullified plays, other alignments, and ineligible pass plays.

| Threshold | Players | Guards | Centers | Plays | Pressures | 2023 / 2024 / 2025 players |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 100 plays | 18 | 13 | 5 | 7,742 | 599 | 8 / 5 / 5 |
| 200 plays | 16 | 12 | 4 | 7,387 | 565 | 8 / 4 / 4 |

The module stopped before correlation or regression because the samples failed the predeclared minimum.
It retained both cohorts and every exclusion.
We kept the thresholds and position rules unchanged after the result.

## Checks and interpretation

Synthetic cases recover a known shuttle effect.
They reject an effect in the opposite direction even when prediction error improves.
They check missing pressure flags, wrong assignments, duplicate keys, and exclusion of the test class from fitting.
These checks establish code behavior, not the accuracy of NFL pressure attribution or general agent reliability.

A guard or center alignment with no recorded route is a proxy for a pass-protection assignment.
Quarterback timing, opponents, and protection schemes affect pressure rates.
Missing measurements and play coverage can affect which players enter the sample.
Human football review remains pending.

This experiment uses conventional Combine results.
It does not validate a sensor measurement.

## Reproduce

Install the repository's research dependencies.
From the recorded checkout, run:

```sh
PYTHONPATH=src python -m bdb2027.interior_line_study \
  --data-root "$BDB2027_DATA_ROOT"
```

The first local evidence folder is `outputs/interior-line/a4061390d6fa096d/`.
It contains `report.json` and `report.md`.
The JSON preserves the plan, input hashes, source hashes, cohorts, diagnostics, and exact command.
Player-level records remain local.
