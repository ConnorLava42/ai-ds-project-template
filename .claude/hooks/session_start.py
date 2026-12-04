"""SessionStart hook: hand the new session a short briefing from docs/PROGRESS.md.

Whatever this prints is added to Claude's context, so a fresh session (or one that was just
compacted or /clear-ed) starts knowing where the last one stopped, without re-reading the repo.
Capped at MAX_LINES to keep it cheap.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(os.environ.get("CLAUDE_PROJECT_DIR", Path.cwd()))
PROGRESS = ROOT / "docs" / "PROGRESS.md"
MAX_LINES = 40


def main() -> int:
    if not PROGRESS.exists():
        return 0
    lines = [ln for ln in PROGRESS.read_text(encoding="utf-8").splitlines() if ln.strip()]
    # Skip the template's placeholder state so an untouched file costs nothing.
    if any("_No sessions yet" in ln for ln in lines):
        return 0
    print("Briefing from docs/PROGRESS.md (written by the last session):")
    print("\n".join(lines[:MAX_LINES]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
