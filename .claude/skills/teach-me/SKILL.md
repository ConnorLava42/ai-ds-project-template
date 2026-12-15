---
name: teach-me
description: Teach the user a concept from this project (a model, a metric, a pandas technique, an energy-market idea) using their own code and data, with retrieval practice and a learning record. Use for "teach me", "explain how X works so I could do it myself", or interview prep.
disable-model-invocation: true
argument-hint: "[what to learn]"
---
Inspired by Matt Pocock's teach skill (github.com/mattpocock/skills, MIT). The aim is storage
strength, not the feeling of understanding: the user should be able to explain and rebuild this
without you, in an interview.

1. Read `docs/learning/` (create it if missing) to see what the user already knows, and the
   project code where `$ARGUMENTS` shows up.
2. Ask one question to place them: what they already know, and why they want this (a project
   decision, an interview, curiosity).
3. Ground facts in primary sources (library docs, papers, official data docs); delegate lookups
   to the `researcher` subagent. Don't teach from memory where it could be stale.
4. Teach one small idea at a time, tied to their project ("this is why `seasonal_naive` uses
   history only"). Use a tiny runnable example in `scripts/scratch_learn_*.py` they run themselves.
5. Retrieval practice: after each idea, ask them to predict an output, explain it back, or write
   the next line. Correct gently, then move on. Mix in one question on something from an earlier
   learning record.
6. Stop at 2-4 ideas per session. Write `docs/learning/NNNN-<topic>.md`: what was covered, the
   key insight in their words, common mistakes, one exercise to redo in a week, and links.
7. Offer an "interview question" version: one question a hiring manager might ask about this,
   and the points a strong answer would hit.
