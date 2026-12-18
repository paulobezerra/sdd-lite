# Code execution record — 021-unify-feature-and-spec

## T021-01 — Unify spec intake and retire feature dispatch (attempt 1)

- **Kind:** feature task
- **Requirements / task / finding:** S021-01, S021-02, S021-08; T021-01
- **Status:** SUCCESS
- **Agent:** worker
- **Commit:** 2665060
- **Changed paths:** `skills/sdd-lite/SKILL.md`, `agents/openai.yaml`, `commands/spec.md`, `commands/feature.md` (deleted), `templates/spec.md`, `templates/feature.md` (deleted), `guidelines/specification.md` (paths relative to `skills/sdd-lite/`)
- **Checks and results:** `python3 .autopilot/check.py` passed (16 files, 9 commands); `git diff --check` passed; manually traced free-text and backlog intake, ambiguity, preserved backlog, branch and approval and inspected removed dispatch links.
- **Decisions:** D-01 — Keep decision-pending as a temporary technical-choice state while proposed remains the initial approval state. Basis: S021-01 and existing decision workflow. Reason: preserve unresolved option handling without treating a technical choice as approval. Alternatives: removing the pending state.
- **Task review:** orchestrator; passed, zero correction rounds; gate rerun and commit paths reviewed
- **Upstream deficiency:** None
- **Limits:** Other command procedures and public documentation still reflect legacy flow until their later planned tasks.
- **Remaining work / next step:** None.
