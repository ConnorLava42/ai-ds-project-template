@AGENTS.md

# Claude Code specifics
- Hooks in `.claude/settings.json` auto-format Python after edits, block reading large data files,
  and run `poe check` before you finish if any `.py` file changed. If a hook blocks you, read its
  message and follow it rather than working around it.
- Subagents in `.claude/agents/`: `reviewer` (read-only, checks a diff against docs/SPEC.md),
  `test-runner` (runs the suite, returns only failures), `researcher` (finds data sources and docs,
  returns a short brief with links). Use them for those jobs instead of doing them inline.
- Before the user switches task or the context gets long, run the `handoff` skill so a fresh
  session (after `/clear`) can pick up from `docs/PROGRESS.md`.
