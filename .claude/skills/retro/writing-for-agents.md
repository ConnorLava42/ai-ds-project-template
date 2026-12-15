# Writing for agents

Condensed from Matt Pocock's writing-for-agents skill (github.com/mattpocock/skills, MIT).

- **Every always-loaded line costs on every turn.** AGENTS.md lines and skill descriptions are
  always in context. Keep them to pointers: what the material is and when to reach it.
- **Descriptions trigger skills.** Put the key use case first, one trigger per distinct case,
  and drop synonyms that rename the same case.
- **Steps end in a checkable criterion.** "Every column in DATA.md has a unit" is checkable;
  "understand the data" isn't. Vague criteria invite stopping early.
- **Disclose, don't sprawl.** Inline what every run needs; move what only some runs need into a
  file in the skill folder and point to it.
- **One source of truth.** Don't restate what `pyproject.toml`, `--help` or the folder layout
  already says. Cache only what can't be looked up: conventions, reasons, gotchas.
- **Say what to do, not what to avoid.** A prohibition puts the unwanted behaviour in context.
  State the target behaviour; keep a "never" only for hard guardrails, paired with the alternative.
- **Use words the model already knows.** "tracer bullet", "red", "baseline", "leakage" carry
  meaning in one token; a coined term costs a definition.
- **Prune.** Delete lines that no longer change behaviour. Adding feels safe and removing feels
  risky, which is how instruction files rot.
