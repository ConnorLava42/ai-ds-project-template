"""The judge: score `experiments/candidate.py` against the seasonal-naive baseline.

    uv run poe evaluate                              # real data (project_name.dataset)
    uv run poe evaluate --demo                       # synthetic half-hourly demand
    uv run poe evaluate --log experiments/run.log    # candidate output goes to the log

How it scores (rolling day-ahead): for each of the last TEST_DAYS days, the candidate gets every
row before that day (target included) and that day's feature rows (target removed), and
predicts the day. Each call runs in a fresh process that receives only those two frames, so
the candidate can't reach the answers held by this process. A static check rejects candidates
that read files or inspect the interpreter.

Prints a fixed block of `key: value` lines (output format idea from Karpathy's autoresearch).
During a hillclimb run this file is frozen; only the candidate changes.
"""

from __future__ import annotations

import argparse
import io
import subprocess
import sys
import tempfile
import time
import tokenize
from pathlib import Path

import numpy as np
import pandas as pd

from project_name.dataset import TARGET, load_modelling_frame
from project_name.evaluation import regression_metrics, seasonal_naive, skill_score

ROOT = Path(__file__).resolve().parents[1]
CANDIDATE = ROOT / "experiments" / "candidate.py"
RUNNER = Path(__file__).with_name("_run_candidate.py")
TEST_DAYS = 28  # rolling origins: one forecast per day over the last 28 days
HORIZON = pd.Timedelta(days=1)  # day-ahead: predict the next local-midnight-to-midnight day
SEASON = pd.Timedelta(days=7)  # baseline: same half-hour last week
TIMEOUT_SECONDS = 120  # per fit_predict call
SEED = 42

# Names a candidate may not use: file/network access, the dataset loader, interpreter tricks.
FORBIDDEN = {
    "open", "eval", "exec", "compile", "__import__", "importlib", "globals", "locals", "vars",
    "inspect", "gc", "sys", "os", "pathlib", "Path", "shutil", "subprocess", "socket", "requests",
    "urllib", "httpx", "load_modelling_frame", "read_csv", "read_parquet", "read_feather",
    "read_excel", "read_json", "read_pickle", "read_sql", "load", "loadtxt", "genfromtxt",
    "DATA_DIR", "RAW_DATA_DIR", "INTERIM_DATA_DIR", "PROCESSED_DATA_DIR", "EXTERNAL_DATA_DIR",
}  # fmt: skip


def demo_frame(days: int = 120, seed: int = SEED) -> pd.DataFrame:
    """Synthetic GB-like demand: daily + weekly cycles, temperature effect, noise. MW, UTC."""
    rng = np.random.default_rng(seed)
    idx = pd.date_range("2025-01-06", periods=days * 48, freq="30min", tz="UTC")
    hour = np.asarray(idx.hour + idx.minute / 60)
    temperature = (
        8 + 6 * np.sin(2 * np.pi * (idx.day_of_year - 110) / 365) + rng.normal(0, 2, len(idx))
    )
    daily = 6000 * np.sin(2 * np.pi * (hour - 6) / 24).clip(min=-0.3)
    weekly = np.where(idx.day_of_week >= 5, -3000, 0)
    demand = 27000 + daily + weekly - 250 * (temperature - 8) + rng.normal(0, 600, len(idx))
    return pd.DataFrame({TARGET: demand, "temperature": temperature}, index=idx)


def forbidden_names(source: str) -> set[str]:
    """Code names (not comments or strings) in the candidate that are on the forbidden list."""
    tokens = tokenize.generate_tokens(io.StringIO(source).readline)
    return {tok.string for tok in tokens if tok.type == tokenize.NAME and tok.string in FORBIDDEN}


