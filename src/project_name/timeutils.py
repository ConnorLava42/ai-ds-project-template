"""GB electricity-market time helpers.

GB data is published per settlement period: half-hours numbered from 1 at local (Europe/London)
midnight. Clock-change days have 46 (spring) or 50 (autumn) periods, so "period 37" is not
always 18:00. Convert to UTC once, at ingestion, and work in UTC from then on.
"""

from __future__ import annotations

from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

import pandas as pd

LONDON = ZoneInfo("Europe/London")
UTC = ZoneInfo("UTC")
HALF_HOUR = timedelta(minutes=30)


def _local_midnight_utc(day: date) -> datetime:
    return datetime(day.year, day.month, day.day, tzinfo=LONDON).astimezone(UTC)


def periods_in_day(day: date) -> int:
    """Number of settlement periods on a local date: 48 normally, 46 or 50 on clock changes."""
    start = _local_midnight_utc(day)
    end = _local_midnight_utc(day + timedelta(days=1))
    return int((end - start) / HALF_HOUR)


def settlement_period_to_utc(day: date, period: int) -> datetime:
    """UTC start time of settlement `period` (1-based) on local date `day`."""
    n = periods_in_day(day)
    if not 1 <= period <= n:
        raise ValueError(f"{day} has {n} settlement periods; got period {period}")
    return _local_midnight_utc(day) + (period - 1) * HALF_HOUR


def add_utc_timestamp(
    df: pd.DataFrame,
    date_col: str = "SETTLEMENT_DATE",
    period_col: str = "SETTLEMENT_PERIOD",
    out_col: str = "timestamp_utc",
) -> pd.DataFrame:
    """Return a copy of `df` with a tz-aware UTC timestamp column built from date + period."""
    out = df.copy()
    days = pd.to_datetime(out[date_col]).dt.date
    out[out_col] = pd.to_datetime(
        [settlement_period_to_utc(d, int(p)) for d, p in zip(days, out[period_col], strict=True)],
        utc=True,
    )
    return out
