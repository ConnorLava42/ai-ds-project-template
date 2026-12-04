"""PostToolUse hook (Edit|Write): format and autofix any Python file Claude just touched.

Deterministic formatting means Claude never spends tokens on style, and reviews never
argue about it. Silent on success; never blocks.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0

    file_path = (payload.get("tool_input") or {}).get("file_path")
    if not file_path or Path(file_path).suffix != ".py" or not Path(file_path).exists():
        return 0

    ruff = [sys.executable, "-m", "ruff"]
    subprocess.run([*ruff, "format", "--quiet", file_path], check=False)
    subprocess.run(
        [*ruff, "check", "--fix", "--unfixable", "F401", "--quiet", "--exit-zero", file_path],
        check=False,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
