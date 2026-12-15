# Research program

> You (the human) write and refine this file; the agent follows it during `/hillclimb`.
> It is your "research org in Markdown", the idea behind Karpathy's autoresearch: you steer by
> editing the program, not by typing code. Keep its git history; it records how your thinking
> about the problem evolved.

## Goal
<!-- e.g. Lower day-ahead GB demand forecast MAE over the last 28 days. -->

## Metric
- Scored by: `uv run poe evaluate --log experiments/run.log` (prints `metric_mae`,
  `baseline_mae`, `skill_vs_baseline`). Rolling day-ahead: one forecast per day for the last
  28 days, each using only the history before that day.
- Better is: lower `metric_mae`
- Noise floor: a change must improve `metric_mae` by at least **0.5%** to count as a win.
  Measure it once at setup by re-running the judge; widen it if repeat runs differ.

## Stop when (all must be true, or the budget runs out)
- `skill_vs_baseline` >= **0.20**, AND
- at least **10** iterations run (a lucky early win doesn't end the run)

Budget: at most **30** iterations or **2 hours**, whichever comes first.

## The agent may change
- `experiments/candidate.py`, and nothing else: features, model, hyperparameters.
- Only packages already in `pyproject.toml`. Need a new one? Stop and write it in the summary.

## Frozen (listed in `.claude/frozen-paths` during the run)
Copy these lines into `.claude/frozen-paths` at setup:

```
scripts/*
src/*/evaluation.py
src/*/dataset.py
tests/*
data/*
```

## Rules
- One idea per iteration. Name the mechanism ("temperature drives winter evening peaks, so add
  heating degree hours"), not "try LightGBM params".
- `fit_predict` uses only its arguments: no file, network or dataset access (the judge rejects
  candidates that try). The test frame has no target; the training frame ends before the test day.
- Simplicity criterion: a tiny gain that adds a lot of code is not worth keeping. Equal score
  with less code is a win.
- Each `fit_predict` call must take under **60 seconds** (the judge kills it at 120); it runs
  28 times per evaluation.

## Ideas to try (seed list; the agent adds its own)
- Calendar: hour of day, day of week, England & Wales bank holidays, clock-change days.
- Weather: temperature, heating/cooling degree hours, lags of temperature.
- Lags of the target that respect the forecast horizon (>= 1 day for day-ahead).
- Models: linear regression on calendar + weather, then gradient boosting (LightGBM).
- Blend the best model with the seasonal-naive baseline.
