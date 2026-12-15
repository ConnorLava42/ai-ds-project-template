---
name: open-pr
description: Gate, audit, commit and open a pull request whose body records the checks that ran - a local version of the no-mistakes and gstack ship pipelines.
disable-model-invocation: true
---
(Named `open-pr` because Claude Code's bundled `/ship` takes precedence over a project `ship` skill.)

Run the gates in order. Stop at the first that fails, fix it (or ask the user if the fix changes
intent), and restart from that gate. Keep a note of every command you run and its one-line
result: it becomes the PR's check record.

1. **Branch**: if on `main`, create `feat/<slug>` (or `fix/`, `exp/`, `docs/`).
2. **Checks**: delegate to the `test-runner` subagent. Must be PASS. If the change touches a model,
   also run `uv run poe evaluate` and note `metric_mae` and `skill_vs_baseline`.
3. **Audit**: run the `audit` skill against `main`. Fix verified mechanical findings yourself;
   bring any that change behaviour to the user. Re-run step 2 after fixes.
4. **Docs**: `docs/PROGRESS.md` (run the `handoff` skill), `docs/EXPERIMENTS.md`, and for
   user-visible results `README.md` reflect the change.
5. **Commit**: Conventional Commits (`feat:`, `fix:`, `exp:`, `docs:`), one logical change per
   commit; stage named files, not `-A`. Never commit data, `.env` or notebook outputs.
6. **Push + PR**: if `git remote -v` shows a `no-mistakes` remote, `git push no-mistakes` and let
   its pipeline open the PR. Otherwise `git push -u origin HEAD`, then `gh pr create` with a body
   that follows `.github/pull_request_template.md`:
   - what changed and why (link the SPEC requirement or PLAN milestone)
   - evidence: the metric vs baseline, a figure, or before/after output
   - check record: each gate's command and result, the audit verdicts
   - merge risk: low / medium / high, and the one thing a reviewer should look at
7. **Report**: branch, commits, PR link, audit verdicts.
