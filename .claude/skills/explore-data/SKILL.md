---
name: explore-data
description: Profile a new dataset cheaply and record what matters in docs/DATA.md. Use when a data file is first downloaded, when its schema changes, or before feature engineering.
---
Never read the raw file. Work from summaries:

1. `uv run poe profile <path>` for shape, dtypes, nulls, head, numeric ranges and time coverage.
2. If you need more, write a throwaway script in `scripts/scratch_*.py` (gitignored) that prints
   only aggregates: value counts of categoricals, gaps in a time index, duplicates on the key,
   outliers by IQR. Keep each print under ~30 lines.
3. Look at the data, not just its statistics ("become one with the data", Karpathy): save 3-4
   plots to `reports/figures/eda_*.png` (a typical week, a full year, the worst gaps, the
   distribution) and Read each image. Note anything odd: spikes, flat lines, step changes.
4. For time series, always check: timezone (UTC vs Europe/London), clock-change days (46/50
   half-hour settlement periods), missing periods, duplicated timestamps, unit (MW vs MWh).
5. Append a section to `docs/DATA.md`:
   - source + licence + how to re-download (the script that fetches it)
   - grain, time range, row count
   - column table: name, dtype, unit, meaning, null %
   - quality issues found and how they're handled (and where in `src/`)
6. If cleaning is needed, put it in `src/<package>/` with a test on a tiny inline fixture,
   not in a notebook.
