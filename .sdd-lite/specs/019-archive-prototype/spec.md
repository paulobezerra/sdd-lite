# SPEC — Archive prototype

**ID:** 019-archive-prototype · **Status:** approved · **Date:** 2026-12-19

**Branch:** `spec/019-archive-prototype`

## Objective

Separate historical experiments from supported code and active tests while retaining their findings and Git history.

## Users and context

Maintainers encounter experimental scripts in `.autopilot/prototype/`. Backlog item `019-archive-prototype` in `.sdd-lite/backlog.md` is ready and depends on `001-continuous-integration`, already integrated in the current branch. Its decisions require a reference check, preservation of necessary fixtures, removal of the prototype, documentation updates, and the repository gate.

## Scope

- **In:** Inspect references and active test dependencies; preserve any actually needed fixture in active tests; remove the tracked prototype directory; update current documentation while retaining experiment findings and a way to find the files in Git history; verify the cleanup.
- **Out:** Product changes, new archival tags, rewriting historical spec artifacts, new test frameworks, and publishing.

## Acceptance criteria

- The active tree has no `.autopilot/prototype/` files, and no active code or tests depend on them.
- Necessary fixtures, if discovered, remain usable by active tests; existing tests retain their coverage and behavior.
- The backlog's experiment findings remain intact and its historical description identifies the removed files as accessible through Git history rather than present in the current tree.
- The repository quality gate and relevant active tests pass after cleanup; historical artifacts remain intact.

## Constraints

Keep the approved backlog decisions and project conventions. Do not modify historical specs or add a tag. The branch was pre-provisioned at integrated commit `25c7bdbb0f72e689356dbc3c9fd4929fae6d4578`, which includes `001` and has freshly fetched `origin/main` as an ancestor; retain this integrated baseline rather than discarding the dependency.

## Architecture and approach

Remove the tracked experimental scripts after checking consumers. Update the existing historical account in `.sdd-lite/backlog.md` to point to Git history and preserve its findings. Relocate a fixture only if inspection demonstrates an active dependency. Preserve historical artifact links as historical evidence; their targets can be recovered from the pre-cleanup commit.

## Contracts and interfaces

Active scripts and tests must not import, execute, or read removed files. No public API or application data migration is involved.

## Data and state

Git history preserves the removed files; no extra tag or replacement archive is created. Backlog findings and historical workflow artifacts remain available.

## Credentials, permissions, and access

None for implementation or local verification. Git history is already locally available.

## Open product questions

None.

## Risks

A hidden reference or fixture dependency could break a workflow; search tracked and relevant hidden files, inspect results, and run active tests. Historical specs contain links to the removed files; preserve those immutable artifacts and use Git history to recover their targets.

## Proofs of concept

None.

## Decision brief

**Verified baseline:** `.autopilot/prototype/` contains eleven tracked experiment scripts. A hidden-file reference search finds no references in active tests or product code; the backlog's historical narrative and three historical specs refer to it. `.autopilot/check.py` checks README and skill Markdown links, not historical spec links. The active delivery tests are `.autopilot/test_delivery.py`. Recheck at implementation time.

**Decision drivers:** S019-01–03; the backlog explicitly requires removal, preservation of findings and necessary fixtures, and no historical tag.

### Option A — Remove and retain history

- **Approach:** Delete the prototype after reference and fixture checks; update the backlog narrative to identify the pre-cleanup Git commit as the source.
- **Affected components:** `.autopilot/prototype/`, `.sdd-lite/backlog.md`, and active tests only if a needed fixture is found.
- **Estimated code impact:** low.
- **Fit to scope:** S019-01–03; fulfills the stated cleanup and preservation decisions.
- **Benefits:** Clear active tree and accessible experiment evidence.
- **Costs and risks:** Git history is needed to inspect scripts; historical artifact links no longer resolve in the working tree.
- **Constraints or conditions:** Preserve historical artifacts and test coverage.
- **Evidence:** `.sdd-lite/backlog.md`, `.autopilot/check.py`, reference search and tracked files.

**Recommendation:** Option A. Keeping or relocating the full prototype in the active tree fails the explicit removal and separation decision; an archive tag is expressly unnecessary. Copy only fixtures proven necessary.

**Decision requested:** None — the backlog decisions and delegated technical choices select this solution.

## Technical solution

**Technical decision:** 2026-12-19 — Remove the directory and identify its pre-cleanup commit in the existing backlog narrative; preserve only demonstrably needed fixtures in active tests.

**Reason for the decision:** The backlog explicitly selects Git history, and current searches show no active consumer requiring a fixture. Historical spec links are preserved as immutable records.

## Requirements

- **S019-01** — Before removal, inspect references and active test dependencies; retain needed fixtures in active tests without reducing existing coverage. Remove `.autopilot/prototype/` from the active tree and ensure active consumers do not depend on it.
- **S019-02** — Preserve the backlog's experiment findings and update its historical narrative to identify the removed prototype and an exact pre-cleanup commit from which it can be recovered. Preserve historical spec artifacts and do not add an archival tag.
- **S019-03** — Verify the cleanup with the repository quality gate, active delivery tests, a reference check, and a diff review; report actual results and any limitations.

## Contracts, data, and security

The operation deletes tracked files only from the current tree; it does not rewrite Git history, secrets, or historical workflow artifacts. Unexpected active references or test failures must be resolved without silently dropping coverage.

## Acceptance and verification criteria

- **Success:** Given the existing tracked prototype, after cleanup it is absent and Git can show its files at the documented pre-cleanup commit. Check tracked paths and `git show`.
- **Boundary:** Given a fixture used by an active test, preserve it in the active suite and confirm the test still passes; if none is needed, copy none. Inspect references and test behavior.
- **Compatibility:** Preserve backlog findings and historical spec content; run `python3 .autopilot/check.py`, `python3 .autopilot/test_delivery.py`, reference searches and `git diff --check`.

**Applicable gate:** Documentation/link and diff review plus the project quality gate and delivery runner tests; record actual results.

## Decisions and history

- 2026-12-19 — Use Git history for the experiment, as directed by backlog item 019; retain the already integrated branch baseline to preserve dependency 001.
