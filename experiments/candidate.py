"""The candidate model: the ONLY file a hillclimb run edits.

The judge (`scripts/evaluate.py`) calls `fit_predict` with the training frame (target included)
and the test frame (target removed), and scores the returned predictions. Everything inside
this file is fair game: features, model choice, hyperparameters. Rules live in docs/program.md.

The starting point is the seasonal-naive baseline, so the first run scores a skill of 0.
"""

from __future__ import annotations

import pandas as pd

from project_name.evaluation import seasonal_naive

SEASON = pd.Timedelta(days=7)


def fit_predict(train: pd.DataFrame, test: pd.DataFrame, target: str) -> pd.Series:
    """Return one prediction per row of `test`, indexed like `test`."""
    return seasonal_naive(train[target], test.index, SEASON)
