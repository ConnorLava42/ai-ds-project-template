"""Token-cheap profile of a tabular data file.

    uv run poe profile data/raw/demand_2024.csv
    uv run poe profile data/raw/prices.parquet --rows 3

Prints ~40 lines whatever the file size, so an agent (or you) can understand a dataset
without loading it into a chat. Supports csv/tsv, parquet, feather, json/jsonl, xlsx.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

READERS = {
    ".csv": pd.read_csv,
    ".tsv": lambda p: pd.read_csv(p, sep="\t"),
    ".parquet": pd.read_parquet,
    ".feather": pd.read_feather,
    ".json": pd.read_json,
    ".jsonl": lambda p: pd.read_json(p, lines=True),
    ".xlsx": pd.read_excel,
    ".xls": pd.read_excel,
}


def load(path: Path) -> pd.DataFrame:
    reader = READERS.get(path.suffix.lower())
    if reader is None:
        sys.exit(f"Unsupported file type: {path.suffix} (supported: {', '.join(READERS)})")
    return reader(path)


def try_datetime(s: pd.Series) -> pd.Series | None:
    if pd.api.types.is_datetime64_any_dtype(s):
        return s
    is_text = s.dtype == object or pd.api.types.is_string_dtype(s)
    if is_text and any(k in str(s.name).lower() for k in ("date", "time", "period_start")):
        parsed = pd.to_datetime(s, errors="coerce", utc=True)
        if parsed.notna().mean() > 0.9:
            return parsed
    return None


def profile(df: pd.DataFrame, path: Path, rows: int, max_cols: int) -> str:
    out: list[str] = []
    mb = path.stat().st_size / 1e6
    out.append(f"# {path.name}  ({mb:,.2f} MB on disk, {df.shape[0]:,} rows x {df.shape[1]} cols)")
    out.append(f"memory: {df.memory_usage(deep=True).sum() / 1e6:,.1f} MB")

    cols = list(df.columns[:max_cols])
    if df.shape[1] > max_cols:
        out.append(f"(showing first {max_cols} of {df.shape[1]} columns; use --max-cols)")

    out.append("\n## Columns: dtype | null% | unique | summary")
    for c in cols:
        s = df[c]
        null_pct = s.isna().mean() * 100
        nunique = s.nunique(dropna=True)
        dt = try_datetime(s)
        if dt is not None and dt.notna().any():
            summary = f"{dt.min()} -> {dt.max()}"
        elif pd.api.types.is_numeric_dtype(s) and s.notna().any():
            summary = f"min {s.min():.4g}, median {s.median():.4g}, max {s.max():.4g}"
        else:
            top = s.value_counts(dropna=True).head(3)
            summary = ", ".join(f"{str(k)[:20]!r} ({v})" for k, v in top.items())
        out.append(f"- {c}: {s.dtype} | {null_pct:.1f}% | {nunique:,} | {summary}")

    dup = df.duplicated().sum()
    out.append(f"\nduplicate rows: {dup:,}")

    with pd.option_context("display.width", 160, "display.max_columns", max_cols):
        out.append(f"\n## head({rows})\n{df[cols].head(rows).to_string()}")
    return "\n".join(out)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("path", type=Path)
    ap.add_argument("--rows", type=int, default=5)
    ap.add_argument("--max-cols", type=int, default=30)
    args = ap.parse_args()
    if not args.path.exists():
        sys.exit(f"No such file: {args.path}")
    print(profile(load(args.path), args.path, args.rows, args.max_cols))


if __name__ == "__main__":
    main()
