# SPEC — <short title>

**ID:** NNN-name · **Status:** proposed | decision pending | approved | blocked | cancelled · **Date:** YYYY-MM-DD
**Branch:** `feature/NNN-name`
**Approved commit:** <C1-short-sha> <!-- include only when Status is approved -->
**Blocked:** <reason> · **Return to:** <spec | plan | bug | code | review> <!-- include only when Status is blocked; remove on resume -->

<!-- Keep all section headings, header keys, Status values, and structural markers (Status, Approved commit, Blocked, Return to, AC-XX, Risk triggers, Open items, Status history, TNNN-XX, etc.) fixed in English; write prose in the project's configured artifact language. Fixed sections (5) are always included. Optional sections (7) are included ONLY when populated; never render empty headings or "None" placeholders. -->

## Origin

<Relative link to the backlog item (e.g. `[checkout/add-cart](../../backlog/checkout.md#add-cart)`), or a short statement of intent.>

## Need

<Who is affected, the current verified problem (with code/contract reference where applicable), and the desired outcome.>

## Scope

- **Included:** <outcomes in this Spec>
- **Out of scope:** <explicit boundaries>
- **Constraints and baseline:** <compatibility, stack, deployment, and relevant verified baseline; see `.sdlc/project-context.md` and `.sdlc/implementation.md`>

## Acceptance criteria

- **AC-01:** given <initial state>, when <action>, then <observable success result>.
- **AC-02:** given <relevant invalid input, denied access, or partial failure>, when <action>, then <observable failure response and preserved state>.
- **AC-03:** given <existing behavior or data that must stay intact>, when <change is applied>, then <preserved behavior or compatibility>.

## Impacts and verifications

- **Risk triggers:** none | <which of the 5 apply: external library swap, data schema change, public contract change, security, irreversible operation>
- **Affected files, consumers, and contracts:** <files, APIs, UI, data, or docs affected>
- **Applicable verification gate:** <focused checks and commands from `.sdlc/project-context.md` and risk-based checks>
- **Quick verifications:** <omit bullet if none; otherwise one line per local temp-folder check: what was tested + result>
- **Resolved POCs:** <omit bullet if none; otherwise one line per resolved POC: link to `pocs/POC-NN-slug.md` + outcome and user decision>

## Technical decision

<Optional — include only when a notable technical choice was made or selected from `Alternatives`; omit if empty.>

- **Decision (YYYY-MM-DD):** <chosen approach; while awaiting user choice, omit or write "Pending user choice">
- **Rationale and accepted tradeoffs:** <verified evidence, decisive benefit, and accepted cost>

## Alternatives

<Optional — include ONLY on explicit user request or when at least one of the 5 risk triggers applies; omit completely for low-risk changes without a user request.>

### Option cards

#### Option A — <name>

- **Approach:** <what changes or stays>
- **Affected components:** <components>
- **Estimated code impact:** low | moderate | high
- **Fit to criteria:** <AC-XX IDs and how this meets them; state any partial or failed fit and its evidence>
- **Benefits:** <concrete benefits>
- **Costs and risks:** <concrete costs, risks, and implications>
- **Constraints or conditions:** <conditions, or "None">
- **Evidence:** <repository paths, observed contracts, or authoritative sources>

<Repeat for each real, materially different viable option (2–3 by default when meaningful tradeoffs exist; never fabricate options).>

### Viability matrix

<Include only for multiple viable options. Every cell contains exactly one symbol and nothing else — no prose, scores, or totals.>

| Criterion | Option A | Option B |
|---|---:|---:|
| <decision-distinguishing criterion / AC-XX> | ✓ | ⚠ |

**Legend:** ✓ meets · ✗ does not meet · ⚠ partial or conditional fit. Option cards explain the evidence behind every ⚠ and ✗. No scores or totals.

**Recommendation:** <nonbinding recommendation compatible with all hard constraints and explicit preferences; name decisive criteria and accepted tradeoffs; if only one option is viable, explain why alternatives fail and omit cards and matrix>

**Decision requested:** <choice or adjustment needed from the user; this does not approve the Spec>

## Tasks

<Optional — include by default, with tasks listed in execution order; omit when `$sdlc-lite plan` will be used (the user asked for it or wants parallel subagents). When a task needs the result of an earlier one, say so in its `Acceptance` text.>

- **TNNN-01 — <delivered outcome>.**
  - **Criteria:** <AC-XX covered>
  - **Write paths:** <files or directories this task may change, tests included>
  - **Acceptance:** given <state>, when <action>, then <observable result and relevant failures>
  - **Test:** <test expected to fail before the change, or real check for non-behavioral work>
  - **Gate:** <focused checks from `.sdlc/project-context.md`>

## Dependencies

<Optional — include only when external/internal prerequisites or defined credentials, permissions, or access are needed for `code`; omit if empty. Never write secret values.>

- **<Prerequisite or credential/permission name>:** <what it is; purpose; scope or permission level; provider; how `code` receives it (environment variable name or existing secret store); verified (yes/no and how)>

## Rollback

<Optional — include only when rollback is not a trivial `git revert` (e.g. migrations, config/flag switches, external state); omit if empty.>

- <concrete rollback or recovery steps>

## Open items

<Optional — include only while open product/technical questions, undefined credentials/permissions, or proposed/authorized/undecided POCs exist. Readiness gate invariant: `spec.md` CANNOT become `approved` while this section exists. Move each resolved item to its final section (`Dependencies`, `Impacts and verifications`, `Scope`, `Acceptance criteria`, or `Technical decision`) and delete this entire section once empty.>

- **Question:** <open product or technical decision, options, impact, and current proposal>
- **Credential or access:** <missing definition or unverified access blocking `code`>
- **POC:** <question · status (`proposed | authorized | declined | concluded`) · user decision · link to `pocs/POC-NN-slug.md`>

## Status history

<Optional — omit unless `blocked` or `cancelled` is used. Append a permanent entry whenever `Status` transitions to `blocked` (recording reason and return stage) or `cancelled` (recording reason), and preserve all entries on resume.>

- **YYYY-MM-DD — blocked:** <reason> · **Return to:** <spec | plan | bug | code | review>
- **YYYY-MM-DD — resumed:** <blocker cleared; restored status and return stage>
- **YYYY-MM-DD — cancelled:** <reason>