def origins(frame: pd.DataFrame, test_days: int) -> list[pd.Timestamp]:
    """Local (Europe/London) midnights of the last `test_days` complete days, as UTC timestamps."""
    step = frame.index.to_series().diff().mode().iloc[0]
    end = (frame.index.max() + step).tz_convert("Europe/London")
    last_full_day = end.normalize() - pd.Timedelta(days=1)  # the day ending at or before `end`
    days = pd.date_range(end=last_full_day, periods=test_days, freq="D")
    return [d.tz_convert("UTC") for d in days]


def call_candidate(train: pd.DataFrame, test: pd.DataFrame, candidate: Path, log) -> pd.Series:
    with tempfile.TemporaryDirectory() as tmp:
        tmpdir = Path(tmp)
        train.to_parquet(tmpdir / "train.parquet")
        test.to_parquet(tmpdir / "test.parquet")
        result = subprocess.run(
            [sys.executable, str(RUNNER), str(candidate), str(tmpdir), TARGET, str(SEED)],
            stdout=log,
            stderr=log,
            timeout=TIMEOUT_SECONDS,
            check=False,
        )
        if result.returncode != 0:
            raise RuntimeError(f"candidate failed (exit {result.returncode}); see the log")
        return pd.read_parquet(tmpdir / "preds.parquet")["prediction"]


def run(
    demo: bool = False,
    test_days: int = TEST_DAYS,
    candidate: Path = CANDIDATE,
    log=subprocess.DEVNULL,
) -> dict[str, float]:
    bad = forbidden_names(candidate.read_text(encoding="utf-8"))
    if bad:
        raise PermissionError(f"candidate uses forbidden names {sorted(bad)}; use its arguments")

    frame = demo_frame() if demo else load_modelling_frame()
    if frame[TARGET].isna().any():
        raise ValueError("target has NaN; impute or drop missing rows in load_modelling_frame()")

    preds, baselines, actuals, seconds = [], [], [], []
    for start in origins(frame, test_days):
        history = frame[frame.index < start]
        day = frame[(frame.index >= start) & (frame.index < start + HORIZON)]
        if history.empty or day.empty:
            raise ValueError(f"not enough data around origin {start}")
        started = time.perf_counter()
        pred = call_candidate(history, day.drop(columns=[TARGET]), candidate, log)
        seconds.append(time.perf_counter() - started)
        if not pred.index.equals(day.index):
            raise ValueError("candidate must return predictions indexed exactly like `test`")
        preds.append(pred)
        baselines.append(seasonal_naive(history[TARGET], day.index, SEASON))
        actuals.append(day[TARGET])

    actual, pred, base = (pd.concat(x) for x in (actuals, preds, baselines))
    if base.isna().any():
        raise ValueError("baseline has gaps: history is missing whole weeks before the test days")
    model, baseline = regression_metrics(actual, pred), regression_metrics(actual, base)
    return {
        "metric_mae": model["mae"],
        "baseline_mae": baseline["mae"],
        "skill_vs_baseline": skill_score(model["mae"], baseline["mae"]),
        "rmse": model["rmse"],
        "bias": model["bias"],
        "n_origins": float(test_days),
        "n_test": float(len(actual)),
        "max_fit_seconds": max(seconds),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--demo", action="store_true", help="use synthetic data")
    ap.add_argument("--log", type=Path, help="write candidate output and the result block here")
    args = ap.parse_args()
    log = args.log.open("w", encoding="utf-8") if args.log else None
    try:
        results = run(demo=args.demo, log=log or subprocess.DEVNULL)
        lines = ["---", "status: ok"] + [
            f"{k}: {v:.0f}" if k.startswith("n_") else f"{k}: {v:.6f}" for k, v in results.items()
        ]
        code = 0
    except Exception as exc:  # report every failure in the same grep-able format
        lines = ["---", "status: crash", f"error: {type(exc).__name__}: {exc}"]
        code = 1
    block = "\n".join(lines)
    print(block)
    if log:
        log.flush()
        log.write(block + "\n")
        log.close()
    return code


if __name__ == "__main__":
    sys.exit(main())
