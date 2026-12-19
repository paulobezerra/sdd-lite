# SDD Lite · Review

**Migration guard (first):** Before reading project configuration, setup, writes, locks, hooks, fetches or branch operations, inspect the project root for `.sdd-lite-migration.json`, `.specs/` and `.sdd-lite/` (including symlinks). If the marker exists, stop and direct the user to `$sdd-lite init` to resume migration. If only `.specs/` exists, stop and direct the user to `$sdd-lite init`. If both roots exist without the marker, stop and direct the user to collision recovery; preserve both roots. A new-only or fresh root proceeds. Never perform setup or other side effects on a rejected layout.

Audit a spec or bug after Code, or re-audit corrections. Resolve the target from ID/context (`.sdd-lite/specs/NNN-name/` or `.sdd-lite/bugs/NNN-name/`; ask if ambiguous) and write `review.md` **inside that folder**. Read `.sdd-lite/project-context.md` (if missing, suggest `$sdd-lite init`), `.sdd-lite/implementation.md`, [workflow](../guidelines/workflow.md), [review](../guidelines/review.md), [quality](../guidelines/quality.md), [template](../templates/review.md), and the folder's artifacts (`spec.md`, `plan.md`, `execution.md` or `bug.md`, `execution.md`). Review records evidence and findings; it never implements corrections, commits, or pushes.

## 1. Fix the audit baseline

1. Compare Plan/Bug criteria, `execution.md`, and the actual diff: treat `execution.md` as evidence, not proof (`SUCCESS` with missing/contradictory evidence is unverified; `PENDING` marks open work). Separate pre-existing changes from spec changes and confirm later approved contract decisions.
2. Inspect branch, `git status --short`, `HEAD`, and remote when accessible; record missing commit, push, or network access as an audit limit (never commit or push).
3. Trace requirement → task criteria → execution claim → code and checks against `observed`/`decided` conventions in `.sdd-lite/implementation.md` (not `assumption` items); verify legacy Plan checkboxes if present.
4. Apply the test-retention rule in [quality](../guidelines/quality.md): retain behavioral tests that survive refactoring; flag passing implementation-only spec tests in the diff as leftovers (never recommend deleting failing or pre-existing tests); verify Code's cleanup log.
5. **Decision audit:** Evaluate every `D-NN`, **Upstream deficiency**, and skipped or cap-ended **Task review** in `execution.md` (skip legacy entries without these fields) per [review](../guidelines/review.md), plus `git branch --list 'poc/*'`, `git log`, and delivery-path diffs for copied/adapted/merged POC code. Record divergences as `P-NN` in "Decision audit".

## 2. Gather evidence

1. **First audit:** run the complete suite, applicable aggregate gates, and focused risk checks. **Later audits:** verify corrections and affected behavior; repeat broad gates only when impact invalidates earlier evidence or creates concrete risk. Record command, result, and environment/date; distinguish current runs, direct observation, inherited earlier evidence, and inference (old/unrun tests are not passes).
2. For failures, record reproduction and effect; for missing evidence, state uncertainty and whether it blocks acceptance (do not assume a defect). Prioritize integrity/security, then contract/predictability.

## 3. Record conclusion

1. Create `review.md` (or update it on re-audit, preserving IDs and historical decisions). Give each `R-NN` finding a stable ID, evidence, impact, smallest sufficient correction, acceptance, and test; record `P-NN` points (source entry, criterion, impact, classification, status); reassess earlier `R-NN`/`P-NN` items against current evidence. Set `Status: complete` only when no `R-NN` or blocking `P-NN` is open; otherwise `corrections pending`.
2. **Never edit Spec, Plan, Bug, or `execution.md`.** Do not ask the user to validate every correction/round. Deliver audit link, conclusion, and checks (and proceed to step 4 for specs; run Code corrections only if explicitly requested).

## 4. Prepare optional spec PR draft

For an unattended Autopilot audit, include a concise delivery summary in `review.md` covering the implemented changes, actual checks and open issues. Do not create or update a per-spec `pr.md`, regardless of the saved manual preference; leave any existing draft untouched. Autopilot commits the Review summary after the audit. The following draft procedure applies only to manual Review.

1. After saving `review.md`, check the existing manual PR-draft preference in project context: accept **Spec PR drafts** or the preserved legacy **Feature PR drafts** label, including localized equivalents, without changing its value. If saved labels conflict, stop draft creation and report the ambiguity; preserve existing files. Only an explicitly saved enabled value on a **spec** audit permits this step; disabled/missing/unresolved values or bug audits leave existing `pr.md` untouched (never ask preferences).
2. Create or refresh `pr.md` **alongside `review.md`** from [the PR template](../templates/pr.md) in the artifact language (even when findings remain), keeping existing `pr.md` context consistent with the audit while fixing stale/contradictory claims. Include copyable title, delivered changes, actual check results (distinguishing failed/skipped/unverified and current vs. inherited), open issues, and sibling link to `review.md`.
3. Save `review.md` first and verify `pr.md` is readable before editing so a write failure leaves any prior draft intact. On failure, keep `review.md` complete, report the exact `pr.md` path and error, and allow retry without rerunning passed checks. Deliver links to `review.md` and `pr.md` (or the failed draft path and remaining action).
