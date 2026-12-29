# Bundle the deterministic CLI inside the skill

## Context and Problem Statement

Mechanical steps (ID allocation, scaffolding, branches, validation, approval commits, index, evidence) were to move from the agent to a tool, which adds the first executable code to the skill, with security and public contract impact (item 007).

## Considered Options

- A bundled standard-library script at `skills/sdlc-lite/scripts/sdlc.py`
- A separate installable CLI package outside the skill (`sdlc` on `PATH`)

## Decision Outcome

The bundled script: it keeps single-command installation, has no version skew between instructions and CLI, and removes manual variation in the approval commits. Accepted tradeoff: only the local SkillSpector gate is verified before merge; a remote audit alert after publishing is a follow-up bug, with the separate package as fallback.
