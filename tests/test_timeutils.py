from datetime import date

import pandas as pd
import pytest

from project_name.config import PROJ_ROOT
from project_name.timeutils import add_utc_timestamp, periods_in_day, settlement_period_to_utc


def test_project_root_contains_pyproject():
    assert (PROJ_ROOT / "pyproject.toml").exists()


@pytest.mark.parametrize(
    ("day", "expected"),
    [
        (date(2024, 1, 15), 48),  # ordinary winter day
        (date(2024, 3, 31), 46),  # clocks go forward
        (date(2024, 10, 27), 50),  # clocks go back
    ],
)
def test_periods_in_day(day, expected):
    assert periods_in_day(day) == expected


def test_period_one_is_local_midnight():
    # BST: local midnight on 1 July is 23:00 UTC the day before
    assert settlement_period_to_utc(date(2024, 7, 1), 1).isoformat() == "2024-06-30T23:00:00+00:00"


def test_last_period_on_long_day():
    # 50th period on the autumn clock-change day starts at 23:30 local = 23:30 UTC (GMT)
    assert (
        settlement_period_to_utc(date(2024, 10, 27), 50).isoformat() == "2024-10-27T23:30:00+00:00"
    )


def test_out_of_range_period_raises():
    with pytest.raises(ValueError, match="46 settlement periods"):
        settlement_period_to_utc(date(2024, 3, 31), 47)


def test_add_utc_timestamp_is_monotonic_across_clock_change():
    df = pd.DataFrame(
        {
            "SETTLEMENT_DATE": ["2024-03-31"] * 46,
            "SETTLEMENT_PERIOD": range(1, 47),
        }
    )
    out = add_utc_timestamp(df)
    assert out["timestamp_utc"].is_monotonic_increasing
    assert out["timestamp_utc"].diff().dropna().eq(pd.Timedelta(minutes=30)).all()
