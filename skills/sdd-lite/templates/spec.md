# SPEC — <name>

**ID:** NNN-name · **Status:** proposed · **Date:** YYYY-MM-DD

**Branch:** `spec/NNN-name` <effective local branch>

**Original backlog ID:** <full ID for a backlog-derived legacy replacement; omit otherwise>

**Legacy source:** <full legacy feature ID, migrated folder, and retained branch ref and exact commit when applicable; omit otherwise. A standalone restart has no original backlog ID.>

## Objective

<problem or opportunity, desired outcome and value>

## Users and context

<affected users/operators, current behavior, source backlog ID and path if applicable>

## Scope

- **In:** <included outcomes>
- **Out:** <explicit boundaries>

## Acceptance criteria

- <observable user or operator outcome>

## Constraints

<compatibility, stack, deployment, dependencies, data and product constraints>

## Architecture and approach

<technical approach and affected components>

## Contracts and interfaces

<external and internal interfaces and compatibility>

## Data and state

<invariants, persistence, transitions and migration>

## Credentials, permissions, and access

<For each: what, purpose, scope, provider, delivery method and verification; or None. Never include secret values.>

## Open product questions

<Essential unresolved questions, or None. Blocks approval.>

## Risks

<material risks and mitigation>

## Proofs of concept

<Only if analysis cannot settle a doubt: question, status, user's decision and record link; or None.>

## Decision brief — complete before asking the user to choose

**Verified baseline:** <observed behavior and repository/code evidence>

**Analysis and POC need (only when proposing a POC):** <what was analyzed, missing data, why analysis cannot obtain it>

**Decision drivers:** <outcomes, scope boundaries, hard constraints, priorities, explicit preferences; cite requirement IDs>

### Option cards

#### Option A — <name>

- **Approach:** <what changes or stays>
- **Affected components:** <components>
- **Estimated code impact:** low | moderate | high
- **Fit to scope:** <requirement IDs and evidence for any partial/failed fit>
- **Benefits:** <concrete benefits>
- **Costs and risks:** <concrete costs, risks, implications>
- **Constraints or conditions:** <conditions, or “None”>
- **Evidence:** <repository paths, observed contracts, authoritative sources>

<Repeat for 2–3 materially different viable options when meaningful tradeoffs exist; never invent options.>

### Viability matrix

<Multiple viable options only (omit for 1 viable option or none): options as columns, distinguishing criteria as rows, one symbol per cell.>

| Criterion | Option A | Option B |
|---|---:|---:|
| <criterion / requirement ID> | ✓ | ⚠ |

**Legend:** ✓ meets · ✗ does not meet · ⚠ partial or conditional fit. No scores or totals; cards explain every ⚠ and ✗.

**Recommendation:** <compatible option + decisive criteria/tradeoffs; if none fits, ask minimum decision; if 1 viable option, state evidence and why alternatives fail>

**Decision requested:** <choice/adjustment to make, conflict decision, or “None — proceed with the only viable solution.” (not Spec approval)>

## Technical solution

**Technical decision:** <“Pending user choice” | chosen option + date | date + code reason for single evident solution>

<Summarize selected option and real alternatives (impact, components, fit/caveats); omit fake comparisons.>

**Reason for the decision:** <verified evidence, decisive benefit, accepted cost>

## Requirements

- **SNNN-01** — <observable outcome; affected consumers>
- **SNNN-02** — <observable outcome; dependencies if any>

## Contracts, data, and security

<Routes/payloads/statuses, invariants, auth/CSRF, secrets/sessions, migrations, compatibility; omit irrelevant areas.>

## Acceptance and verification criteria

- **Success:** given <initial state>, when <action>, then <observable result>. Test: <level and scenario>.
- **Failure/boundary:** given <invalid input/denied access/partial failure>, when <action>, then <response/preserved state>. Test: <level and scenario>.
- **Integration/compatibility:** <affected data, API, UI, docs, clean install>. Test: <scenario and environment>.

**Applicable gate:** <checks from `guidelines/quality.md` and `.sdd-lite/implementation.md`>

## Decisions and history

- YYYY-MM-DD — <decision, reason, replaced contract, effects, references>
