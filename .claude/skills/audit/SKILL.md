---
name: audit
description: Two-axis review of changes since a commit or branch - Spec (does it do what docs/SPEC.md and the plan asked?) and Standards (repo rules, code smells, ML methodology) - run as parallel fresh-context reviewers, keeping only findings backed by evidence. Use before committing a feature or opening a PR.
argument-hint: "[base ref, default main]"
---
Adapted from Matt Pocock's code-review (two axes, parallel sub-agents;
github.com/mattpocock/skills, MIT) and pstack's interrogate (only findings proven by a run
survive; github.com/cursor/plugins, MIT). Named `audit` because `/review` is built into Claude Code.

1. **Pin the base.** `$ARGUMENTS` or `main`. Check `git rev-parse <base>` resolves and
   `git diff --merge-base <base> --stat` plus `git ls-files --others --exclude-standard` show
   changes. Stop here if the diff is empty.
2. **Spawn two `reviewer` subagents in parallel**, each with a fresh context:
   - `axis: spec` - give it the base ref, `docs/SPEC.md`, the relevant `docs/PLAN.md` milestone or
     `docs/plans/` file.
   - `axis: standards` - give it the base ref, `AGENTS.md`, `.claude/rules/`, `docs/GLOSSARY.md`.
3. **Verify.** For each "must fix", rerun the evidence it cites (the command, the test, the line).
   Keep it if the failure reproduces and breaks intent; drop it otherwise, noting why.
4. **Report** the two axes separately (don't merge or rerank them):

```
## Spec      (verdict, then verified findings with file:line and evidence)
## Standards (verdict, then verified findings with file:line and evidence)
Dropped: <n> findings that didn't reproduce
```

Then offer to fix the mechanical findings. Ask before any fix that changes behaviour the user
asked for.
