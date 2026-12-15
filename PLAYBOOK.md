# Playbook: getting the most out of AI on a data science project

This template is a starting point for portfolio projects built with Claude Code (it also works
with Codex, Cursor and other agents that read `AGENTS.md`). It packages ideas from:

| Source | Idea taken | Where it lives here |
|---|---|---|
| [kunchenguid/no-mistakes](https://github.com/kunchenguid/no-mistakes) | Nothing is published until local gates pass; review findings split into auto-fix vs. needs-a-human | Stop-hook gate, `/open-pr`, `/audit` |
| [garrytan/gstack](https://github.com/garrytan/gstack) | Challenge the premise and pick between 2-3 approaches before building; destructive-command guard; edit freeze; PRs that carry their own check record | `/kickoff`, `guard_bash.py`, `guard_frozen_paths.py`, PR template |
| [mattpocock/skills](https://github.com/mattpocock/skills) | Grilling rounds with recommended answers; feedback-loop-first debugging; two-axis review; retros that improve the agent's environment; shared glossary; teaching for retention | `/grill-me`, `/kickoff`, `diagnose`, `/audit`, `/retro`, `/teach-me`, `docs/GLOSSARY.md` |
| [cursor/plugins: pstack](https://github.com/cursor/plugins/tree/main/pstack) | Hillclimb loop (one change, one measurement, keep or revert); only findings proven by a run survive; encode lessons as checks, not prose; plain writing | `/hillclimb`, `/audit`, `/retro`, `plain-writing.md` |
| [Andrej Karpathy](https://github.com/karpathy) | autoresearch (human writes `program.md`, agent edits one file, a judge it can't touch); LLM wiki; the neural-net training recipe | `/hillclimb` + `docs/program.md`, `docs/research/`, `experiment`, `explore-data` (section 8) |
| [Claude Code best practices](https://code.claude.com/docs/en/best-practices) | Short `CLAUDE.md`; give the agent a check to run; hard rules in hooks, not prose; `/clear` between tasks | Everywhere |
| [obra/superpowers](https://github.com/obra/superpowers), [github/spec-kit](https://github.com/github/spec-kit) | Spec -> plan -> build with tests -> review, against a persistent spec | `docs/SPEC.md`, `docs/PLAN.md` |
| [Cookiecutter Data Science](https://cookiecutter-data-science.drivendata.org/) | `data/raw -> interim -> processed`, logic in a package, thin notebooks | Folder layout |

Adapted files name their source in their header; licences are in `THIRD_PARTY_NOTICES.md`.

---

## 1. One-time machine setup

```bash
# uv (Python + env manager). Windows PowerShell:
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
# Claude Code and GitHub CLI: see their install pages, then
gh auth login
```

With uv you don't need to create or activate a venv yourself: `uv sync` builds `.venv` and
`uv run <cmd>` always uses it. On Windows, Claude Code runs hooks through Git Bash, which comes
with Git for Windows.

Optional extras. Each installed skill set adds its descriptions to every session in every
project, so add one only when you'll use it:
- **Usage tracking:** `/usage` inside Claude Code shows where tokens went. For history across
  sessions: `npx ccusage@latest daily` (reads local logs, nothing uploaded).
- **no-mistakes:** install per its README, then `no-mistakes init` in a project. `/open-pr`
  detects it and pushes through its pipeline.
- **The full toolkits** behind this template. The template already carries the parts that fit
  data science work, so installing a whole toolkit mostly duplicates skills. Worth it when:
  - **gstack** (`/plugin marketplace add garrytan/gstack`, needs Bun): you build a dashboard or
    web app and want `/qa` testing it in a real browser, or `/office-hours` for a non-DS idea. It
    registers global hooks, including its own destructive-command guard.
  - **Matt Pocock's skills** (`claude plugin install mattpocock-skills@claude-plugins-official`):
    a big refactor (`/improve-codebase-architecture`) or work spanning many sessions (`/wayfinder`,
    `/to-tickets`). Its `handoff`, `tdd`, `code-review`, `retro`, `grill-me` and `teach` overlap
    the template's versions.
  - **pstack** (`/plugin marketplace add cursor/plugins`, then
    `/plugin install pstack@cursor-plugins`): rigorous engineering on larger codebases via
    `/pstack:poteto-mode`. It's built for Cursor; steps that need Cursor-only features are skipped.

## 2. Start a new project (5 minutes)

1. `gh repo create my-project --template ConnorLava42/ai-ds-project-template --private --clone`
2. `cd my-project && uv sync && uv run pre-commit install`
3. `claude` then `/kickoff <your idea>`. It finds the most interesting version of the idea, has
   the `researcher` check what already exists, challenges the premises, grills you through the
   open decisions, makes you pick between 2-3 approaches, then writes `docs/SPEC.md`,
   `docs/PLAN.md` and `docs/GLOSSARY.md` and renames the package. Review SPEC.md yourself: this is
   the highest-leverage ten minutes of the project.
4. `/clear`, then start milestone 1 with a specific prompt (section 4).

## 3. What's in the box

| File | What it does | Why |
|---|---|---|
| `AGENTS.md` (+ `CLAUDE.md` importing it) | ~50 lines: pointers, working principles, commands, data rules, definition of done | Loaded every turn, so kept short; works for any agent |
| `.claude/settings.json` permissions | Pre-approves `uv run`, git reads/commits; asks before push; denies `.env` and edits to `data/raw/` | Fewer prompts, hard guarantees where they matter |
| `hooks/session_start.py` | Shows the top of `docs/PROGRESS.md` to every new session | Resume after `/clear` without re-exploring |
| `hooks/guard_large_reads.py` | Blocks reading data files > 100 KB or bulky `.ipynb`; points to the profiler | The biggest token sink in data work |
| `hooks/guard_bash.py` | Asks before `reset --hard`, `clean -f`, force-push, `rm -r` of non-scratch paths, deleting `data/raw`; blocks force-push to main and wiping `/` or `~` | An agent can't destroy work in one command |
| `hooks/guard_frozen_paths.py` | Blocks edits to anything in `.claude/frozen-paths`, and to that list | Keeps the judge fixed during `/hillclimb` |
| `hooks/format_python.py` | `ruff format` + `ruff --fix` after every edit | Zero tokens spent on style |
| `hooks/stop_checks.py` | Won't let Claude finish while `poe check` fails; skips if nothing changed or already green | The no-mistakes gate, cheaply |
| `agents/reviewer.md` | Read-only review on one axis (spec or standards, incl. leakage and units); findings need evidence | A reviewer that didn't write the code |
| `agents/test-runner.md` | Haiku runs the suite, returns failures only | Noisy output stays out of your context |
| `agents/researcher.md` | Web research -> cited note in `docs/research/` + short brief | Research once, reuse across sessions |
| You type these: `/kickoff` `/grill-me` `/hillclimb` `/open-pr` `/retro` `/teach-me` `/portfolio-polish` | Workflows you start deliberately | Their descriptions cost no context until you run them |
| Claude picks these: `diagnose` `audit` `experiment` `explore-data` `handoff` `uk-energy-data` | Loaded when the task fits | Only a one-line description is always loaded |
| `rules/*.md` | Notebook and src/test rules, loaded only for those paths | Keeps AGENTS.md short |
| `scripts/profile_data.py` | ~40-line summary of any CSV/parquet/xlsx | Understand a 2 GB file for ~1k tokens |
| `scripts/evaluate.py`, `src/*/evaluation.py`, `experiments/candidate.py`, `scripts/log_result.py` | The judge (rolling day-ahead, isolated candidate), its metrics/baseline, the model under test, the run log | `uv run poe evaluate` scores any model the same way |
| `src/project_name/timeutils.py` | GB settlement period -> UTC, clock-change safe | The bug every UK energy project hits |
| `docs/*` | SPEC, PLAN, PROGRESS, DATA, EXPERIMENTS, DECISIONS, GLOSSARY, program, research/ | Memory that survives `/clear` |
| CI + pre-commit | `uv run poe check` on every PR; nbstripout; large-file guard | Same check locally, in hooks and in CI |

## 4. The working loop

```
fresh session ─► briefing from PROGRESS.md ─► specific prompt ─► Claude builds + runs checks
      ▲                                                                   │
      │                                       Stop hook: red? keep going ◄┘
      │                                                                   │ green
   /clear ◄── handoff (PROGRESS.md) ◄──── /audit, then /open-pr ◄─────────┘
```

**One session = one task.** A good prompt names the files, the behaviour and how to check it:

> Implement `src/uk_demand/sources/neso.py` with `fetch(start, end)` for the historic demand
> dataset (see the uk-energy-data skill). Cache raw CSVs to data/raw/neso/. Add a parser test on
> a 10-row fixture. Done when `uv run poe check` passes.

Which skill when:

| Situation | Use |
|---|---|
| A new idea | `/kickoff` |
| A plan or modelling choice you're unsure about | `/grill-me <the plan>` |
| A new dataset | "explore data/raw/x.csv" (`explore-data`) |
| Something broken, a number that looks wrong, slow code | "diagnose ..." (`diagnose`) |
| One model idea to try | "run an experiment: ..." (`experiment`) |
| Many model ideas against one metric | fill `docs/program.md`, then `/hillclimb` |
| Feature finished | "audit this against main" (`audit`), then `/open-pr` |
| End of a session | "hand off" (`handoff`), then `/clear` |
| Something kept going wrong | `/retro` |
| You want to understand it yourself | `/teach-me <topic>` |
| Results are in | `/portfolio-polish` |

Steering: `Esc` stops Claude mid-step; `/rewind` rolls back code and/or conversation; after two
failed corrections, `/clear` and write one better prompt instead of a third correction.

**Before building something big**, ask for a plan in `docs/plans/` (no code), `/grill-me` it,
edit it yourself, then implement it in a fresh session.

## 5. Improving a model while you're away: `/hillclimb`

The loop comes from Karpathy's autoresearch, with stop rules and proof steps from pstack's
hillclimb playbook:

- **You write `docs/program.md`**: the goal, the metric, the noise floor, a stop rule (a target
  AND a minimum number of iterations, so one lucky run doesn't end it), a budget, what may change,
  and ideas to try. You steer the research by editing this file, not the code.
- **The agent edits one file**, `experiments/candidate.py` (`fit_predict(train, test, target)`).
- **The judge is fixed.** `scripts/evaluate.py` scores rolling day-ahead forecasts: for each of
  the last 28 days the candidate gets only the history before that day and the day's features
  (no target), in a fresh process, so it can't see the answers. A static check rejects candidates
  that read files or inspect the interpreter. Results come back as a short `key: value` block
  (`metric_mae:`, `skill_vs_baseline:`). At setup the agent lists the judge, the tests and the data
  in `.claude/frozen-paths`, and hooks block changes to them, so the metric is hard to game. These
  are strong guardrails, not a sandbox: `/audit`'s leakage check on the final candidate is the
  backstop.
- **Each iteration**: one hypothesis that names a mechanism -> edit -> evaluate -> keep (commit)
  only if it beats the noise floor and `poe check` stays green, else `git restore`. Every attempt
  goes in `experiments/results.tsv` via `scripts/log_result.py`, kept or not. The loop needs no
  permission prompts.

Try it before you have data: `uv run poe evaluate --demo` runs the judge on synthetic half-hourly
demand. For a run while you sleep, start it interactively (setup needs you), confirm, and leave
the session open; the budget in program.md stops it. Delete `.claude/frozen-paths` when you've
reviewed the run (only you can). Afterwards, move winning features from the
candidate into `src/` with tests in a normal session, and have `/audit` check for leakage.

## 6. Spending fewer tokens (without getting worse results)

Every request re-sends the whole conversation, so most savings come from **what's in context**,
not from shorter prompts.

1. **`/clear` between unrelated tasks.** The `handoff` skill + SessionStart hook make it painless.
2. **Never let raw data or notebook JSON into context.** Enforced by the read guard; use
   `poe profile` and small scripts that print aggregates. The hillclimb judge keeps the
   candidate's output in `run.log` and prints only a short result block.
3. **Keep always-loaded text short.** User-invoked skills (the `/` ones in section 3) cost nothing
   until run; model-invoked ones cost one description line; path rules load only for their paths.
4. **Shared vocabulary.** `docs/GLOSSARY.md` gives one name per thing, so prompts and answers get
   shorter and less ambiguous.
5. **Research once.** The `researcher` files cited notes in `docs/research/`; later sessions read
   the note instead of searching again.
6. **Use effort and model deliberately.** `/effort low` for brainstorming and quick edits; high
   for leakage hunts and timezone bugs (`diagnose` sets high itself). Haiku for simple subagents.
7. **Subagents for noise and fresh eyes, not "better answers".** They cost their own tokens.
8. **Give Claude a check to run.** A failing test it can see beats three rounds of description.
9. **Turn off MCP servers you aren't using** (`/mcp`), and don't install toolkits you won't use.
10. **Measure.** `/usage` breaks recent usage down by skill, subagent, plugin and MCP server and
    suggests fixes; `/context` shows what fills the current context. Check both after your first
    couple of projects and trim whatever isn't earning its cost.

## 7. Agents and parallel work

- **Worktrees:** `claude -w feature-name` starts a session in its own checkout. `.worktreeinclude`
  copies your `.env` in.
- **Competing approaches:** two worktrees, two hillclimb runs with different `program.md` ideas,
  compare `results.tsv`.
- **Writer / reviewer:** `/audit` runs two fresh reviewers in parallel; for big changes, review in
  a separate session too.
- **Unattended runs:** before leaving anything running, make sure it knows what done looks like,
  can check its own work, can only touch what it should (hooks + frozen paths), has a budget,
  and a human approves the result.

## 8. What to take from Karpathy's GitHub

His recent work is mostly about how to work with LLMs, plus small, readable reference code:

- **autoresearch** (Mar 2026): the agent runs keep-or-revert experiments overnight against a fixed
  metric, steered by a human-written `program.md`. Built into this template as `/hillclimb`. The
  repo itself needs an NVIDIA GPU and trains a small LLM, so read it rather than run it.
- **LLM wiki** (gist, Apr 2026): have the LLM compile sources into linked Markdown once and keep
  it current, instead of re-searching every time. Here: `docs/research/`. Worth doing at a bigger
  scale too: a personal `energy-wiki` repo (raw sources in `raw/`, LLM-written pages in `wiki/`,
  an index) that every project's `researcher` can read.
- **A Recipe for Training Neural Networks** (2019 blog): become one with the data, build the whole
  pipeline with a dumb baseline, overfit, regularise, tune, squeeze. Its order is built into the
  `experiment` and `explore-data` skills and applies to gradient boosting as much as to nets.
- **His notes on LLM coding mistakes** (Jan 2026, turned into the community
  andrej-karpathy-skills guidelines): think before coding, simplest complete solution, surgical
  changes, goal-driven loops. Paraphrased in the "How to work" section of `AGENTS.md`.
- **llm-council**: several models answer, review each other anonymously, and a chair model
  combines them. Useful as a second opinion on a modelling or design decision; it needs an
  OpenRouter key and is a web app, so it's not built in.
- **To learn the ML underneath** (what `/teach-me` can work through with you): micrograd and the
  "Neural Networks: Zero to Hero" lectures (nn-zero-to-hero), then nanoGPT. nanochat is the full
  modern pipeline, best read once the basics click. A from-scratch model in your portfolio, even a
  small one, shows you understand what the libraries do.

## 9. Using AI without hollowing out the portfolio

The repo is evidence of *your* skills, and interviewers will ask "why did you choose X?".

- Make the key decisions yourself (target, metric, validation scheme, features) and record them
  in `docs/DECISIONS.md`. That file doubles as interview prep.
- Use `/teach-me` on anything in your repo you couldn't explain at a whiteboard. Its learning
  records in `docs/learning/` and their interview questions are revision material.
- Write one module per project by hand.
- Read every figure and every number in the README yourself before publishing.
- Be upfront: the README footer says the project used an AI-assisted workflow. That's a skill
  employers want; pretending otherwise is a risk.

## 10. Evolving the template

Run `/retro` at the end of a project or after a frustrating session. It proposes fixes in order of
preference: a check or hook, a script, a skill, and only then a line in `AGENTS.md`. Copy fixes
that apply to every project back into the template repo. Prune too: if a rule or hook never fires,
delete it.
