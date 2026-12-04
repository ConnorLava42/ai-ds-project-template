---
name: handoff
description: Write the current state of work to docs/PROGRESS.md so a fresh session can continue without the conversation history. Use before /clear, at the end of a work session, or when switching task.
---
Rewrite the top of `docs/PROGRESS.md` (keep the file under ~60 lines; move older entries to
the "History" section as one line each, and drop history older than ~10 entries).

The top section must let a fresh session start working within one minute:

```
## Current state (<date>)
**Milestone:** <name from docs/PLAN.md> - <x of y tasks done>
**Last done:** 1-3 bullets, with file paths
**Next step:** the single next concrete action, phrased as a prompt the user could paste
**Open questions / blockers:** bullets, or "none"
**Gotchas learned:** anything that cost time and would bite again (also consider whether it
belongs permanently in AGENTS.md - only if it would apply to every future task)
**Verify with:** the exact command(s) that show the current state is green
```

Also tick finished items in `docs/PLAN.md`. Don't describe things a session can read from the
code or `git log`. Then tell the user it's safe to `/clear`.
