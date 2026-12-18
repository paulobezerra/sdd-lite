# SDD Lite · Bug

**Migration guard (first):** Before reading project configuration, setup, writes, locks, hooks, fetches or branch operations, inspect the project root for `.sdd-lite-migration.json`, `.specs/` and `.sdd-lite/` (including symlinks). If the marker exists, stop and direct the user to `$sdd-lite init` to resume migration. If only `.specs/` exists, stop and direct the user to `$sdd-lite init`. If both roots exist without the marker, stop and direct the user to collision recovery; preserve both roots. A new-only or fresh root proceeds. Never perform setup or other side effects on a rejected layout.

Short flow for a **pinpoint bug**: `Bug → Code → Review` (`.sdd-lite/bugs/NNN-name/bug.md`, `execution.md`, `review.md`). Read `.sdd-lite/project-context.md` (if missing, suggest `$sdd-lite init`), `.sdd-lite/implementation.md`, [workflow](../guidelines/workflow.md), [quality](../guidelines/quality.md), and [template](../templates/bug.md). Never add spec/plan files or explore beyond the suspected area. End after Bug unless Code was explicitly requested and its gates pass.

## 1. Pinpoint triage

All 4 criteria must hold:
1. Existing behavior contradicts a clear expectation (spec, test, docs, or obvious invariant)—no new product decision.
2. Cause is local (one area, a few files).
3. Fix needs no public contract change (API, schema, events, CLI), no data migration, and no design-alternative choice (needing a POC fails this).
4. Does not hide a missing capability, security/data-integrity redesign, or cross-cutting refactor.

If any fails, stop, name the failed criterion, and recommend `$sdd-lite spec` (if the user insists, follow workflow's exception rule and record it in `bug.md` **Notes**). Ask only minimum reproduction details if vague; point to an open Review finding if it already covers the bug.

## 2. Minimal diagnosis

1. Locate the failing path cheaply (search symptom, read relevant function/tests, run safe failing test/command from project-context; never read the whole repo).
2. Establish **root cause** with file/line evidence (separate verified facts, assumptions, and unverified items; never stop at the symptom).
3. Define the **smallest fix** and what must stay unchanged (contracts, data, passing tests). Include same-root-cause occurrences or note them out of scope. If diagnosis reveals broader scope/contract/design alternatives, stop and recommend `spec` with your findings.

## 3. Branch, write, readiness gate

1. **ID & branch:** Use supplied ID/folder or next free `NNN` in `.sdd-lite/bugs/` (preserve existing files). Check workspace state; create `fix/NNN-name` from freshly fetched `origin/<declared-branch>` (declared in `.sdd-lite/project-context.md`; ask if missing, never infer or use a stale ref if unreachable; reuse if existing) and record it in `bug.md`.
2. **Task contract:** Fill `bug.md` from the template: problem, reproduction, root cause, smallest fix + invariants, and tasks (usually `BNNN-01`; add more only if independently verifiable), each with given/when/then acceptance, failing-first regression test (or justified manual/env check if untestable automatically), and focused project-context gate.
3. **Readiness & status:** In **Fix**, name any needed credentials/permissions (never secret values) or write `None`. List unresolved questions in **Open decisions**. `bug.md` cannot become `approved` while **Open decisions** is not `None`, a decision is unresolved, or Fix omits needed credentials/permissions (on an approval request with blockers, list them and keep `Status: open`). Product/scope/design decisions fail triage and go to `spec`. Keep `Status: open` until explicit user approval (changes only `Status` to `approved`). Deliver link, branch, root cause, task list, and open questions; never fix, commit, or start Code.

## 4. Next

`$sdd-lite code BNNN-01 agent=<name>` runs the task (`execution.md`), and `$sdd-lite review <ID>` audits it (`review.md`). Any Code upstream deficiency returns here to update and re-approve `bug.md`.
