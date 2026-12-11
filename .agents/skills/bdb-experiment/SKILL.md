---
name: bdb-experiment
description: Run and audit one exploratory Big Data Bowl experiment with explicit data contracts and reproducible evidence.
---

# Big Data Bowl experiment

1. Read `AGENTS.md` and `docs/workshop-analysis-plan.json`.
2. State the hypothesis, population, baseline, and prior data exposure before execution.
3. Read `docs/ai-data-workflow-research.md` for the distinction between data tests, agent evaluations, and statistical evidence.
4. Run `.venv/bin/python -m pytest tests/test_workshop_study.py -q`.
5. Use synthetic data first. Use competition data only after the user accepts the Kaggle rules.
6. Run `.venv/bin/python scripts/workshop_experiment.py --data-root "$BDB2027_DATA_ROOT"`.
7. Inspect the saved plan, cohort, diagnostics, manifest, and report under `outputs/workshop/<run_id>/`.
8. Check exclusions and confirm identical players in both model comparisons.
9. Inspect the first valid attempt. Treat the generic turn detector as unverified until the movement phase has domain review.
10. Report the primary result and the planned sensitivity, including null results.
11. Include sample sizes, uncertainty, and the exact reproduction command.
12. Keep raw data and player-level artifacts local. Report scientific claims as exploratory.

The fixed study permits one primary drill and one planned opportunity threshold sensitivity.
Do not search additional drills and report only the strongest result.
An inconclusive result is a valid workshop outcome.
This skill provides instructions; executable checks enforce the data contracts.
