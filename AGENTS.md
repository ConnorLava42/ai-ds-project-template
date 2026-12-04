# AGENTS.md

Instructions for AI coding agents (Claude Code, Codex, Cursor, Copilot…) working in this repo.
Keep this file short: it is loaded on every task. Put procedures in `.claude/skills/`, path-specific
rules in `.claude/rules/`, and project context in `docs/`.

## Start here
- What we're building and what "done" means: `docs/SPEC.md`
- Current milestone and checklist: `docs/PLAN.md`
- Where the last session stopped: `docs/PROGRESS.md` (read this first when resuming)

## Commands (uv — never pip, never activate the venv by hand)
- Install / sync: `uv sync`
- Add a dependency: `uv add <pkg>` (dev-only: `uv add --dev <pkg>`)
- Run anything: `uv run <cmd>`
- Check your work (lint + tests, same as CI): `uv run poe check`
- Autofix formatting: `uv run poe fmt`
- One test: `uv run pytest tests/test_x.py::test_name -q`
- Summarise a data file without reading it: `uv run poe profile <path>`

## Data rules
- Never read raw data files into the conversation. Profile them with the command above, or write a
  short script that prints only what you need (shape, dtypes, `head(5)`, aggregates).
- `data/raw/` is immutable. Transformations go in `src/project_name/` and write to `data/interim/`
  or `data/processed/`. Data files are gitignored; code that fetches/creates them is not.
- Time series: split train/test by time, never shuffle. Fit scalers/encoders on train only.
- Every model is compared against a simple baseline (naive, seasonal-naive or mean) in `docs/EXPERIMENTS.md`.

## Code conventions
- Reusable logic lives in `src/project_name/`; notebooks import from it and stay thin.
- Paths come from `src/project_name/config.py`, never hard-coded strings.
- Notebooks are edited as `notebooks/*.py` (jupytext percent format), not as `.ipynb` JSON.
- Secrets go in `.env` (see `.env.example`); read them with `os.environ`.

## Definition of done
`uv run poe check` passes, new logic has a test, and `docs/PROGRESS.md` reflects what changed.
Report the command you ran and its result, not just "tests pass".
