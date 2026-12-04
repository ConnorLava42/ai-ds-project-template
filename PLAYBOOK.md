# Playbook: getting the most out of AI on a data science project

This template is a starting point for portfolio projects built with Claude Code (it also works
with Codex, Cursor and other agents that read `AGENTS.md`). It packages ideas from:

| Source | Idea taken |
|---|---|
| [kunchenguid/no-mistakes](https://github.com/kunchenguid/no-mistakes) | Nothing gets published until it passes local gates; automated review sorts findings into "auto-fix" vs. "needs a human"; agent guidance lives in `AGENTS.md` + exec plans. Here: Stop-hook gate, `reviewer` agent, `/ship`. |
| [Claude Code best practices](https://code.claude.com/docs/en/best-practices) | Short `CLAUDE.md`, only what the code can't tell the agent. Give it a check to run. Rules that can't bend go in hooks/deny rules, not prose. `/clear` between tasks. |
| [obra/superpowers](https://github.com/obra/superpowers) | Brainstorm -> spec -> plan -> build with tests -> review, with one human approval before building. Here: `/kickoff`, `docs/PLAN.md`, `experiment`, `reviewer`. |
| [github/spec-kit](https://github.com/github/spec-kit) | A persistent spec ("constitution") every task is built and checked against. Here: `docs/SPEC.md`. |
| [Cookiecutter Data Science](https://cookiecutter-data-science.drivendata.org/) | `data/raw -> interim -> processed`, logic in a package, notebooks thin. |
| OpenAI ExecPlans / harness repos | Plans written so a session with zero chat history can continue. Here: `docs/plans/`, `docs/PROGRESS.md`. |

---

## 1. One-time machine setup

```bash
# uv (Python + env manager). Windows PowerShell:
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
# Claude Code and GitHub CLI: see their install pages, then
gh auth login
```

With uv you don't need to create or activate a venv yourself: `uv sync` builds `.venv` and
`uv run <cmd>` always uses it. (The `uv venv ... && .venv\Scripts\activate` routine still works
if you want an activated shell for Jupyter.)

Optional, pick what you'll actually use (each adds a little to every session's context):
- **Usage tracking:** `/usage` inside Claude Code shows where tokens went this session/week.
  For history across sessions: `npx ccusage@latest daily` (reads local logs, nothing uploaded).
- **no-mistakes** (the repo you found): install per its README, then in a project run
  `no-mistakes init`. `/ship` detects it and pushes through its pipeline instead of straight to GitHub.
- **Superpowers plugin** (`/plugin marketplace add obra/superpowers-marketplace`, then
  `/plugin install superpowers@superpowers-marketplace`): a fuller brainstorm/plan/TDD methodology.
  It overlaps with `/kickoff` and `handoff`; use one approach per project, not both.

## 2. Start a new project (5 minutes)

1. Once: publish this folder as a template repo.
   ```bash
   cd ai-ds-project-template
   git init && git add -A && git commit -m "Initial template"
   gh repo create ai-ds-project-template --public --source . --push
   gh repo edit --template
   ```
   Then for each new project:
   `gh repo create my-project --template ConnorLava42/ai-ds-project-template --public --clone`
2. `cd my-project && uv sync && uv run pre-commit install`
3. `claude` then `/kickoff <your idea>`. It interviews you and writes `docs/SPEC.md` and
   `docs/PLAN.md`, and renames the package. Review both files yourself; this is the highest-leverage
   ten minutes of the project.
4. `/clear`, then start milestone 1 with a specific prompt (see section 4).

## 3. What's in the box

| File | What it does | Why |
|---|---|---|
| `AGENTS.md` (+ `CLAUDE.md` importing it) | ~40 lines: commands, data rules, definition of done | Loaded every turn, so kept tiny; works for any agent |
| `.claude/settings.json` -> permissions | Pre-approves `uv run`, git reads/commits; asks before push; denies `.env` and edits to `data/raw/` | Fewer prompts, hard guarantees where they matter |
| `hooks/session_start.py` | Shows the top of `docs/PROGRESS.md` to every new session | Resume after `/clear` without re-exploring the repo |
| `hooks/guard_large_reads.py` | Blocks reading data files > 100 KB or bulky `.ipynb`; points to the profiler | The single biggest token sink in data work |
| `hooks/format_python.py` | `ruff format` + `ruff --fix` after every edit | Zero tokens spent on style |
| `hooks/stop_checks.py` | Won't let Claude finish while `poe check` fails; skips if no `.py` changed or already green; returns only the last 60 lines | The no-mistakes "gate", run locally, cheaply |
| `agents/reviewer.md` | Fresh-eyes, read-only review vs. SPEC incl. leakage/units checks | A reviewer that didn't write the code |
| `agents/test-runner.md` | Haiku runs the suite, returns failures only | Noisy output stays out of your main context, on a cheap model |
| `agents/researcher.md` | Web research -> 300-word brief with links | Search results don't flood the main session |
| `skills/kickoff` `/ship` `/portfolio-polish` | Manual-only workflows (you type them) | Side-effectful or once-per-project |
| `skills/explore-data`, `experiment`, `handoff`, `uk-energy-data` | Claude loads them when relevant | Only the one-line description costs tokens until used |
| `rules/notebooks.md`, `rules/src-and-tests.md` | Load only when touching those paths | Path-scoped instead of bloating AGENTS.md |
| `scripts/profile_data.py` | ~40-line summary of any CSV/parquet/xlsx | Understand a 2 GB file for ~1k tokens |
| `src/project_name/timeutils.py` | GB settlement period -> UTC, clock-change safe (tested) | Example module + the bug every UK energy project hits |
| `docs/*` | SPEC, PLAN, PROGRESS, DATA, EXPERIMENTS, DECISIONS | Memory that survives `/clear` and impresses reviewers |
| CI + pre-commit | `uv run poe check` on every PR; nbstripout; large-file guard | Same check locally, in hooks and in CI |

## 4. The working loop

```
fresh session ─► briefing from PROGRESS.md ─► specific prompt ─► Claude builds + runs checks
      ▲                                                                   │
      │                                       Stop hook: red? keep going ◄┘
      │                                                                   │ green
   /clear ◄── handoff (PROGRESS.md) ◄── reviewer subagent / ship ◄────────┘
```

**One session = one task.** A good prompt names the files, the behaviour and how to check it:

> Implement `src/uk_demand/sources/neso.py` with `fetch(start, end)` for the historic demand
> dataset (see the uk-energy-data skill). Cache raw CSVs to data/raw/neso/. Add a parser test on
> a 10-row fixture. Done when `uv run poe check` passes.

Steering: `Esc` stops Claude mid-step; `/rewind` rolls back code and/or conversation; after two
failed corrections, `/clear` and write one better prompt instead of a third correction.

**Before building something big**, ask for a plan in `docs/plans/` (no code), edit it yourself,
then implement it in a fresh session. **Before committing**, `have the reviewer check this against
SPEC.md`, or run `/ship` for the whole gate -> review -> commit -> PR pipeline.

## 5. Spending fewer tokens (without getting worse results)

Every request re-sends the whole conversation, so most savings come from **what's in context**,
not from shorter prompts.

1. **`/clear` between unrelated tasks.** Free, and the next task stops paying for the last one.
   The `handoff` skill + SessionStart hook make this painless.
2. **Never let raw data or notebook JSON into context.** Enforced by the read guard; use
   `poe profile` and small scripts that print aggregates. Notebooks live as `.py` (jupytext) and
   are committed with outputs stripped (nbstripout).
3. **Keep always-loaded text short.** `AGENTS.md` under ~60 lines; procedures go in skills
   (only the description loads until used); path rules in `.claude/rules/`. If you've corrected
   Claude on the same thing twice, add one line, not a paragraph.
4. **Use effort and model deliberately.** Default (medium) for normal work. `/effort low` for
   brainstorming, renames and quick back-and-forth. `/effort high` for leakage hunts, subtle bugs,
   timezone logic. `ultrathink` in a single prompt for one hard question. Haiku for simple
   subagents (`test-runner` already uses it).
5. **Subagents for noise and fresh eyes, not "better answers".** They cost their own tokens. Use
   them to keep long output (test runs, web searches) out of the main thread, or for independent
   review. Ask for short replies (the bundled agents cap their length).
6. **Give Claude a check to run.** A failing test it can see costs far less than three rounds of
   you describing what's wrong. Ask for evidence (command + output), not "all tests pass".
7. **Turn off MCP servers you aren't using** (`/mcp`). Their tool definitions load every turn.
8. **Mind the prompt cache.** It lasts about an hour on a subscription. After a long break in a
   big session, a fresh session from `PROGRESS.md` is usually cheaper than continuing.
9. **Measure.** `/usage` shows usage by skill, subagent and MCP server and flags patterns like
   long context or cache misses. Check it after your first couple of projects and trim whatever
   isn't earning its cost.

## 6. Agents and parallel work

- **Worktrees:** `claude -w feature-name` starts a session in its own checkout, so two tasks
  can't collide (e.g. one session builds the fetcher while another writes the README).
  `.worktreeinclude` copies your `.env` in.
- **Writer / reviewer:** one session writes, a second (fresh) session reviews the diff. Same idea
  as the `reviewer` agent, stronger for big changes.
- **Competing approaches:** for a modelling decision, run two worktrees with two approaches and
  compare their `docs/EXPERIMENTS.md` rows.
- **Unattended runs:** `claude -p "<task>" --max-turns 20` for scripted jobs (e.g. refresh data
  and re-run the baseline). Before leaving anything unattended: it knows what done looks like,
  can check its own work, can only touch what it should, has a turn/spend cap, and a human
  approves the result.

## 7. Using AI without hollowing out the portfolio

The repo is evidence of *your* skills, and interviewers will ask "why did you choose X?".

- Make the key decisions yourself (target, metric, validation scheme, features) and record them
  in `docs/DECISIONS.md`. That file doubles as interview prep.
- Ask Claude to explain non-obvious code it wrote, then write one module per project by hand.
- Read every figure and every number in the README yourself before publishing.
- Be upfront: the README footer says the project used an AI-assisted workflow. That's a skill
  employers want; pretending otherwise is a risk.

## 8. Evolving the template

When something in a project works well (a fetcher pattern, a new skill, a hook), copy it back
into the template repo. Prune too: if a rule or hook never fires or is only a preference,
delete it. Every line in `AGENTS.md` should earn its place.
