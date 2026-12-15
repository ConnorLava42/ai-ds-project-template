"""PreToolUse hook (Bash|PowerShell): pause before destructive commands.

Adapted from gstack's /careful (github.com/garrytan/gstack) and Matt Pocock's
git-guardrails-claude-code (github.com/mattpocock/skills), both MIT. Rewritten in Python so it
needs no jq and behaves the same on Windows (Git Bash) and Linux/macOS.

Two tiers, like gstack:
  ask  - Claude Code shows you the command and the reason; you approve or refuse.
  deny - blocked outright: force-push to main, wiping / or home, disk wipes, changing files
         listed in .claude/frozen-paths (or that list itself).

Best effort, not a security boundary: string matching can't see commands built at runtime.
Quoted text (commit messages, echo arguments) is ignored, so it can't trigger false alarms.
"""

from __future__ import annotations

import json
import os
import re
import sys
from fnmatch import fnmatch
from pathlib import Path

ROOT = Path(os.environ.get("CLAUDE_PROJECT_DIR", Path.cwd())).resolve()
FROZEN_FILE = ROOT / ".claude" / "frozen-paths"
FROZEN_LIST = ".claude/frozen-paths"

# Recursive deletes of these (relative to the repo) never need a prompt.
SCRATCH = re.compile(
    r"^(\.venv|__pycache__|\.pytest_cache|\.ruff_cache|build|dist|data/interim|"
    r"scripts/scratch_[^/]*|reports/figures/tmp|experiments/run\.log)(/|$)"
)
HOME_OR_ROOT = {"/", "/*", "~", "~/", "~/*", "$HOME", "$HOME/", "${HOME}", "${HOME}/", "$HOME/*"}
MUTATING = re.compile(
    r"\b(sed\s+-i|perl\s+-[a-z]*i|tee|mv|cp|rm|rmdir|unlink|truncate|chmod|"
    r"git\s+(checkout|restore|rm|mv)|remove-item|del|set-content|out-file|move-item)\b",
    re.IGNORECASE,
)
REDIRECT_TARGET = re.compile(r"(?:\d?>>?|&>>?|>\|)\s*([^\s;|&<>]+)")
FORCE = re.compile(r"(\s-f\b|\s--force(?!-with-lease)\b|\s\+\S)")
DISK_WIPE = re.compile(r"\b(mkfs|format-volume|clear-disk)\b|\bdd\b.*\bof=/dev/")


def strip_quoted(text: str) -> str:
    return re.sub(r"'[^']*'|\"(?:\\.|[^\"\\])*\"", "''", text)


def norm(word: str) -> str:
    """Repo-relative posix path for a path-like word; other words come back unchanged."""
    word = word.strip("'\"")
    if word.startswith("/") or re.match(r"^[A-Za-z]:[\\/]", word):
        try:
            return Path(word).resolve().relative_to(ROOT).as_posix()
        except (ValueError, OSError):
            return word
    return word.removeprefix("./")


def frozen_patterns() -> list[str]:
    if not FROZEN_FILE.exists():
        return []
    lines = FROZEN_FILE.read_text(encoding="utf-8").splitlines()
    return [ln.strip() for ln in lines if ln.strip() and not ln.startswith("#")] + [FROZEN_LIST]


def is_frozen(word: str, patterns: list[str]) -> bool:
    path = norm(word)
    return any(fnmatch(path, p) for p in patterns)


def rm_targets(segment: str) -> list[str] | None:
    """Targets of a recursive rm, or None if the segment isn't one."""
    words = segment.split()
    if "rm" not in words:
        return None
    args = words[words.index("rm") + 1 :]
    flags = [a for a in args if a.startswith("-")]
    recursive = any(
        f == "--recursive" or (not f.startswith("--") and "r" in f.lower()) for f in flags
    )
    return [a for a in args if not a.startswith("-")] if recursive else None


