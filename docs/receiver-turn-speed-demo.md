# Receiver turn speed vs. 40-yard time

**Exploratory demo · synthetic fixtures only.** Ask: does a faster detected Combine turn add information about NFL separation beyond the 40?

1. **Lock the comparison.** The [fixed plan](workshop-analysis-plan.json) uses one row per WR with a valid right-comeback turn measurement, a recorded 40-yard time, and at least 20 eligible 2023–25 regular-season pass plays. The outcome is mean separation at the forward pass across non-nullified offensive pass plays with a recorded route and finite separation.
2. **Hold players out.** On identical players, compare an ordinary least-squares model using only 40 time with one adding mean speed at the detected turn. Fit both models without the held-out player in each fold. The rule requires at least 20 complete WRs, a 95% partial-correlation interval entirely above zero, and lower held-out mean absolute error (MAE).
3. **Read the result.** The known-answer fixture's 24 fictional WRs and 576 eligible plays demonstrate the pipeline. The 40-only MAE is 0.459 yards; adding turn speed brings it below 0.001 yards because the fixture generates separation from both predictors by construction.

![Aggregate horizontal bar chart showing a 0.459-yard mean absolute error for 40 time alone and below 0.001 yards for 40 time plus turn speed. Both models use the same 24 synthetic receivers.](receiver-turn-speed-mae.svg)

| Planned threshold | Complete WRs | Partial correlation controlling for 40 time | Decision |
| --- | ---: | --- | --- |
| ≥20 plays | 24 of 24 | r ≈ +1; approximate 95% Fisher-z interval rounds to [+1.000, +1.000] | Passes the rule on the fixture only |
| ≥50 plays | 0 of 24 | Not estimable (null); MAE also unavailable | Insufficient evidence |

The primary interval collapses at displayed precision because of the fixture's exact construction and floating-point rounding. It does not measure uncertainty about NFL players. The MAEs are descriptive, without independent test-set intervals. One missing separation was excluded rather than filled with zero; the sensitivity lost every player because the fixture gives each exactly 24 eligible plays.

**Football caveat:** The heading-rate peak is not an independently verified route break, and NFL separation depends on route, coverage, and pass timing. **Data caveat:** The drill was already seen in an earlier six-drill scan. The fixture only checks known answers, not generalization, and the [prior run](workshop-run-sheet.md#result-from-the-completed-example) is not an untouched holdout.

## Rerun locally

From the repo root after `make setup`:

```sh
mkdir -p data/fixture
fixture_root=$(mktemp -d data/fixture/receiver-turn.XXXXXX)
.venv/bin/python -m bdb2027.workshop_fixture --data-root "$fixture_root"
.venv/bin/python -m pytest tests/test_workshop_study.py -q
.venv/bin/python scripts/workshop_experiment.py --data-root "$fixture_root"
```

The general workshop fixture does not contain the required route field. The study-specific fixture is the same known-answer input used in the tests. The runner prints a directory under `outputs/workshop/` containing the saved plan, exclusions and detector frames, paired predictions, and input/source hashes. Keep those files and all player-level artifacts local.

**Primary sources:** [NFL Football Operations: 2027 Big Data Bowl](https://operations.nfl.com/platforms-initiatives/innovation/big-data-bowl#2027-edition) defines the Combine-to-NFL setting; the [official competition data page](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/data) and [rules](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/rules) govern any actual competition data. Use only fixtures here; no download, publication of restricted inputs, or submission.

**Next study:** [Shrine Bowl pad level and analyst grades](shrine-bowl-pad-level-outline.md).
