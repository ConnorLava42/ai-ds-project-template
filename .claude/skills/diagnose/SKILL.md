---
name: diagnose
description: Disciplined loop for hard bugs, wrong numbers and slow code - build a red-capable repro first, then ranked hypotheses, then the fix with a regression test. Use when something is broken, failing, suspicious or slow.
effort: high
---
Adapted from Matt Pocock's diagnosing-bugs (github.com/mattpocock/skills, MIT) and pstack's
fix-root-causes principle (github.com/cursor/plugins, MIT).

## 1. Build a feedback loop (most of the work)
Get ONE command that goes red on this exact bug, then shrink it until it's fast and deterministic.
In rough order of preference:
- a failing pytest at the seam where the bug shows (tiny inline DataFrame)
- a script in `scripts/scratch_*.py` that loads the smallest data slice reproducing it and
  `assert`s on the symptom (row count, NaN count, a known value, a timestamp)
- a differential run: same input through the old commit and the new one (`git stash`, or a
  worktree), diff the outputs; automate with `git bisect run` if it regressed

Data bugs usually show up as counts. Assert on shape after every join, duplicated timestamps,
NaNs introduced, rows lost at clock changes, and units (MW vs MWh) before suspecting the model.

Don't start theorising until the command exists and you've seen it go red. If you can't build
one, stop and tell the user what you tried and what you need.

## 2. Minimise
Cut inputs, rows, columns and steps one at a time, rerunning after each, until every remaining
piece is needed for the failure.

## 3. Hypothesise
Write 3-5 ranked, falsifiable hypotheses: "If X is the cause, changing Y makes it disappear."
Show them to the user (they may know one is already ruled out), then continue.

## 4. Probe
One variable per probe. Tag temporary prints `[DEBUG-xxxx]` so cleanup is one grep. For slowness,
time it first (`time.perf_counter`, `%timeit`), then bisect; don't guess.

## 5. Fix at the root
Fix the first place the system did something wrong, not where it surfaced. A guard, `fillna`,
`dropna` or try/except that hides the state is not a fix unless that state is legitimate. Look
for the same fault elsewhere.

## 6. Lock it in
Turn the minimal repro into a regression test, watch it fail, apply the fix, watch it pass,
rerun the original loop. Remove all `[DEBUG-` lines and scratch scripts. Put the confirmed cause
in the commit message, and if it was a data gotcha, add one line to `docs/DATA.md`.
