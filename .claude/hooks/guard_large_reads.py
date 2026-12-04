"""PreToolUse hook (Read): stop large data files and notebooks being pulled into context.

Reading a 5 MB CSV costs ~1M+ tokens and tells the model almost nothing a 20-line summary
wouldn't. This hook blocks the Read (exit code 2) and tells Claude what to do instead.

Allowed through:
  - small files (under READ_GUARD_KB, default 100 KB)
  - partial reads (Read called with `limit` <= 300 lines)
  - anything that isn't a data/notebook file type
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

DATA_SUFFIXES = {
    ".csv",
    ".tsv",
    ".parquet",
    ".feather",
    ".json",
    ".jsonl",
    ".xlsx",
    ".xls",
    ".pkl",
    ".pickle",
    ".h5",
    ".hdf5",
    ".nc",
    ".zip",
    ".gz",
}
NOTEBOOK_SUFFIX = ".ipynb"
LIMIT_KB = int(os.environ.get("READ_GUARD_KB", "100"))
MAX_PARTIAL_LINES = 300


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0  # never break the session because of a malformed payload

    tool_input = payload.get("tool_input", {}) or {}
    file_path = tool_input.get("file_path")
    if not file_path:
        return 0

    path = Path(file_path)
    suffix = path.suffix.lower()
    if suffix not in DATA_SUFFIXES and suffix != NOTEBOOK_SUFFIX:
        return 0

    limit = tool_input.get("limit")
    if isinstance(limit, int) and limit <= MAX_PARTIAL_LINES:
        return 0

    try:
        size_kb = path.stat().st_size / 1024
    except OSError:
        return 0
    if size_kb <= LIMIT_KB:
        return 0

    if suffix == NOTEBOOK_SUFFIX:
        paired = path.with_suffix(".py")
        hint = (
            f"Read the paired script `{paired}` instead (jupytext percent format, no outputs)."
            if paired.exists()
            else f"Pair it first: `uv run jupytext --to py:percent {path}`, then read the .py."
        )
        msg = f"Blocked: {path.name} is {size_kb:,.0f} KB of notebook JSON (mostly outputs). {hint}"
    else:
        msg = (
            f"Blocked: {path.name} is {size_kb:,.0f} KB. Don't load raw data into context. "
            f"Run `uv run poe profile {path}` for shape, dtypes, nulls, head and ranges, "
            "or write a short script that prints only the aggregates you need. "
            "If you really need raw rows, "
            f"Read again with limit <= {MAX_PARTIAL_LINES}."
        )
    print(msg, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
