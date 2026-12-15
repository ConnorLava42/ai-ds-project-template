---
name: kickoff
description: Start a new project from this template - challenge the idea, grill the user to a shared understanding, choose an approach, then write docs/SPEC.md, docs/PLAN.md and docs/GLOSSARY.md. Run once at the start, before any code.
disable-model-invocation: true
argument-hint: "[your project idea]"
---
Turn an idea into a spec and plan that every later session builds and reviews against. No code
in this skill: the output is documents and one decision.

Combines gstack's office-hours builder mode (premise challenge, alternatives with an approval
gate; github.com/garrytan/gstack, MIT) with Matt Pocock's grilling rounds
(github.com/mattpocock/skills, MIT).

## 1. Context
Read `docs/SPEC.md`, `docs/PLAN.md`, `docs/GLOSSARY.md` and `docs/research/README.md`. Treat
`$ARGUMENTS` as the starting idea.

## 2. Find the exciting version
Ask, one at a time, skipping any the idea already answers:
- What's the most interesting version of this? What would make an energy-sector reader say "whoa"?
- Who will you show it to (a hiring manager, a community, a blog post), and what should they
  understand within one minute of opening the repo?
- What existing work is closest, and how will yours differ?

## 3. Search before building
Delegate to the `researcher` subagent: what has already been done on this question (blogs,
papers, GitHub, Kaggle), which datasets exist (access, licence, resolution, history), and what
baselines and metrics people report. Its notes land in `docs/research/`. Look for the angle the
obvious approach misses; if you find one, name it.

## 4. Challenge the premises
State 3-5 numbered premises ("NESO demand data goes back to 2009 at half-hourly resolution",
"day-ahead is the horizon that matters to a trader", ...). Ask whether they hold; revise and
re-confirm any the user rejects. Facts you can look up are your job, not the user's.

## 5. Grill to a shared understanding
Map the open decisions as a tree. Each round, ask every decision whose prerequisites are settled,
numbered, each with your recommended answer, worded so "yes" accepts it:

```
Q1 - <title>: <question, with options if useful>
-> Recommended: <answer and one-line reason>
```

Cover: target and horizon, granularity, train/test scheme, metric and baseline, data sources,
deliverable (README figures, dashboard, write-up), out of scope, time budget, and what the user
wants to learn by hand. Continue until no open decisions remain.

## 6. Choose an approach (approval gate)
Present 2-3 approaches: **minimal** (smallest thing that answers the question), **ideal** (best
long-term shape), and optionally **lateral** (a different framing). For each: summary, effort
(S/M/L), risk, pros/cons, what it reuses. Recommend one. **Stop until the user picks.** If the
scope is too big for their time budget, say so once and propose a smaller v1.

## 7. Write it down
- `docs/SPEC.md`: every section filled, from the agreed decisions.
- `docs/PLAN.md`: 3-6 milestones, each one or two sessions long and ending in something
  checkable (a test, a figure, a row in `docs/EXPERIMENTS.md`). M1 is always "data in, profiled,
  documented in docs/DATA.md". If a model is involved, a milestone fills in `docs/program.md` and
  runs `/hillclimb`.
- `docs/GLOSSARY.md`: add the project's own terms (target name, units, horizons) to the seeded
  energy terms.
- `docs/DECISIONS.md`: the chosen approach and why the others lost.
- Run `uv run python scripts/init_project.py <package_name>` if the package is still called
  `project_name`; fill the title and one-liner in `README.md`.

Finish by telling the user to review SPEC.md themselves, `/clear`, and start M1 in a fresh session.
