# Keep one five-section execution record per item folder

## Context and Problem Statement

Code needed a minimal handoff to review with a schema that tools can fill, across several tasks and correction runs (item 005).

## Considered Options

- One `execution.md` per folder with five fixed sections, earlier attempts preserved by Git
- Append-only entries per task attempt, each repeating the five fields

## Decision Outcome

One record per folder: fewer tokens, one authoritative handoff, and no concurrent write conflicts because only the session agent writes it. Accepted tradeoff: superseded states of criteria, deviations, and pending items live in Git history.
