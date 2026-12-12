# Earlier draft picks generally got more chances to play

We counted the regular-season pass plays that each player took part in during his first NFL season.
Across 328 eligible players, we counted 71,801 appearances on pass plays.
A single NFL play can count for several players.
A receiver can count even when the quarterback throws to someone else.
A lineman can count while he blocks or rushes the passer.
A defensive back can count whether he stops a completion or allows one.

Earlier draft picks generally appeared on more of these pass plays.
This measures their chances to play.
It does not grade how well they played.
Coaching decisions, injuries, and roster depth can affect those chances.

The 11.6% result describes the accuracy of our predictions.
With position alone, our predictions missed by about 152 recorded pass plays per player, on average.
With draft position included, that average miss fell to about 134 plays.
It does not mean that earlier picks played 11.6% more.
The [Mingo and Dell example](workshop-findings.md) shows how more targets can coexist with less receiving production.

This exploratory result passes all six criteria in the fixed plan.
The dataset does not include every NFL player or every NFL snap.
The result also differs by position: the model became less accurate for defensive linemen.

## The Combine question remains separate

We want to know whether a workout measurement helps identify players who will perform better in NFL games.
For example, do linemen with quicker feet allow pressure less often?
Do pass rushers with more explosive starts beat blockers more often?
Do receivers who maintain speed through a cut create more space from defenders?

The tests of forty time and vertical jump did not establish an added prediction benefit under their plans.
That does not prove that Combine measurements have no value.
It means that those specific tests did not support the claims.
The [source review](combine-performance-research.md) records published examples and their limits.

## Technical results

The count includes completions, incompletions, interceptions, and sacks.
It excludes scrambles and nullified plays.
Here, the rookie season means the NFL season of the player's draft.

The baseline uses position group.
The extended model adds the negative logarithm of overall draft pick.
Both models use the same players.
Each prediction excludes that player's draft class from model fitting.

| Measure | Result |
| --- | ---: |
| Players | 328 |
| Baseline MAE | 151.70 recorded plays |
| Extended MAE | 134.14 recorded plays |
| Error reduction | 11.57% |
| Error improvement, 95% interval | 4.61 to 29.25 recorded plays |
| Adjusted correlation | 0.511 |
| Adjusted correlation, 95% interval | 0.426 to 0.588 |
| Adjusted q across the three comparisons | 4.10 × 10⁻²² |

## All three comparisons

| Added feature | Baseline | Players | Error reduction | Passes all criteria |
| --- | --- | ---: | ---: | --- |
| Earlier draft position | Position group | 328 | 11.57% | Yes |
| Faster forty time | Position group and draft position | 278 | 1.32% | No |
| NGS college-production score | Position group and draft position | 327 | 1.49% | No |

Each comparison uses identical players for its two models.
Missing measurements change the cohort between comparisons.
The college-score association passes the correction, but its prediction improvement fails the other criteria.

## Results by draft class

The draft-position model reduces error in each excluded class.

| Excluded class | Players | Baseline MAE | Extended MAE |
| --- | ---: | ---: | ---: |
| 2023 | 104 | 162.48 | 152.79 |
| 2024 | 117 | 154.28 | 124.71 |
| 2025 | 107 | 138.38 | 126.33 |

## Results by position group

These are diagnostics for the pooled model.
The result does not establish an improvement in every position group.
Error increases for defensive linemen.

| Group | Players | Baseline MAE | Extended MAE |
| --- | ---: | ---: | ---: |
| DB | 77 | 157.52 | 132.07 |
| DL | 79 | 96.67 | 102.69 |
| OL | 76 | 228.97 | 205.47 |
| TE | 27 | 99.66 | 80.78 |
| WR | 69 | 143.45 | 114.77 |

## Limits

This result concerns chances to play.
It does not establish better performance on each play or an added prediction benefit from a Combine measurement.
Draft investment, team depth, scheme, and health can affect opportunity.

The source contains 510 players.
The cohort excludes six position mismatches, 126 missing draft picks, and 50 players without recorded rookie pass participation.
An absent record does not establish zero NFL opportunity.

The analysis reuses a dataset that we inspected before this plan.
Class validation is retrospective.
Earlier classes can use models fit on later classes.
The bootstrap uses fixed predictions and omits uncertainty from model fitting and earlier searches.
The NGS score dates need verification before a prospective prediction claim.

## Evidence

Plan commit: `a3dc0df`.
Calculation commit: `6d92b5c`.
Run identifier: `195e5e0d6566557b`.

The local report contains the plan, cohort, exclusions, predictions, source hashes, input hashes, and exact command.
Path: `outputs/opportunity/195e5e0d6566557b/report.json`.
Player-level records remain local.

From the recorded checkout, run:

```sh
PYTHONPATH=src python -m bdb2027.opportunity_study --data-root "$BDB2027_DATA_ROOT"
```

The synthetic check recovers known draft and forty signals.
It also checks absent records, duplicate keys, and exclusion of the test class from model fitting.
These checks do not measure general agent reliability.
Human review remains pending.
