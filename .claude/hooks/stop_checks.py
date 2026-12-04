"""Stop hook: don't let Claude finish while lint or tests are failing.

This is the local "gate" idea from kunchenguid/no-mistakes, applied at the end of every turn:
  - Skips entirely if no Python file has changed (doc edits, questions, research).
  - Skips if the same set of changes already passed (fingerprint cache), so it costs nothing
    on follow-up turns.
  - On failure, exits 2 and sends only the tail of the output back to Claude, keeping the
    token cost of a red build small.
"""

from __future__ import annotations

import contextlib
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(os.environ.get("CLAUDE_PROJECT_DIR", Path.cwd()))
CACHE = ROOT / ".claude" / ".last_green"
TAIL_LINES = 60


def changed_python_files() -> list[Path] | None:
    """Python files that differ from HEAD (incl. untracked). None if not a git repo."""
    try:
        out = subprocess.run(
            ["git", "status", "--porcelain", "--untracked-files=all"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
        ).stdout
    except (OSError, subprocess.CalledProcessError):
        return None
    files = []
    for line in out.splitlines():
        name = line[3:].split(" -> ")[-1].strip().strip('"')
        if name.endswith(".py"):
            files.append(ROOT / name)
    return files


def fingerprint(files: list[Path]) -> str:
    h = hashlib.sha256()
    for f in sorted(files):
        h.update(str(f).encode())
        if f.exists():
            h.update(f.read_bytes())
    return h.hexdigest()


def main() -> int:
    with contextlib.suppress(json.JSONDecodeError):
        json.load(sys.stdin)  # payload not needed, but drain stdin

    files = changed_python_files()
    if files is not None and not files:
        return 0  # nothing Python-related changed this session

    fp = fingerprint(files) if files is not None else None
    if fp and CACHE.exists() and CACHE.read_text().strip() == fp:
        return 0  # these exact changes already passed

    result = subprocess.run(
        [sys.executable, "-m", "poethepoet", "check"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if result.returncode == 0:
        if fp:
            CACHE.write_text(fp)
        return 0

    output = (result.stdout + result.stderr).strip().splitlines()
    tail = "\n".join(output[-TAIL_LINES:])
    print(
        "`uv run poe check` is failing, so the work isn't done yet. Fix the cause (don't skip or "
        f"delete tests to make it pass). Last {TAIL_LINES} lines:\n{tail}",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    sys.exit(main())
