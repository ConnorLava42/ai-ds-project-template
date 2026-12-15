# AGENTS.md

Instructions for AI coding agents (Claude Code, Codex, Cursor, Copilot…) working in this repo.
Keep this file short: it is loaded on every task. Put procedures in `.claude/skills/`, path-specific
rules in `.claude/rules/`, and project context in `docs/`.

## Start here
- What we're building and what "done" means: `docs/SPEC.md`
- Current milestone and checklist: `docs/PLAN.md`
- Where the last session stopped: `docs/PROGRESS.md` (read this first when resuming)
- Project vocabulary (use these names, nothing else): `docs/GLOSSARY.md`
- Researched facts about data sources and prior work: `docs/research/README.md`

## How to work
- Think first: state assumptions; if a request has two readings, say so and ask.
- Cover the whole requirement with the least code. No speculative options or abstractions.
- Surgical diffs: every changed line traces to the task. Mention unrelated problems; leave them.
- Turn tasks into checks ("write a test that reproduces it, then make it pass") and loop until
  they pass. In multi-step work, verify each step before starting the next.
- Fix root causes, not symptoms. Search for an existing solution before building one.

## Commands (uv — never pip, never activate the venv by hand)
- Install / sync: `uv sync`
- Add a dependency: `uv add <pkg>` (dev-only: `uv add --dev <pkg>`)
- Run anything: `uv run <cmd>`
- Check your work (lint + tests, same as CI): `uv run poe check`
- Autofix formatting: `uv run poe fmt`
- One test: `uv run pytest tests/test_x.py::test_name -q`
- Summarise a data file without reading it: `uv run poe profile <path>`
- Score the model vs. baseline: `uv run poe evaluate` (`--demo` for synthetic data)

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
- Files listed in `.claude/frozen-paths` are a fixed judge for a running experiment: read-only.

## Definition of done
`uv run poe check` passes, new logic has a test, and `docs/PROGRESS.md` reflects what changed.
Report the command you ran and its result, not just "tests pass".
