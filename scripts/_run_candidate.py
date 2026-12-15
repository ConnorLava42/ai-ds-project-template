"""Runs one candidate call in its own process. Used by scripts/evaluate.py; not run by hand.

    python _run_candidate.py <candidate.py> <workdir> <target> <seed>

Reads workdir/train.parquet (history, target included) and workdir/test.parquet (features
only), calls fit_predict, writes workdir/preds.parquet. This process never holds test targets.
"""

from __future__ import annotations

import importlib.util
import random
import sys
from pathlib import Path

import numpy as np
import pandas as pd


def main() -> int:
    candidate, workdir, target, seed = (
        Path(sys.argv[1]),
        Path(sys.argv[2]),
        sys.argv[3],
        int(sys.argv[4]),
    )
    random.seed(seed)
    np.random.seed(seed)  # noqa: NPY002 - pins any global-RNG use inside the candidate
    spec = importlib.util.spec_from_file_location("candidate", candidate)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    train = pd.read_parquet(workdir / "train.parquet")
    test = pd.read_parquet(workdir / "test.parquet")
    pred = module.fit_predict(train, test, target)
    pred = pd.Series(np.asarray(pred, dtype=float), index=test.index, name="prediction")
    if len(pred) != len(test):
        raise ValueError("fit_predict must return one prediction per test row")
    pred.to_frame().to_parquet(workdir / "preds.parquet")
    return 0


if __name__ == "__main__":
    sys.exit(main())
