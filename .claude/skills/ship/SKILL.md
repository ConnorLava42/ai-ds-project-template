---
name: ship
description: Gate, review, commit and open a PR for the current work - a lightweight local version of the no-mistakes pipeline.
disable-model-invocation: true
---
Run these gates in order. Stop at the first one that fails, fix it (or ask the user if the
fix changes intent), and restart from that gate.

1. **Branch**: if on `main`, create `feat/<short-slug>` (or `fix/`, `exp/`, `docs/`).
2. **Checks**: delegate to the `test-runner` subagent. Must be PASS.
3. **Review**: delegate to the `reviewer` subagent. Fix every "Must fix" item yourself if it is
   mechanical. If a fix would change behaviour the user asked for, show them the finding and ask.
   Re-run step 2 after fixes.
4. **Docs**: make sure `docs/PROGRESS.md` (run the `handoff` skill), `docs/EXPERIMENTS.md` and,
   for user-visible results, `README.md` reflect the change.
5. **Commit**: Conventional Commits (`feat: ...`, `fix: ...`, `exp: ...`, `docs: ...`). One
   logical change per commit; split if needed. Never commit data files, `.env`, or notebook outputs.
6. **Push + PR**: if the user has set up no-mistakes (`git remote -v` shows a `no-mistakes`
   remote), push with `git push no-mistakes` and let its pipeline open the PR. Otherwise
   `git push -u origin HEAD` then `gh pr create --fill` with the body from
   `.github/pull_request_template.md`.
7. Report: branch, commits, PR link, and the reviewer's verdict.
