# Approve with two local commits and an inline frozen contract

## Context and Problem Statement

Approval, states, headers, and `.sdlc/` paths had to be fixed as a public contract for users, agents, and tools (item 004).

## Considered Options

- Commit the finalized artifact as `C1`, stamp it, commit as `C2`, and keep the frozen contract in `guidelines/workflow.md`
- Stamp the approval first and add a standalone `CONTRACT.md`

## Decision Outcome

`C1` then `C2`, contract inline: every commit in history is schema-valid, `git show <C1>:<path>` is the exact text the user reviewed, and there is one source of truth. Accepted tradeoff: about 25 to 30 more lines (about 300 tokens) read per stage.
