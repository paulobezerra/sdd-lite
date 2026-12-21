# Review guidelines

Review checks the delivered behavior against the validated Feature, Spec, and Plan, or against `bug.md` for a bug. It reads actual diffs and execution evidence; it does not redo Code or silently repair historical decisions.

## Audit principles

- Check each task's approved criteria and the relevant `execution.md` claims against implementation and applicable checks. A `SUCCESS` status alone is not proof; a failed or unrun applicable gate remains pending. For older Plans that actually use task checkboxes, verify each checkbox against implementation and tests. Follow the first-audit and re-audit gates in [quality.md](quality.md).
- Separate direct observation, test results, inherited earlier evidence, and inference. Record the commands and environment that produced evidence.
- Inspect only the branch, commit, diff, and remote state that can be verified. Missing publication evidence is a limit, not an automatic push request. Review never commits or pushes.
- Prioritize data integrity and security, then HTTP/API contracts, compatibility, and predictable maintenance. Report reproducible conditions and concrete effects.
- Do not call missing evidence a proven defect. State the uncertainty and whether it prevents acceptance.

## Findings and re-audits

Use one `review.md` per feature or bug, inside its folder. Give each finding a stable ID and record evidence, impact, the smallest sufficient correction, acceptance, and a verification method. Re-audit corrections in the same file, preserving IDs and historical decisions while updating status and current evidence. Do not change Feature, Spec, Plan, or Bug during Review.

## Decision audit

Review audits what Code decided, not only what it delivered. Evaluate every `D-NN`, every Upstream deficiency, and every skipped or capped task review in `execution.md` against the Spec and Plan (acceptance and scope), the `observed` and `decided` conventions in `.specs/implementation.md`, and the business criteria in the Feature and Spec. Entries without decision fields are legacy history and need no audit. Each divergence becomes a `P-NN` point in `review.md` with the source entry, the criterion, the impact, and its classification.

- **Blocking:** conflicts with acceptance criteria, an `observed` or `decided` convention, or business criteria. Also blocking: any business or technology decision found in `execution.md` (those belong to the Feature, Spec, or Bug), and delivery code copied, adapted, or merged from a `poc/…` branch (check the history and diff against existing POC branches).
- **Non-blocking:** disagrees only with an `assumption` or with non-binding guidance.
- **Status:** Review is not `complete` while a blocking point is open. Close a point through `code` (`P-NN`) or, when the cause is upstream, through the upstream stage; then re-audit it in the same file, preserving IDs. Review never edits `execution.md` or other artifacts to resolve a point.

## Optional feature PR draft

Feature Review owns `pr.md` beside its `review.md` when the independently saved feature PR draft preference is enabled in project context. Save the audit first, then create or refresh the draft even if findings remain. Disabled, missing or unresolved preferences and bug audits leave existing drafts untouched, without preference questions or a dependency on the backlog. Code continues to own only `execution.md` among SDD artifacts.

Use [the English PR template](../templates/pr.md), rendered in the project's configured artifact language. Provide a copyable title, delivered changes, actual check outcomes, relevant open issues and a sibling audit link. Distinguish failures, skipped or unverified checks, current versus inherited evidence, local simulations and publication limits. A failed aggregate gate is still failed even when focused checks pass.

When `pr.md` already exists, on the first audit or a re-audit, update that same draft. Read it first; preserve contributor wording and additions consistent with the evidence, correcting stale or contradictory claims. Preserve the completed audit and any previous draft on a failed write, report the exact draft path and actual error, and allow retry from the saved audit. The draft grants no approval and publishes nothing; Review never creates a remote PR, commits or pushes.
