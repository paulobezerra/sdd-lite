# Validation and quality gates

Consult `.specs/project-context.md` (commands, limits) and `.specs/implementation.md` (conventions) before running checks; never assume tools/services exist. Plan defines task acceptance, focused tests, and gates.

## Tests and implementation checks

- **TDD & characterization:** Write a failing test first for new/corrected behavior; characterize existing behavior before refactoring; refactor with tests green. Keep behavioral tests that fail when protected behavior changes and pass through behavior-preserving refactoring (prefer unit tests for business rules, E2E for main client paths, lowest proving level otherwise). Before completing a feature task, delete passing implementation-only tests added by that feature (per diff), keep failing/pre-existing tests, and log deletions in `execution.md`.
- **Scope & boundaries:** Run focused tests for changed behavior and directly test affected boundaries (domain invariants, persistence/transactions, API/auth, client flows with app active, deployment). Review diffs after writing formatters and keep broad formatting separate from functional changes. Check schema changes against existing data and deployment paths.

## Stage gates and evidence

- **Code:** Run the task's Plan checks and risk-justified checks (complete suite/aggregate gate optional unless required by the task or concrete risk; never report a Review-reserved check as passed). The **task review** re-runs the task's gate before `SUCCESS`. Resolve implementation blockers via a contract-compliant `D-NN` alternative—never weaken, skip, or exclude tests/gates; route missing business/tech decisions or unapproved credentials as an **Upstream deficiency** (`PENDING`).
- **First Review:** Run the complete suite and applicable aggregate quality gates after checking task evidence and boundaries; record failures/limits rather than calling unrun gates passed.
- **Later Reviews:** Verify corrections and regressions proportionally; repeat the complete suite/aggregate gate when impact invalidates earlier evidence or creates concrete doubt. Preserve valid first-audit evidence and label it as earlier evidence.
- **Gate rules:** Aggregate gates do not replace focused checks (if an aggregate gate includes the full suite, one run satisfies both). Never add artificial exclusions, suppressions, or implementation-mirroring tests; keep file-writing checks separate from verification gates; never silently omit a validated Plan gate.

| Change | Additional expected evidence |
|---|---|
| HTTP/Auth contract | Positive/negative payloads, auth, authorization, CSRF, rate limit, session; API docs in sync. |
| Persistence/migration | Integration test with existing data and failure/concurrency; migration status without DB reset. |
| Client application | Active-app flow and error checks (E2E for main paths; lowest proving level elsewhere). |
| Deployment/configuration | Config validation and representative isolated smoke test (e.g., TLS behind proxy for `Secure` cookies). |
| Documentation/guidelines only | Links, examples, command consistency, diff, applicable gates, and recorded limits. |

Record checks **actually run**, results, environment, and limits; distinguish product failures from environment blocks and follow repo retry rules. A failing gate blocks completion/acceptance; an unrun test is not a pass (state residual risk and whether it blocks). Do not repeat passed gates without a change or concrete doubt. Code pre-creates each `execution.md` entry as `PENDING`, keeps prior attempts intact, resumes interrupted/implementation-pending IDs first (upstream-deficiency `PENDING` blocks only dependents; see [workflow](workflow.md)), and sets `SUCCESS` only after all criteria, gates, and task review pass.
