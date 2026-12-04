"""Rename the template's placeholder package to your project's name.

    uv run python scripts/init_project.py uk_demand_forecast

Renames src/project_name/ and replaces the `project_name` placeholder in code, config and docs.
Run it once, right after creating a repo from the template. Safe to re-run (no-op if done).
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLACEHOLDER = "project_name"
TEXT_SUFFIXES = {".py", ".toml", ".md", ".yml", ".yaml", ".json", ".cfg", ".txt"}
SKIP_DIRS = {".git", ".venv", "data", "models", "node_modules", "__pycache__"}


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    name = sys.argv[1].strip().lower().replace("-", "_")
    if not re.fullmatch(r"[a-z][a-z0-9_]*", name):
        sys.exit(f"'{name}' isn't a valid Python package name (letters, digits, underscores).")

    old_pkg = ROOT / "src" / PLACEHOLDER
    if not old_pkg.exists():
        print(f"Nothing to do: src/{PLACEHOLDER} doesn't exist (already initialised?).")
        return

    changed = 0
    for path in ROOT.rglob("*"):
        if any(part in SKIP_DIRS for part in path.relative_to(ROOT).parts):
            continue
        if path == Path(__file__).resolve() or not path.is_file():
            continue
        if path.suffix not in TEXT_SUFFIXES:
            continue
        text = path.read_text(encoding="utf-8")
        if PLACEHOLDER in text:
            path.write_text(text.replace(PLACEHOLDER, name), encoding="utf-8")
            changed += 1

    old_pkg.rename(ROOT / "src" / name)
    print(f"Renamed package to '{name}' and updated {changed} files.")
    print("Next: `uv sync` (refreshes the install), then `uv run poe check`.")


if __name__ == "__main__":
    main()
