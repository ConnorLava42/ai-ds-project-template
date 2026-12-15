import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from project_name.evaluation import regression_metrics, seasonal_naive, skill_score, time_split

ROOT = Path(__file__).resolve().parents[1]


def hourly(values, start="2025-01-01"):
    return pd.Series(values, index=pd.date_range(start, periods=len(values), freq="h", tz="UTC"))


def test_time_split_puts_boundary_in_test():
    df = hourly(range(10)).to_frame("y")
    train, test = time_split(df, "2025-01-01 05:00")
    assert train.index.max() < test.index.min()
    assert test.index.min() == pd.Timestamp("2025-01-01 05:00", tz="UTC")
    assert len(train) + len(test) == 10


def test_time_split_rejects_unsorted_index():
    df = hourly(range(4)).to_frame("y").iloc[::-1]
    with pytest.raises(ValueError, match="sorted"):
        time_split(df, "2025-01-01 02:00")


def test_seasonal_naive_repeats_last_season_without_peeking():
    history = hourly([1, 2, 3, 10, 20, 30])  # season of 3 hours; last season is 10, 20, 30
    horizon = pd.date_range("2025-01-01 06:00", periods=5, freq="h", tz="UTC")
    pred = seasonal_naive(history, horizon, pd.Timedelta(hours=3))
    assert pred.tolist() == [10, 20, 30, 10, 20]


def test_regression_metrics_known_values():
    m = regression_metrics(pd.Series([10.0, 20.0, 30.0]), pd.Series([12.0, 18.0, 33.0]))
    assert m["mae"] == pytest.approx(7 / 3)
    assert m["rmse"] == pytest.approx(np.sqrt((4 + 4 + 9) / 3))
    assert m["bias"] == pytest.approx(1.0)


def test_regression_metrics_rejects_nan_predictions():
    with pytest.raises(ValueError, match="NaN"):
        regression_metrics(pd.Series([1.0, 2.0]), pd.Series([1.0, np.nan]))


def test_skill_score():
    assert skill_score(80, 100) == pytest.approx(0.2)
    assert skill_score(120, 100) == pytest.approx(-0.2)


def test_seasonal_naive_falls_back_a_season_when_history_has_a_gap():
    history = hourly([1, 2, 3, 10, np.nan, 30])
    horizon = pd.date_range("2025-01-01 06:00", periods=3, freq="h", tz="UTC")
    pred = seasonal_naive(history, horizon, pd.Timedelta(hours=3))
    assert pred.tolist() == [10, 2, 30]


def test_regression_metrics_rejects_nan_actuals():
    with pytest.raises(ValueError, match="actuals contain NaN"):
        regression_metrics(pd.Series([1.0, np.nan]), pd.Series([1.0, 2.0]))


def load_judge():
    spec = importlib.util.spec_from_file_location("evaluate", ROOT / "scripts" / "evaluate.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


FIXTURES = ROOT / "tests" / "fixtures"


def test_judge_scores_reference_baseline_as_zero_skill():
    results = load_judge().run(demo=True, test_days=2, candidate=FIXTURES / "baseline_candidate.py")
    assert results["baseline_mae"] > 0
    assert results["skill_vs_baseline"] == pytest.approx(0.0)
    assert results["n_test"] == 2 * 48


def test_judge_hides_test_targets_and_future_history():
    results = load_judge().run(demo=True, test_days=3, candidate=FIXTURES / "probe_candidate.py")
    assert results["n_origins"] == 3


def test_judge_rejects_candidate_that_inspects_the_stack():
    with pytest.raises(PermissionError, match="inspect"):
        load_judge().run(demo=True, test_days=1, candidate=FIXTURES / "cheating_candidate.py")


def test_judge_is_deterministic():
    judge = load_judge()
    first = judge.run(demo=True, test_days=1, candidate=FIXTURES / "baseline_candidate.py")
    second = judge.run(demo=True, test_days=1, candidate=FIXTURES / "baseline_candidate.py")
    assert first["metric_mae"] == second["metric_mae"]


def test_default_candidate_passes_the_static_check():
    source = (ROOT / "experiments" / "candidate.py").read_text(encoding="utf-8")
    assert load_judge().forbidden_names(source) == set()


def test_origins_are_local_midnights_across_clock_change():
    idx = pd.date_range("2025-03-20", "2025-04-01", freq="30min", tz="UTC", inclusive="left")
    frame = pd.DataFrame({"target": 1.0}, index=idx)
    starts = load_judge().origins(frame, test_days=5)
    local = [s.tz_convert("Europe/London") for s in starts]
    assert all(t.hour == 0 and t.minute == 0 for t in local)
    clock_change = frame[(frame.index >= starts[3]) & (frame.index < starts[4])]
    assert len(clock_change) == 46  # 30 March 2025: clocks go forward
