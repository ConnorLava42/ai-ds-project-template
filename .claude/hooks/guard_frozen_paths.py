"""PreToolUse hook (Edit|Write|MultiEdit|NotebookEdit): block edits to frozen files.

The idea comes from gstack's /freeze (github.com/garrytan/gstack, MIT) and from Karpathy's
autoresearch, where the evaluation code is a neutral judge the agent may not touch.

List paths or globs, relative to the repo root, one per line in `.claude/frozen-paths`:

    scripts/evaluate.py
    src/*/evaluation.py

The `hillclimb` skill writes this file when a run starts and the human deletes it afterwards.
The file is gitignored: freezing is a per-checkout, per-run decision.
"""

from __future__ import annotations

import json
import os
import sys
from fnmatch import fnmatch
from pathlib import Path

ROOT = Path(os.environ.get("CLAUDE_PROJECT_DIR", Path.cwd())).resolve()
FROZEN_FILE = ROOT / ".claude" / "frozen-paths"


def main() -> int:
    if not FROZEN_FILE.exists():
        return 0
    try:
        payload = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0
    tool_input = payload.get("tool_input") or {}
    file_path = tool_input.get("file_path") or tool_input.get("notebook_path")
    if not file_path:
        return 0
    try:
        rel = Path(file_path).resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return 0  # outside the repo

    lines = FROZEN_FILE.read_text(encoding="utf-8").splitlines() + [".claude/frozen-paths"]
    for line in lines:
        pattern = line.strip()
        if pattern and not pattern.startswith("#") and fnmatch(rel, pattern):
            print(
                f"Blocked: {rel} is frozen by `.claude/frozen-paths` (pattern `{pattern}`). "
                "It is the fixed judge for the current run; improve the candidate instead. "
                "Only the human unfreezes it.",
                file=sys.stderr,
            )
            return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