def is_scratch(target: str) -> bool:
    if target.startswith(("/tmp/", "/var/tmp/")) and ".." not in target:
        return True
    rel = norm(target)
    return ".." not in rel.split("/") and not rel.startswith("/") and bool(SCRATCH.match(rel))


def changes_frozen(seg: str, patterns: list[str]) -> bool:
    if any(is_frozen(m.group(1), patterns) for m in REDIRECT_TARGET.finditer(seg)):
        return True
    mutating = MUTATING.search(seg)
    if not mutating:
        return False
    words = seg.split()
    if mutating.group(0).lower() == "cp":
        words = words[-1:]  # cp only writes its destination
    return any(is_frozen(w, patterns) for w in words)


def asks_for(seg: str, targets: list[str] | None) -> list[str]:
    low = seg.lower()
    checks = [
        (bool(targets) and not all(is_scratch(t) for t in targets),
         f"recursive delete of {' '.join(targets or [])}"),
        (bool(re.search(r"\bgit\s+push\b", low))
         and (bool(FORCE.search(seg)) or "--force-with-lease" in low),
         "force-push rewrites remote history"),
        (bool(re.search(r"\bgit\s+reset\b.*--hard\b", low)), "git reset --hard discards work"),
        (bool(re.search(r"\bgit\s+clean\b.*\s-[a-z]*f", low)), "git clean -f deletes files"),
        (bool(re.search(r"\bgit\s+(checkout|restore)\b.*\s(\.|\*|:/)(\s|$)", seg)),
         "discards uncommitted changes across the tree"),
        (bool(re.search(r"\bgit\s+branch\b.*\s(-D|--delete\s+--force|-d\s+-f|-df)\b", seg)),
         "git branch -D deletes an unmerged branch"),
        (bool(re.search(r"\bgit\s+stash\s+(drop|clear)\b", low)), "drops stashed work"),
        (bool(re.search(r"\bgit\s+(filter-branch|filter-repo)\b|\breflog\s+expire\b", low)),
         "rewrites history"),
        (bool(re.search(r"\bremove-item\b.*\s-r(ecurse)?\b|\b(rd|rmdir)\s+/s\b|\bdel\s+/s\b", low)),
         "recursive delete"),
        (bool(MUTATING.search(seg)) and any(norm(w).startswith("data/raw") for w in seg.split()),
         "data/raw is immutable source data"),
    ]  # fmt: skip
    return [reason for hit, reason in checks if hit]


def decide(command: str) -> tuple[str, str] | None:
    text = strip_quoted(command.replace("\\\n", " "))
    patterns = frozen_patterns()
    asks: list[str] = []
    for segment in re.split(r"&&|\|\||;|\n|\|", text):
        seg = segment.strip()
        if not seg:
            continue
        targets = rm_targets(seg)
        pushes = re.search(r"\bgit\s+push\b", seg.lower())
        if pushes and FORCE.search(seg) and re.search(r"\b(main|master)\b", seg):
            return (
                "deny",
                "Blocked: force-push to main. If you really mean it, run it yourself.",
            )
        if targets and any(t.strip("'\"") in HOME_OR_ROOT for t in targets):
            return "deny", "Blocked: recursive delete of / or your home folder."
        if DISK_WIPE.search(seg.lower()):
            return "deny", "Blocked: disk wipe."
        if patterns and changes_frozen(seg, patterns):
            return "deny", (
                "Blocked: this changes a frozen file (listed in .claude/frozen-paths, the fixed "
                "judge for the current experiment run) or the list itself. Only the human "
                "unfreezes it."
            )
        asks += asks_for(seg, targets)
    if asks:
        return "ask", "Destructive command: " + "; ".join(dict.fromkeys(asks)) + "."
    return None


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0
    command = (payload.get("tool_input") or {}).get("command") or ""
    verdict = decide(command)
    if verdict is None:
        return 0
    decision, reason = verdict
    print(
        json.dumps(
            {
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": decision,
                    "permissionDecisionReason": reason,
                }
            }
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
