---
name: hillclimb
description: Run an autonomous keep-or-revert experiment loop that improves one model metric against a frozen judge, guided by docs/program.md. Use for "hillclimb", "autoresearch", or "improve the model overnight".
disable-model-invocation: true
argument-hint: "[run tag, e.g. dec15]"
---
Sustained, measured improvement of one metric. You own the integrity of the experiment: one
change, one measurement, keep or revert. Never stack untested changes, and never claim a win
you didn't measure.

Adapted from Karpathy's autoresearch (program.md + one editable file + a judge the agent
can't touch) and the hillclimb playbook in pstack (github.com/cursor/plugins, MIT).

Every command in the loop is pre-approved in `.claude/settings.json` or read-only, and none
trips the safety hooks, so the loop runs without permission prompts.

## Setup (with the user present)

1. Read `docs/program.md`, `experiments/candidate.py`, `scripts/evaluate.py` and
   `docs/EXPERIMENTS.md`. If program.md still has placeholder goals or stop rules, fill them in
   with the user first.
2. Branch: `git switch -c hillclimb/<tag>` (tag from `$ARGUMENTS`, else today's date). The branch
   must not already exist. Commit any uncommitted work first, or stop and ask.
3. Prove the judge before trusting it:
   - `uv run poe evaluate --log experiments/run.log` twice: same `metric_mae` both times, or set
     the noise floor in program.md from the spread.
   - Sensitivity: temporarily make the candidate obviously worse (predict the training mean),
     confirm `skill_vs_baseline` goes clearly negative, then
     `git restore experiments/candidate.py`.
   - `uv run poe check` is green (the regression gate).
4. Freeze the judge: create `.claude/frozen-paths` with the "Frozen" list from program.md. From
   now on hooks block any change to those files and to the list itself.
5. Log the baseline:
   `uv run python scripts/log_result.py --status baseline --hypothesis "starting candidate"`
6. Tell the user the baseline, the stop rule and the budget. Confirm before looping.

## The loop

Repeat until the stop rule or budget in program.md is met:

1. Read `experiments/results.tsv`. Pick ONE hypothesis that names a mechanism, grounded in what
   the data and earlier rows show. Prefer the cheapest untried idea with the biggest expected
   effect.
2. Edit `experiments/candidate.py` only.
3. `uv run poe evaluate --log experiments/run.log`. It prints a short result block; the
   candidate's own output stays in the log.
4. `status: crash` -> read the `error:` line, then `tail -n 30 experiments/run.log`. Fix a trivial
   bug (typo, import) and rerun; if the idea itself is broken, log it as `crash` and revert.
5. Keep only if `metric_mae` improves by more than the noise floor AND `uv run poe check` passes
   AND the simplicity rule in program.md holds:
   `git add experiments/candidate.py && git commit -m "exp: <hypothesis> (<delta>%)"`, then
   log with `--status keep`. Otherwise log with `--status discard` and revert:
   `git restore experiments/candidate.py`.
   Logging: `uv run python scripts/log_result.py --status <keep|discard|crash> --hypothesis "<one line>"`
6. On a plateau (3+ discards in a row): change category, combine two near-misses, re-read the
   data profile, or try something more radical. Don't relax the stop rule to meet it, and don't
   stop while cheap untried ideas remain. If truly stuck, stop and say so.

If a result looks too good (a big jump from a small change), assume leakage: check that no
feature uses information from after the forecast origin before keeping it.

## Finish

1. Leave `.claude/frozen-paths` in place: only the user unfreezes (they delete the file).
2. Add one row to `docs/EXPERIMENTS.md` for the whole run: baseline -> final metric, iterations
   (kept / discarded), branch name, and the best idea you'd try next.
3. Ask the `reviewer` subagent (`axis: standards`) to check the final candidate for leakage.

**Reply:** metric and target, baseline -> final with % change, iterations (kept vs discarded),
each kept change on one line, the next idea you'd try, and a reminder to delete
`.claude/frozen-paths`. Promoting winning features into `src/` with tests is a separate,
normal session.
