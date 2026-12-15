---
name: portfolio-polish
description: Turn a working project into a portfolio piece - README results section, headline figures, model card and a reproducibility check. Use when a milestone with results is finished or before sharing the repo.
disable-model-invocation: true
---
A recruiter spends about a minute on a repo. Optimise that minute.

1. **README.md**, top to bottom:
   - Title + one sentence on the question answered, in plain English (no jargon).
   - The headline result as a number vs. the baseline ("LightGBM cut next-day demand MAE by
     23% vs. seasonal-naive: 812 MW to 625 MW") and ONE hero figure from `reports/figures/`.
   - "Why it matters" (2-3 sentences, energy/business context).
   - Data sources with licences/attribution (from `docs/DATA.md`).
   - Approach in 4-6 bullets; link `docs/EXPERIMENTS.md` for the full log.
   - "Reproduce it": `uv sync` then the exact commands, in order.
   - "What I'd do next" and "What I learned" - short and honest.
2. **Figures**: titles that state the finding, labelled axes with units, readable at README width,
   colour-blind safe. Regenerate from a script, never screenshot. Read each image to check it.
3. **Model card** (`docs/MODEL_CARD.md`) if there is a model: intended use, data, metrics on
   held-out data, known failure modes (e.g. clock-change days, extreme weather), limitations.
4. **Reproducibility check**: in a fresh clone or worktree, follow the README's reproduce steps
   exactly; fix anything that breaks. `uv run poe check` must pass.
5. **Plain writing**: run every paragraph you wrote for humans (README, model card, PR) through
   `plain-writing.md` in this folder. Numbers beat adjectives.
6. **Hygiene**: no secrets, no data files, notebook outputs stripped, no dead code or TODOs left
   in `src/`, repo description and topics suggested for GitHub (`uk-energy`, `forecasting`, ...).
