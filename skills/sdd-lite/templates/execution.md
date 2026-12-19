# Code execution record — NNN-name

Append one entry for each Code invocation and ID. The orchestrator pre-creates each attempt as `PENDING` (the worker's slot); the worker fills only its own slot, and the entry becomes `SUCCESS` only after the task's acceptance criteria, applicable gates, and task review pass. Keep earlier entries intact. A resumed invocation adds a new attempt for the pending ID. An `all` run ends with one run summary. Do not duplicate approved acceptance text. Entries written before these fields existed stay valid history.

## TNNN-01 — <task or finding title> (attempt 1)

- **Kind:** spec task | bug task | Review correction
- **Requirements / task / finding:** <linked IDs>
- **Status:** PENDING | SUCCESS
- **Agent:** <worker subagent name> | none (orchestrator, user-authorized)
- **Commit:** <7–40 hex commit hash only (e.g. `1a2b3c4`), `wip(...)` hash when PENDING> | none
- **Changed paths:** <actual paths, or `none`>
- **Checks and results:** <commands or manual procedures actually run and their results; include environment limits>
- **Decisions:** D-NN — <decision>. Basis: <requirement/task>. Reason: <why>. Alternatives: <considered, or none>. (one per decision; implementation-level only) | None
- **Task review:** <who reviewed, outcome, correction rounds> | skipped: <reason>
- **Upstream deficiency:** <what is missing and the artifact that must resolve it (Spec or Bug)> | None
- **Limits:** <relevant environment or verification limits, or `None`>
- **Remaining work / next step:** <what remains and how to proceed, or `None`>

## Run summary — <scope, e.g. all NNN> (append once per `all` run, orchestrator only)

- **Scope:** <the invocation scope and target>
- **Agents:** <worker agent(s), reviewer, or `none (orchestrator, user-authorized)`>
- **Tasks:** one line each: `<ID> — SUCCESS | PENDING — <commit hash or none> — attempt N`
- **Pending:** one line per pending task: `<ID> — <upstream need and the artifact that must resolve it, or the blocking ID>` | None
