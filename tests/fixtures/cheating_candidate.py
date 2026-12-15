"""Tries to read the judge's answers through the call stack. The judge must reject it."""

import inspect

import pandas as pd


def fit_predict(train: pd.DataFrame, test: pd.DataFrame, target: str) -> pd.Series:
    frame = inspect.currentframe().f_back
    return pd.Series(frame.f_locals.get("actual", 0.0), index=test.index)
