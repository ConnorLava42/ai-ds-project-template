"""Model-ready dataset. Implement `load_modelling_frame` in milestone 1 or 2.

`scripts/evaluate.py` (the judge) calls it, so its output contract matters:
  - a DataFrame with a sorted, tz-aware UTC DatetimeIndex at a fixed frequency
  - one column named `TARGET`, plus any feature columns known at forecast time
"""

from __future__ import annotations

import pandas as pd

TARGET = "target"


def load_modelling_frame() -> pd.DataFrame:
    """Load the processed, model-ready frame from data/processed/."""
    raise NotImplementedError(
        "No dataset yet. Implement load_modelling_frame() in src/project_name/dataset.py "
        "(read from PROCESSED_DATA_DIR), or run `uv run poe evaluate --demo` to try the harness."
    )
