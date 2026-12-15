"""Evaluation primitives: time-based split, seasonal-naive baseline, forecast metrics.

This module is part of the *judge*. During a hillclimb run it is listed in
`.claude/frozen-paths`, so the agent can't move the goalposts while optimising a model.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def time_split(
    df: pd.DataFrame, test_start: str | pd.Timestamp
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Split a sorted DatetimeIndex frame into train (< test_start) and test (>= test_start)."""
    if not isinstance(df.index, pd.DatetimeIndex):
        raise TypeError("time_split needs a DatetimeIndex")
    if not df.index.is_monotonic_increasing:
        raise ValueError("index must be sorted ascending; sort before splitting")
    start = pd.Timestamp(test_start)
    if df.index.tz is not None and start.tz is None:
        start = start.tz_localize(df.index.tz)
    train, test = df[df.index < start], df[df.index >= start]
    if train.empty or test.empty:
        raise ValueError(
            f"split at {start} leaves an empty side ({len(train)} train, {len(test)} test)"
        )
    return train, test


def seasonal_naive(
    history: pd.Series, horizon: pd.DatetimeIndex, season: pd.Timedelta, max_extra: int = 4
) -> pd.Series:
    """Forecast each future timestamp with the last observed value one or more seasons earlier.

    Uses `history` only (no peeking at the test period): for a timestamp t after the end of
    history T, the forecast is y(t - k * season) with the smallest k that lands inside history.
    If that value is missing, it falls back up to `max_extra` further seasons; anything still
    missing stays NaN for the caller to handle.
    """
    if history.empty:
        raise ValueError("history is empty")
    last = history.index.max()
    steps = np.maximum(np.ceil((horizon - last) / season).astype(int), 1)
    values = np.full(len(horizon), np.nan)
    for extra in range(max_extra + 1):
        missing = np.isnan(values)
        if not missing.any():
            break
        source = horizon - (steps + extra) * season
        values[missing] = history.reindex(source).to_numpy(dtype=float)[missing]
    return pd.Series(values, index=horizon, name="seasonal_naive")


def regression_metrics(y_true: pd.Series, y_pred: pd.Series) -> dict[str, float]:
    """MAE, RMSE and bias (mean of prediction minus actual), in the target's units."""
    y_true, y_pred = np.asarray(y_true, dtype=float), np.asarray(y_pred, dtype=float)
    if y_true.shape != y_pred.shape:
        raise ValueError(f"shape mismatch: {y_true.shape} vs {y_pred.shape}")
    if np.isnan(y_true).any():
        raise ValueError("actuals contain NaN; drop or impute them before scoring")
    if np.isnan(y_pred).any():
        raise ValueError("predictions contain NaN")
    err = y_pred - y_true
    return {
        "mae": float(np.mean(np.abs(err))),
        "rmse": float(np.sqrt(np.mean(err**2))),
        "bias": float(np.mean(err)),
    }


def skill_score(model_error: float, baseline_error: float) -> float:
    """1 - model/baseline. 0 = no better than baseline, 0.2 = 20% lower error, < 0 = worse."""
    if baseline_error <= 0:
        raise ValueError("baseline error must be positive")
    return 1.0 - model_error / baseline_error
