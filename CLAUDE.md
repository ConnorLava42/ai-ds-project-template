@AGENTS.md

# Claude Code specifics
- Hooks in `.claude/settings.json` auto-format Python after edits, block reading large data files,
  ask before destructive shell commands, block edits to frozen files, and run `poe check` before
  you finish if any `.py` file changed. If a hook blocks you, follow its message rather than
  working around it.
- Subagents in `.claude/agents/`: `reviewer` (read-only, one review axis: spec or standards),
  `test-runner` (runs the suite, returns only failures), `researcher` (web research, files a cited
  note in `docs/research/`). Use them for those jobs instead of doing them inline.
- Something broken or suspicious: use the `diagnose` skill. Before committing a feature: `audit`.
- Before the user switches task or the context gets long, run the `handoff` skill so a fresh
  session (after `/clear`) can pick up from `docs/PROGRESS.md`.
