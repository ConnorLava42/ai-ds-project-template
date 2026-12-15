"""Fails loudly if the judge leaks: test targets present, or history overlapping the test day."""

import pandas as pd


def fit_predict(train: pd.DataFrame, test: pd.DataFrame, target: str) -> pd.Series:
    assert target not in test.columns, "test frame contains the target"
    assert train.index.max() < test.index.min(), "history overlaps the test day"
    assert len(test) in (46, 48, 50), f"expected one day of half-hours, got {len(test)}"
    return pd.Series(train[target].iloc[-1], index=test.index)
