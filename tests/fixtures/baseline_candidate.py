"""Fixed reference candidate for testing the judge (independent of experiments/candidate.py)."""

import pandas as pd

from project_name.evaluation import seasonal_naive


def fit_predict(train: pd.DataFrame, test: pd.DataFrame, target: str) -> pd.Series:
    return seasonal_naive(train[target], test.index, pd.Timedelta(days=7))
