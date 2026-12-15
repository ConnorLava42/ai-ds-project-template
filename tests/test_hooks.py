"""The safety hooks are code too: these cases pin their decisions."""

import importlib.util
import json
from pathlib import Path

import pytest

HOOKS = Path(__file__).resolve().parents[1] / ".claude" / "hooks"


def load_hook(name, root, monkeypatch):
    monkeypatch.setenv("CLAUDE_PROJECT_DIR", str(root))
    spec = importlib.util.spec_from_file_location(name, HOOKS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def repo(tmp_path):
    (tmp_path / ".claude").mkdir()
    return tmp_path


def decision(guard, command):
    verdict = guard.decide(command)
    return verdict[0] if verdict else None


@pytest.mark.parametrize(
    ("command", "expected"),
    [
        ("uv run poe check", None),
        ("git push -u origin feat/x", None),
        ("git restore experiments/candidate.py", None),
        ("git branch -d merged", None),
        ("rm -rf .venv build dist", None),
        ("rm -rf /tmp/scratch", None),
        ("rm results.tsv", None),
        ('git commit -m "rm -rf data/raw > notes; force push main"', None),
        ("git push --force origin main", "deny"),
        ("git push origin main --force", "deny"),
        ("git push origin +main", "deny"),
        ("rm -rf ~", "deny"),
        ("rm -rf ~/", "deny"),
        ("rm -rf $HOME", "deny"),
        ("rm -rf /", "deny"),
        ("git push -f origin feat/x", "ask"),
        ("git push --force-with-lease origin feat/x", "ask"),
        ("git reset --hard HEAD~1", "ask"),
        ("git clean -fd", "ask"),
        ("git checkout -- .", "ask"),
        ("git checkout HEAD -- .", "ask"),
        ("git restore --source=HEAD~3 .", "ask"),
        ("git branch -D old", "ask"),
        ("git stash drop", "ask"),
        ("rm -rf src", "ask"),
        ("rm --recursive src", "ask"),
        ("rm -rf /build", "ask"),
        ("rm -rf data/interim/../raw", "ask"),
        ("rm -f data/raw/x.csv", "ask"),
        ("Remove-Item -Recurse -Force C:\\proj", "ask"),
    ],
)
def test_bash_guard_without_frozen_files(repo, monkeypatch, command, expected):
    assert decision(load_hook("guard_bash", repo, monkeypatch), command) == expected


@pytest.mark.parametrize(
    ("command", "expected"),
    [
        ("uv run python scripts/evaluate.py --demo > experiments/run.log", None),
        ("uv run poe evaluate --log experiments/run.log", None),
        ("cat src/pkg/evaluation.py", None),
        ("cp scripts/evaluate.py /tmp/judge_copy.py", None),
        ("echo x >scripts/evaluate.py", "deny"),
        ("sed -i s/a/b/ src/pkg/evaluation.py", "deny"),
        ("sed -i s/a/b/ {root}/scripts/evaluate.py", "deny"),
        ("rm .claude/frozen-paths", "deny"),
        ("cp /tmp/x.py scripts/evaluate.py", "deny"),
        ("git checkout HEAD~1 -- tests/test_evaluation.py", "deny"),
    ],
)
def test_bash_guard_protects_frozen_files(repo, monkeypatch, command, expected):
    (repo / ".claude" / "frozen-paths").write_text("scripts/*\nsrc/*/evaluation.py\ntests/*\n")
    guard = load_hook("guard_bash", repo, monkeypatch)
    assert decision(guard, command.format(root=repo)) == expected


@pytest.mark.parametrize(
    ("relpath", "blocked"),
    [
        ("scripts/evaluate.py", True),
        ("src/pkg/evaluation.py", True),
        (".claude/frozen-paths", True),
        ("experiments/candidate.py", False),
    ],
)
def test_edit_guard(repo, monkeypatch, capsys, relpath, blocked):
    (repo / ".claude" / "frozen-paths").write_text("scripts/*\nsrc/*/evaluation.py\n")
    guard = load_hook("guard_frozen_paths", repo, monkeypatch)
    payload = json.dumps({"tool_input": {"file_path": str(repo / relpath)}})
    monkeypatch.setattr("sys.stdin", __import__("io").StringIO(payload))
    assert (guard.main() == 2) is blocked


def test_edit_guard_is_inactive_without_a_frozen_list(repo, monkeypatch):
    guard = load_hook("guard_frozen_paths", repo, monkeypatch)
    assert guard.main() == 0
