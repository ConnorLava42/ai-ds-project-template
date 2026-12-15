"""Append one hillclimb iteration to experiments/results.tsv, reading metrics from the run log.

    uv run python scripts/log_result.py --status keep --hypothesis "add heating degree hours"

Status is keep, discard or crash. For keep, the commit is HEAD (commit before logging).
delta_pct is the change in metric_mae vs. the best kept row so far (negative = better).
Inspired by the results.tsv log in Karpathy's autoresearch and pstack's decision log.
"""

from __future__ import annotations

import argparse
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HEADER = ["iter", "commit", "metric_mae", "skill", "delta_pct", "status", "hypothesis"]


def read_metrics(log: Path) -> dict[str, str]:
    text = log.read_text(encoding="utf-8") if log.exists() else ""
    block = text.rsplit("---", 1)[-1]
    return dict(re.findall(r"^(\w+): (.*)$", block, flags=re.MULTILINE))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--status", required=True, choices=["keep", "discard", "crash", "baseline"])
    ap.add_argument("--hypothesis", required=True)
    ap.add_argument("--log", type=Path, default=ROOT / "experiments" / "run.log")
    ap.add_argument("--tsv", type=Path, default=ROOT / "experiments" / "results.tsv")
    args = ap.parse_args()

    rows = []
    if args.tsv.exists():
        lines = args.tsv.read_text(encoding="utf-8").splitlines()[1:]
        rows = [dict(zip(HEADER, ln.split("\t"), strict=False)) for ln in lines if ln.strip()]

    metrics = read_metrics(args.log)
    ok = metrics.get("status") == "ok" and args.status != "crash"
    mae = float(metrics["metric_mae"]) if ok else None
    kept = [float(r["metric_mae"]) for r in rows if r.get("status") in ("keep", "baseline")]
    best = min(kept) if kept else None
    delta = f"{100 * (mae - best) / best:+.2f}" if mae is not None and best else "-"
    commit = "-"
    if args.status in ("keep", "baseline"):
        commit = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True
        ).stdout.strip()

    row = [
        str(len(rows)),
        commit,
        f"{mae:.6f}" if mae is not None else "0",
        metrics.get("skill_vs_baseline", "0") if ok else "0",
        delta,
        args.status,
        " ".join(args.hypothesis.split()),
    ]
    args.tsv.parent.mkdir(parents=True, exist_ok=True)
    with args.tsv.open("a", encoding="utf-8") as fh:
        if not rows and args.tsv.stat().st_size == 0:
            fh.write("\t".join(HEADER) + "\n")
        fh.write("\t".join(row) + "\n")
    print("\t".join(row))


if __name__ == "__main__":
    main()
