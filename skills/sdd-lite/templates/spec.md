# SPEC — <feature name>

**ID:** NNN-name · **Status:** decision pending | proposed · **Date:** YYYY-MM-DD

## Problem, baseline, and goal

<affected users/operators; verified current behavior and code/contract reference; expected outcome>

## Scope and constraints

- **Included:** <outcomes in this Spec>
- **Out of scope:** <explicit boundaries>
- **Constraints:** <compatibility, stack, deployment, dependencies, data; see project-context>

## Decision brief — complete before asking the user to choose

**Verified baseline:** <observed behavior and repository/code evidence>

**Analysis and POC need (only when proposing a POC):** <what was analyzed, missing data, why analysis cannot obtain it>

**Feature decision drivers:** <outcomes, scope boundaries, hard constraints, priorities, explicit preferences; cite Feature IDs>

### Option cards

#### Option A — <name>

- **Approach:** <what changes or stays>
- **Affected components:** <components>
- **Estimated code impact:** low | moderate | high
- **Fit to Feature:** <requirement IDs and evidence for any partial/failed fit>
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

## Open product questions

<Product decisions or Feature deviations needing approval (prior contract, options, impact, proposal), or “None”. Blocks approval if not “None”.>

## Credentials, permissions, and access

<Per item: **what it is**; **purpose**; **scope/permission level**; **who provides it**; **how Code receives it** (env var or secret store); **verified** (yes/no, how). No secret values. “None” if none needed. Blocks approval if incomplete.>

## Proofs of concept

<Only if analysis cannot settle a doubt (`guidelines/poc.md`). Per POC: **question**; **status** (proposed, authorized, declined, concluded); **user's decision**; **link** to `pocs/POC-NN-slug.md`. Or “None”.>

## Requirements

- **SNNN-01** — <observable outcome; affected consumers>
- **SNNN-02** — <observable outcome; dependencies if any>

## Contracts, data, and security

<Routes/payloads/statuses, invariants, auth/CSRF, secrets/sessions, migrations, compatibility; omit irrelevant areas.>

## Acceptance and verification criteria

- **Success:** given <initial state>, when <action>, then <observable result>. Test: <level and scenario>.
- **Failure/boundary:** given <invalid input/denied access/partial failure>, when <action>, then <response/preserved state>. Test: <level and scenario>.
- **Integration/compatibility:** <affected data, API, UI, docs, clean install>. Test: <scenario and environment>.

**Applicable gate:** <checks from `guidelines/quality.md` and `.specs/implementation.md`>

## Decisions and history

- YYYY-MM-DD — <decision, reason, replaced contract, effects, references>
