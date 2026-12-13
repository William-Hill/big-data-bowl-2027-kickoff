# Follow-up experiments

The search found no candidate that met the recorded selection criteria.
This result does not establish that Combine tracking has no predictive value.

## Scope

| Family | Planned candidates | Evaluable candidates | Insufficient samples |
| --- | ---: | ---: | ---: |
| Receiver separation and pass-rush get-off | 60 | 20 | 40 |
| Allowed pressures in pass protection | 9 | 9 | 0 |
| Total | 69 | 29 | 40 |

Each candidate compares two models on identical players.
The baseline includes forty time and draft class.
The line models also include position controls.

The search assigns each player to one fixed partition.
Discovery uses 60% of the hash range.
Validation uses the remaining range.
The actual counts vary with eligibility.

The selection rule requires a positive adjusted association.
It also requires at least 5% lower discovery error in leave-one-player-out validation.
Each candidate needs at least 30 discovery players and 20 reserved players.

All 29 evaluable adjusted correlation intervals include zero.
No candidate meets the selection rule.
The workflow therefore leaves the reserved outcomes unevaluated.

## Examples from the complete ledger

These examples explain the failed criteria.
The saved discovery files contain every candidate and exclusion.

| Candidate | Discovery n | Adjusted r and 95% interval | Relative error change |
| --- | ---: | --- | --- |
| DL four-bag agility, top speed → faster get-off | 38 | −0.306 [−0.584, +0.036] | 5.8% lower |
| WR go route, top speed → separation | 41 | +0.239 [−0.088, +0.519] | 0.2% higher |
| OL wave drill, top speed → fewer allowed pressures | 42 | +0.224 [−0.107, +0.511] | 4.4% higher |

The four-bag result has the largest error reduction.
Its direction opposes the hypothesis, and its interval includes zero.
The search does not reverse the hypothesis after this result.

The positive receiver and offensive-line associations do not reduce prediction error.
An apparent association alone does not satisfy the prediction criterion.

## Measurement findings

Top speed now uses all sufficiently long attempts.
It does not require a detected turn.
This prevents the turn detector from removing straight-route measurements.

The post-corner turn features have only two eligible players.
Top speed for that drill has 62 eligible players.
The generic turn detector needs review before this drill supports a turn-based hypothesis.

Early acceleration requires a recorded movement start.
Reacceleration requires a complete one-second window after the turn.
Incomplete windows produce missing features.
Both acceleration measurements reject gaps above 0.2 seconds throughout the window.

The December 13 review found that the old check could accept gaps inside a window.
Commit `0ce275b` corrects that check and adds five regression cases.
The corrected run retains all 69 candidates, the original split, and the original acceptance criteria.
The two saved runs are `1e1aa9ca54ef6510` and `0202a474d670aa2b`.
All 29 evaluable intervals still include zero.
Neither family selects a candidate.
The original results remain in the local evidence archive.

The pressure outcome uses explicit TRUE and FALSE flags.
Missing flags remain missing.
The analysis does not convert missing pressure timestamps into zero-pressure plays.

## Interpret the limits

Receiver separation depends on route depth, coverage, play design, and quarterback timing.
Pass-rush get-off depends on alignment, stunts, and snap-count anticipation.
Pressure attribution depends on assignments, double teams, and quarterback movement.

Missing Combine measurements and unequal play counts reduce the eligible samples.
Several route contexts cannot supply the minimum validation sample.
The results apply to these feature definitions and cohorts.
They do not reject every possible movement feature.

The nine-candidate follow-up changes the outcome before its calculation.
It keeps the same split, signs, and acceptance thresholds.
Its conservative multiplicity correction counts all 69 planned candidates.

## Reproduce

Install the research dependencies.

```sh
.venv/bin/python -m pip install -e '.[research]'
.venv/bin/python -m pytest tests/test_hypothesis_search.py -q
```

Run the first family.

```sh
.venv/bin/python scripts/hypothesis_search.py discover \
  --data-root "$BDB2027_DATA_ROOT" \
  --plan docs/hypothesis-search-plan.json
```

Run `validate` with the directory that `discover` prints.
The command verifies the saved plan, inputs, selection, and source hashes.
It evaluates at most one selected candidate.
It records `no_candidate_selected` when no candidate qualifies.

```sh
.venv/bin/python scripts/hypothesis_search.py validate /absolute/path/to/the/printed/run-directory
```

Run the second family.

```sh
.venv/bin/python scripts/hypothesis_search.py discover \
  --data-root "$BDB2027_DATA_ROOT" \
  --plan docs/pass-protection-search-plan.json
```

Run `validate` with that command's output directory.
Keep the complete ledgers and all failed results.
The artifacts remain under the ignored `outputs/search/` directory.

## Workshop use

Keep the original workshop experiment.
Use this search as evidence of why a wider search does not guarantee a supported claim.
The next feature needs a drill-specific movement definition and football review.
