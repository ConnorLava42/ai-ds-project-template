---
paths:
  - "notebooks/**"
---
- Edit the `notebooks/*.py` file (jupytext percent format, `# %%` cell markers), never the
  `.ipynb` JSON. After editing, run `uv run poe sync-nb` so the `.ipynb` pair updates.
- To create a notebook: write `notebooks/NN_short_name.py` with `# %%` cells, then sync.
- Notebooks are for narrative and plots. Anything you'd copy into a second notebook goes into
  `src/` with a test instead.
- First cell: imports and `from <package>.config import ...` paths. No hard-coded paths.
- Keep printed output small: `df.head()`, `.describe()`, shapes. No full DataFrame dumps.
- Number notebooks in reading order: `01_explore_demand.py`, `02_baseline.py`, ...
