---
name: grill-me
description: Interview the user relentlessly about a plan, design or modelling decision until every branch is resolved. Use for "grill me" or before committing to a non-trivial plan.
disable-model-invocation: true
argument-hint: "[the plan or decision]"
---
Adapted from Matt Pocock's grilling skill (github.com/mattpocock/skills, MIT).

Interview the user until you reach a shared understanding of `$ARGUMENTS` (or the plan in the
current conversation). Map it as a design tree: every decision branches into the decisions that
depend on it.

Work in rounds. The frontier is every decision whose prerequisites are already settled. Ask the
whole frontier in one round, numbered, each with your recommended answer, worded so "yes" accepts it:

```
Q1 - <title>: <question; options if useful>
-> Recommended: <answer and one-line reason>
```

A question that depends on another open question waits for a later round. After each round,
recompute the frontier from the answers.

Facts are your job: if a question needs something from the repo, the data or the web, look it up
(or send a subagent) instead of asking. Decisions are the user's.

Done when the frontier is empty: every branch visited, every fact checked, nothing silently
assumed. Then summarise the decisions in 5-10 lines and ask whether to record them in
`docs/DECISIONS.md` or a plan in `docs/plans/`. Don't start implementing.
