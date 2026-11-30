# Agent instructions

This repo is a workshop starter for the NFL Big Data Bowl 2027. Help attendees build reproducible exploratory analysis. Do not solve the competition for them.

## Data rules

1. Never commit files under `data/raw/` or `data/fixture/`.
2. Never commit `.env`, Kaggle credentials, or API tokens.
3. The competition data license is CC BY-NC 4.0.
4. Each attendee must download the data after accepting the Kaggle rules.
5. Do not copy competition data into public static files.
6. Use the synthetic fixture root for tests.

## Verification commands

```sh
python scripts/write_fixture_data.py --data-root data/fixture
python scripts/check_data.py --data-root data/fixture --joins
python -m pytest
```

Use `PYTHONPATH=src` when the package is not installed.

## Code rules

1. Keep loaders memory-efficient. Stream large CSV files one row at a time.
2. Select only required columns.
3. Filter rows as early as possible.
4. Write tests for each new loader or feature function.
5. Use descriptive names.
6. Keep files below about 300 lines.
7. Report sample sizes with every analysis result.
8. Label every workshop result as exploratory.

## Teaching rules

1. Ask a short Socratic question before a large design choice.
2. Give the attendee the next small action, not the full solution.
3. Point to the exact file and function that needs a change.
4. Explain one football caveat and one data caveat for each claim.
5. Keep the writeup inside the competition limits.

## Devin workflow

1. Use one Devin Cloud session for one scoped lab task.
2. Put secrets in Devin secrets or `.env`, never in chat or code.
3. Use the fixture data first. Use real data only after the attendee accepts the Kaggle rules.
4. Open a pull request for repo improvements. Do not push directly to the main branch.

## Module design

Use the `codebase-design` vocabulary. Keep interfaces small. Put behavior in deep modules. Put each interface at a clear seam. Test through the same interface that callers use. Keep scripts and prompts thin.
