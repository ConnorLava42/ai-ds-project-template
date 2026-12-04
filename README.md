# Project Title

![CI](https://github.com/ConnorLava42/REPO_NAME/actions/workflows/ci.yml/badge.svg)

**One sentence: the question this project answers, in plain English.**

<!-- Hero figure: the single chart that tells the story. -->
<!-- ![Headline result](reports/figures/hero.png) -->

## Headline result
<!-- e.g. "LightGBM cut next-day GB demand MAE by 23% vs. a seasonal-naive baseline (812 MW to 625 MW)." -->

## Why it matters
<!-- 2-3 sentences of energy / business context. -->

## Data
| Source | What | Licence / attribution |
|---|---|---|
| | | |

## Approach
<!-- 4-6 bullets. Full experiment log: docs/EXPERIMENTS.md -->
-

## Reproduce it
Requires [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/ConnorLava42/REPO_NAME && cd REPO_NAME
uv sync
uv run python -m project_name.<fetch_module>   # downloads raw data to data/raw/
uv run poe check                               # lint + tests
```

## Project structure
```
├── src/project_name/   reusable code: data sources, features, models, evaluation
├── notebooks/          narrative analysis (jupytext .py pairs)
├── scripts/            one-off and CLI scripts
├── tests/              pytest suite (runs in CI)
├── docs/               spec, plan, data dictionary, experiment log, decisions
├── data/               raw / interim / processed (gitignored, rebuilt from code)
└── reports/figures/    generated figures
```

## What I learned / what I'd do next
-

---
<sub>Built with an AI-assisted workflow: see [PLAYBOOK.md](PLAYBOOK.md).</sub>
