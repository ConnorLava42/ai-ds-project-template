---
name: experiment
description: Run and log a modelling experiment with baseline-first discipline. Use whenever training or evaluating a model, trying a new feature set, or comparing approaches.
---
1. Check `docs/EXPERIMENTS.md`. If there is no baseline row yet, the first experiment IS the
   baseline (naive / seasonal-naive / mean). No model is reported without one.
2. State the hypothesis in one line before running anything ("adding temperature lags reduces
   MAE on winter peaks").
3. Use a time-based split (or `TimeSeriesSplit`) for anything temporal. Fit preprocessing on
   the training fold only. Fix random seeds.
4. Put reusable code in `src/<package>/` (features, models, evaluation); the run itself can be
   a script in `scripts/` or a notebook cell that imports from `src/`.
5. Log one row in `docs/EXPERIMENTS.md`: id, date, hypothesis, change vs. previous, split,
   metric(s) on the held-out set, baseline metric, verdict (keep / drop / investigate), link
   to the figure in `reports/figures/` if any.
6. Save figures with descriptive names (`reports/figures/exp03_residuals_by_hour.png`).
   Look at the saved figure (Read it) before describing it.
7. If a result looks too good, assume leakage and have the `reviewer` subagent check it.
