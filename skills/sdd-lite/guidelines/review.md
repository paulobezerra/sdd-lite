# Review guidelines

Review audits delivered behavior, diffs, and execution evidence against validated Spec/Plan or `bug.md`; it never redoes Code or rewrites historical decisions.

## Audit principles and findings

- Verify task criteria and `execution.md` claims against code, diff, and checks (`SUCCESS` alone is not proof; failed/unrun gates stay pending). Verify legacy Plan task checkboxes if used. Follow [quality.md](quality.md) for first-audit vs. re-audit gates.
- Distinguish direct observation, current test results, inherited earlier evidence, and inference; record commands and environment. Do not treat missing evidence as a proven defect—state the uncertainty and acceptance impact.
- Inspect branch, commit, diff, and remote only to the extent verifiable (missing publication is an audit limit; never commit or push). Prioritize data integrity and security, then API/HTTP contracts, compatibility, and maintainability.
- Use one `review.md` per folder with stable IDs (`R-NN`), evidence, impact, smallest sufficient correction, acceptance, and verification. Re-audit in the same file, preserving IDs and history without editing Spec, Plan, or Bug.

## Decision audit (`P-NN`)

Audit every `D-NN`, Upstream deficiency, and skipped or capped task review in `execution.md` (ignore legacy entries lacking these fields) against Spec/Plan/Bug acceptance and scope, `observed`/`decided` conventions in `.sdd-lite/implementation.md`, and Spec business criteria:

- **Blocking:** conflicts with acceptance criteria, `observed`/`decided` conventions, or business criteria; any business/technology decision in `execution.md`; or delivery code copied, adapted, or merged from a `poc/…` branch.
- **Non-blocking:** disagrees only with an `assumption` or non-binding guidance.
- **Closure:** Review cannot be `complete` while any blocking `P-NN` is open; close via `code` (`P-NN`) or the upstream stage, then re-audit in `review.md` without editing `execution.md` or other artifacts.

## PR draft evidence invariants

During unattended Autopilot Review, record the changes, check results and open issues in `review.md` for the runner to commit; never create or update a per-spec `pr.md`, irrespective of the manual preference. Preserve an existing draft.

When the saved **Spec PR drafts** or preserved legacy **Feature PR drafts** preference is enabled, manual spec Review owns `pr.md` beside `review.md` (using [the PR template](../templates/pr.md) in the configured artifact language). A disabled, unresolved or missing value leaves any existing draft untouched; conflicting saved values require clarification. Never claim an aggregate gate passed because separate focused checks passed after it failed, never imply local simulations proved external behavior, and never treat the draft as approval, commit, push, or remote PR creation.
