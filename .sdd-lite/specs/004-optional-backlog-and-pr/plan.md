# PLAN — Optional project backlog and feature PR draft

**Feature:** [feature.md](feature.md) · **Spec:** [spec.md](spec.md) · **Date:** 2026-12-08 · **Status:** approved

## Delivery strategy

Init first records the project's choices and makes an enabled backlog available. Feature then uses that backlog for intake. Feature Review uses the independent PR preference to prepare a draft from audit evidence. Each increment updates the corresponding command, shared artifact rules and public documentation together.

## Tasks

- **T004-01 — Remember both choices and initialize the enabled backlog.**
  - **Requirements:** S004-01, S004-02 (creation and preservation), S004-04.
  - **Precondition:** Init can read the consuming project's context and conventions, including any prior versions before refresh.
  - **Scope:** Update Init, the project-context template, shared workflow and skill artifact lists, README and docs/index.html. Add the English backlog template using the [local example](references/backlog.md) for structure. Cover interview, analysis and refresh modes.
  - **Acceptance:** Resolve each preference independently in order of saved value, documented use, then a separate yes/no question. Either project document can establish use by referencing an existing active artifact in the project. Save each decision in project context so interruption after one answer leaves only the other unresolved. A saved decline prevails over a valid reference. A missing target, sample or unreferenced file alone leaves the question open. For an enabled backlog, reuse its documented active path or initialize .specs/backlog.md in the project's artifact language if needed. Preserve existing files and manual entries, including on refresh or decline.
  - **TDD/characterization:** Current Init allows only the two project documents. Walk through all four answer combinations in scratch projects, then repeat Init using the saved context. Exercise partial state, detection from each document, valid references for both artifacts, a stale link, an illustrative example and an existing custom-path backlog. Compare prompt counts, persisted values, paths and prior content.
  - **Gate:** Inspect the English template for ID, status, need and outcome. Check a pt-BR rendering, links, examples, stage write permissions and diff. Confirm Init creates no feature PR draft.
  - **Dependencies:** None.

- **T004-02 — Start a feature from a backlog item by ID.**
  - **Requirements:** S004-02 (intake), S004-04.
  - **Precondition:** Project context can identify an enabled backlog and its effective path.
  - **Scope:** Update the Feature procedure and its invocation examples in README and docs/index.html. Use the saved preference when resolving backlog input.
  - **Acceptance:** A unique requested item supplies its ID, need and intended outcome to the standard Feature workflow. A missing or ambiguous backlog item produces an explanation before branch or artifact creation. Preserve free-text intake, existing branch and approval rules, and the backlog's user-authored content. A disabled or unconfigured backlog leaves legacy intake available without a preference interview.
  - **TDD/characterization:** Current Feature accepts an ID or text without looking up a backlog entry. Exercise a valid, missing and duplicate item ID and free text in a scratch project. Include a custom backlog path and a legacy project with no saved preferences.
  - **Gate:** Compare the resulting feature and branch with the selected entry, verify proposed status, verify no writes for failed lookups and check the backlog content before and after. Review examples, links and diff.
  - **Dependencies:** T004-01.

- **T004-03 — Generate and refresh the feature PR draft during Review.**
  - **Requirements:** S004-03, S004-04.
  - **Precondition:** The PR preference is readable independently of backlog availability. A feature audit has evidence for the draft.
  - **Scope:** Update Review, shared workflow and review guidelines, skill artifact lists, README and docs/index.html. Add an English PR template informed by the [local example](references/pr.md). Keep Code's existing ownership of execution.md.
  - **Acceptance:** With PR drafts enabled, the first feature Review saves review.md and creates or refreshes its sibling pr.md, including for an audit with findings. Include a copyable title, delivered changes, actual check outcomes and open issues in the configured language. Re-audit updates the same file and preserves edits consistent with the audit. A failed draft write identifies its path and leaves the completed audit available for retry. Code, bug Review and disabled or unconfigured feature flows leave PR drafts untouched. Generating a draft grants no approval and publishes nothing.
  - **TDD/characterization:** Current Review produces only review.md. Exercise an enabled feature with the backlog disabled, both with and without findings. Edit the draft and re-audit with changed evidence. Exercise a failed draft write followed by a retry, plus disabled, legacy and bug flows.
  - **Gate:** Compare a pt-BR draft against review.md and its supporting evidence, including failed, skipped and unverified checks. Verify a prior contributor edit survives re-audit, check preservation after a write failure, and inspect template language, examples, links and diff.
  - **Dependencies:** T004-01. Backlog intake is independent.

## Final verification

Walk through Init → Feature → Review with both preferences enabled and inspect each command's inputs and outputs. Check the legacy path with neither preference saved. Compare the published workflow descriptions with the command procedures and templates. The repository defines no automated test runner. Record actual walkthrough results and limitations in execution.md during Code.
