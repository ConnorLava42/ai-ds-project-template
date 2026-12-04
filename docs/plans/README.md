# Execution plans

For work that's big or risky (a new data pipeline, a model refactor, anything touching several
modules), write a plan here before coding: `NN-short-name.md`. Ask Claude:

> Read docs/SPEC.md and the code involved. Write docs/plans/03-feature-pipeline.md: goal,
> steps as a checklist, the test or command that proves each step works, risks, and what's
> out of scope. Don't write code yet.

Review and edit the plan yourself (this is where your judgment matters most), then start a
**fresh session** to implement it step by step. Keep a `## Decision log` at the bottom of the
plan for changes of course. Move finished plans to `docs/plans/done/`.

Pattern borrowed from the `.agent/exec-plans/` convention in kunchenguid/no-mistakes and
OpenAI's ExecPlans: a plan should let someone with no chat history pick up the work.
