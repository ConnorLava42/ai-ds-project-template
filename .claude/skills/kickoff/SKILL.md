---
name: kickoff
description: Start a new project from this template - interview the user, then write docs/SPEC.md and docs/PLAN.md. Run once at the start, before any code.
disable-model-invocation: true
---
Goal: turn a project idea into a written spec and a milestone plan, so every later session
builds from the same definition of done.

1. Read `docs/SPEC.md` and `docs/PLAN.md` (they're templates). If `$ARGUMENTS` is given, treat it
   as the starting idea.
2. Interview the user. Ask multiple-choice questions where you can, 2-4 at a time, and keep going
   until you could fill every section of the spec. Cover:
   - the question the project answers, and who would care (an energy-sector hiring manager?)
   - data sources (if unsure, delegate to the `researcher` subagent; check access, licence,
     resolution, history length)
   - target variable, forecast horizon / granularity, evaluation metric and the baseline to beat
   - what the finished portfolio piece looks like (README with figures? dashboard? write-up?)
   - what is explicitly out of scope
   - their time budget and how much they want to learn by hand vs. delegate
3. Push back once if the scope is too big for the time budget; propose a smaller v1.
4. Write `docs/SPEC.md`. Then write `docs/PLAN.md` as 3-6 milestones, each small enough for one
   or two sessions and each ending in something checkable (a test, a figure, a metric in
   `docs/EXPERIMENTS.md`). Milestone 1 is always "data in, profiled, documented in docs/DATA.md".
5. Run `uv run python scripts/init_project.py <package_name>` if the package is still called
   `project_name`, and fill the title and one-liner in `README.md`.
6. Finish by telling the user to `/clear` and start milestone 1 in a fresh session.
