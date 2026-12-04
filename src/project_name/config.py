"""Project paths and settings. Import these instead of hard-coding paths anywhere."""

from __future__ import annotations

import os
from pathlib import Path

PROJ_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJ_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"  # immutable, as downloaded
INTERIM_DATA_DIR = DATA_DIR / "interim"  # cleaned / joined intermediates
PROCESSED_DATA_DIR = DATA_DIR / "processed"  # model-ready
EXTERNAL_DATA_DIR = DATA_DIR / "external"  # third-party reference data

MODELS_DIR = PROJ_ROOT / "models"
REPORTS_DIR = PROJ_ROOT / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"

RANDOM_SEED = int(os.environ.get("RANDOM_SEED", "42"))


def load_dotenv(path: Path = PROJ_ROOT / ".env") -> None:
    """Minimal .env loader (KEY=VALUE lines) so secrets never live in code."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))
