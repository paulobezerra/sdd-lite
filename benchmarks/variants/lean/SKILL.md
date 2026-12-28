---
name: sdd-lite
description: "Lightweight spec-driven development workflow for any project. Commands: init, backlog, spec, plan (optional), bug, code, review (optional), doc. Use when the user invokes $sdd-lite or /sdd-lite <command>."
license: MIT
allowed-tools: Read Write Edit Glob Grep Bash(python3:*) Bash(git:*)
---

# SDD Lite

Deliver at the level of other spec-driven tools without their bureaucracy.

Take the first word after `sdd-lite` as the command, read **only** `commands/<command>.md` (paths relative to this skill's directory), and follow it. The rest is the user's ID or context. Commands: `init`, `backlog`, `spec`, `plan`, `bug`, `code`, `review`, `doc`. With no command or an unknown one, list them and ask. Perform only what the user asked.

Flows: `spec → code` for a change, `bug → code` for a pinpoint defect. `review` is optional, on request.

Mechanical steps go through `python3 <skill-dir>/scripts/sdd.py <new|list|check|state|evidence> ...`. It only previews unless `--apply` is passed, so call it once with `--apply`; use `--help` when a flag is unknown.
