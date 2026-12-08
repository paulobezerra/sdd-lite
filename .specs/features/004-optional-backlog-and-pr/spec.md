# SPEC — Optional project backlog and feature PR draft

**ID:** 004-optional-backlog-and-pr · **Status:** approved · **Date:** 2026-12-08

## Baseline and decision drivers

The [approved feature](feature.md) requires two independent, durable project preferences. Init currently writes only project context and implementation conventions. Feature accepts an ID or free text. Code records task-level evidence in execution.md. Review independently verifies the delivery and records findings in review.md. The current write boundaries are defined in skills/sdd-lite/guidelines/workflow.md and the corresponding command procedures.

Both designs below use the existing Markdown workflow and project context read by every command. Both must preserve user-authored content and support older projects with either or both preferences missing. The decision is when contributors first need a usable PR draft.

## Requirements

- **S004-01 — Resolve each preference independently.** Init first reads the saved enabled or disabled value from project-context.md. For an unknown preference, inspect the existing project-context.md and implementation.md before refreshing them. A reference in either document to an existing in-project artifact used for that purpose enables it. A stale reference, an unreferenced file or an illustrative sample is insufficient. Ask a separate yes/no question only for each unresolved preference. Save each resolved choice so a retry or fresh session asks only for outstanding answers. Other commands never conduct this interview.
- **S004-02 — Backlog.** When enabled, Init creates .specs/backlog.md if needed, preserving existing entries. If a documented active backlog already lives elsewhere in the project, retain its path in project context and reuse it. Feature can read a unique entry by ID as input to the usual branch, artifact and approval workflow. Report a missing or ambiguous requested backlog item before creating a feature from it. Free-text intake remains available. Disabling the preference leaves existing files intact.
- **S004-03 — PR draft.** When enabled, the first feature Review creates or refreshes pr.md alongside review.md, even when the audit reports findings, with a copyable title, description of delivered changes, actual check results and relevant open issues. On re-audit, update the same draft with current evidence and preserve contributor edits wherever consistent with the audit. Identify failed, skipped or unverified checks accurately. If writing the draft fails, report the affected path and preserve the completed audit so a retry can finish the draft. A draft conveys neither approval nor publication. Scope covers feature PRs. Extending it to bug PRs is a separate open product question.
- **S004-04 — Templates and compatibility.** Ship English Markdown templates informed by the local [backlog](references/backlog.md) and [PR draft](references/pr.md). Render artifacts in the consuming project's configured language. Keep project-specific examples out of the distributed templates. Missing preferences in a legacy project leave existing commands usable until Init runs. Adjust shared write boundaries, affected commands, templates, README and documentation together.

## Option A — Generate during Review

- **Approach and components.** Extend Feature Review and re-audit to create or refresh the enabled draft alongside review.md, including when findings remain. Shared changes cover Init, Feature, templates, workflow rules and public docs.
- **Estimated code impact.** Moderate.
- **Fit and benefits.** Meets S004-01 through S004-04. Review already gathers the verified diff, checks and pending corrections. One command owns the draft and can populate all sections on its first write.
- **Costs, risks and conditions.** The contributor must run Review before the first draft is available. Later corrections appear at re-audit.
- **Evidence.** skills/sdd-lite/commands/review.md defines audit and re-audit. The reference PR includes a failed gate and outstanding review findings.

## Option B — Generate at the end of Code and refresh during Review

- **Approach and components.** Use the same shared changes as A. Extend Code to write the enabled draft when the last planned task succeeds, then extend Review to reconcile it with independent findings and check results.
- **Estimated code impact.** Moderate.
- **Fit and benefits.** Meets S004-01 through S004-04. Contributors can prepare a PR before Review and receive the verified findings afterward.
- **Costs, risks and conditions.** Two commands maintain the same file. Code must identify the last successful task and label unaudited results accurately. Review must reconcile the provisional text with subsequent evidence and contributor edits.
- **Evidence.** skills/sdd-lite/commands/code.md records task evidence in execution.md. skills/sdd-lite/commands/review.md requires independent verification of those claims.

| Decision criterion | A | B |
|---|---|---|
| Draft available before the first Review | ✗ | ✓ |
| Independently verified evidence in the first draft | ✓ | ⚠ |
| One command responsible for preserving contributor edits on refresh | ✓ | ✗ |

✓ meets · ✗ does not meet · ⚠ conditional or partial fit. Under B, task results are available before independent verification.

**Rationale for A.** The supplied PR example depends on review findings and actual gate results. Producing it in Review covers that need with one writer, at the cost of later availability.

**Decision (2026-12-08).** The user selected A. Review owns the feature PR draft throughout its lifecycle. Contributors receive the first draft after the audit, and corrections appear on re-audit. Code continues to record task evidence in execution.md.

## Verification after implementation

- **S004-01.** Walk through new and existing projects, all four answer combinations, partial saved state, references from either document, a stale reference and a saved decline alongside a valid reference. Repeat Init in a fresh session and check the prompt count and saved decisions.
- **S004-02.** Exercise new, existing and custom-path backlogs, valid, missing and duplicate IDs, free text, and a refresh after a manual edit.
- **S004-03.** Exercise enabled and disabled feature flows, a Review with outstanding findings, a manual edit and re-audit. Confirm that Code leaves the draft untouched, the first feature Review produces it only when enabled, and re-audit updates the same file. Verify the title, audit evidence, preservation of edits and recovery from a failed draft write. A bug Review produces only its usual audit artifact.
- **S004-04.** Compare English templates with output in a Portuguese project and run a legacy flow with neither preference recorded. Inspect command boundaries, documentation links and diff. The repository defines no automated test command.
