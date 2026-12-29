# SPEC — Doc command

**ID:** 011-doc-command · **Status:** approved · **Date:** 2026-12-24
**Branch:** `feature/011-doc-command`
**Approved commit:** a14f243

<!-- Keep all section headings, header keys, Status values, and structural markers (Status, Approved commit, Blocked, Return to, AC-XX, Risk triggers, Open items, Status history, TNNN-XX, etc.) fixed in English; write prose in the project's configured artifact language. Fixed sections (5) are always included. Optional sections (7) are included ONLY when populated; never render empty headings or "None" placeholders. -->

## Origin

[improvements/doc-command](../../backlog/improvements.md#doc-command)

## Need

Whoever works on a project that uses SDLC Lite has no current description of what the system does. Delivered specs are history: each one says what was asked at a date, and later bugs, changes, and rounds move the behavior without updating it. To know the behavior today, a person or an agent reads many item folders and then the code. Spec Kit, OpenSpec, and Kiro keep living documentation; SDLC Lite has none (the dispatch table in `SKILL.md` ends at `review`).

Wanted: an on-request `doc` command that writes the behavior of the system as it is today, by capability, and records the hard-to-reverse decisions.

## Scope

- **Included:**
  - New command `doc` (`commands/doc.md`, dispatch table and stage-to-files map in `SKILL.md`), called as `doc`, `doc <id>`, or `doc <area>`; the ID and the area are optional.
  - `doc <id>`: the item (spec, bug, or change record) only points at what to document; the content comes from the code as it is now, so later changes to the same behavior are included.
  - `doc <area>`: an area is a free-text name of a part of the system (`backlog`, `approval`); the agent locates it in the code and asks only when it cannot tell what is meant.
  - `doc` with no argument tries to document the whole project: the agent identifies the capabilities from the code and the public interface, documents each one without asking for confirmation, and reports the ones it could not document and why. It starts no subagents without authorization.
  - `sdlc check <file>` validates a `docs/specs/<capability>.md` or `docs/decisions/NNNN-<title>.md` file, structure and not prose, read-only; `doc` runs it after every write and fixes what it wrote.
  - The keywords the format requires (SHALL or MUST, WHEN, THEN) are not fixed in code: they come from a key-value file. The skill ships the English one, `skills/sdlc-lite/keywords.properties`. When a project writes its documentation in another language, `doc` translates the words and creates `.sdlc/keywords.properties`, which `sdlc check` then uses instead; an existing one is used as it is, never rewritten. The tool reads no declared language. Headings (`## Purpose`, `### Requirement:`, `#### Scenario:`, and the MADR headings) stay fixed in English, as every structural marker does. Below, SHALL or MUST, WHEN, and THEN mean the words of the file in use.
  - One file per capability, `docs/specs/<capability>.md` (kebab-case), in the OpenSpec format: `## Purpose`, `## Requirements`, `### Requirement:` with SHALL or MUST, and at least one `#### Scenario:` with WHEN and THEN per requirement. One run may create or update more than one capability.
  - An existing capability file is updated in place: requirements that no longer match the code are corrected or removed, text outside the affected requirements stays, and no requirement is duplicated.
  - Decisions in `docs/decisions/NNNN-<title>.md` (MADR), written only for a decision that is hard to reverse (one that falls under one of the 5 risk triggers) and only when it and its reason are recorded in an item, the repository, or the request; `doc` never invents a rationale. `Considered Options` lists only the recorded options; when no other is recorded, only the chosen one.
  - `doc` writes files only: it commits and pushes nothing without an explicit request.
  - New templates, the paths and write boundary in `guidelines/workflow.md`, README, `docs/index.html`, and `CHANGELOG.md`.
- **Out of scope:** arc42 or any architecture document; updating delivered specs or other `.sdlc/` artifacts; making `doc` a gate or a step of spec, plan, bug, code, or review (documentation a change requires stays an acceptance criterion of its spec); archiving (item 015); generating this repository's own capability files beyond what verification needs.
- **Constraints and baseline:** `docs/specs/` and `docs/decisions/` are fixed by the backlog decisions. Where a project publishes `docs/` (this repository serves it with GitHub Pages), the generated files are published with it. `sdlc.py` stays one standard-library file with the single `run_git` helper.

## Acceptance criteria

- **AC-01:** given a delivered spec, when the user runs `doc <id>`, then `docs/specs/<capability>.md` exists in the format above and describes behavior found in the code, with no copy of the spec: no `AC-XX`, task, risk-trigger, or alternatives content, and no spec section reproduced.
- **AC-02:** given behavior changed after the item was delivered, when `doc <id>` runs, then the requirements describe the current behavior, not the spec's text.
- **AC-03:** given a part of the system with no spec, when the user runs `doc <area>`, then its current behavior is written the same way.
- **AC-04:** given an existing capability file with manual text, when `doc` runs again, then stale requirements are corrected, unaffected text is preserved, and no requirement or file is duplicated; with no behavior change since the last run, nothing changes.
- **AC-05:** given an ID that matches no item, an ID that matches more than one folder, an area that cannot be located, or an item whose behavior is not in the code, when `doc` runs, then it says why (asking which one when ambiguous) and writes no file for that target.
- **AC-09:** given a project, when the user runs `doc` with no ID or area, then each capability identified in the code gets its file (created or updated as in AC-04), the delivery lists them and what was left undocumented, and an existing capability file whose behavior is no longer in the code is reported, not deleted.
- **AC-10:** given a capability file, when `sdlc check <file>` runs, then it passes only with a `# ` title, a non-empty `## Purpose`, `## Requirements` with at least one `### Requirement:`, unique requirement names, SHALL or MUST in each requirement's text, and at least one `#### Scenario:` with WHEN and THEN per requirement; otherwise it exits non-zero naming line and reason. Other text and sections are allowed, and code blocks are ignored.
- **AC-11:** given a decision file, when `sdlc check <file>` runs, then it passes only with an `NNNN-<kebab-title>.md` name, a `# ` title, and non-empty `## Context and Problem Statement`, `## Considered Options`, and `## Decision Outcome`; otherwise it exits non-zero naming line and reason.
- **AC-06:** given a recorded hard-to-reverse decision within the target, when `doc` runs, then one MADR record is written or the existing one is kept; a reversible decision, or one with no recorded reason, produces none. `Considered Options` lists only recorded options, or only the chosen one when there are no others.
- **AC-07:** given any run of `doc`, then no file under `.sdlc/` (other than creating `.sdlc/keywords.properties`) or in the source code changes and nothing is committed or pushed.
- **AC-08:** given the finished change, when `python3 tools/skill-security-gate.py` and `python3 -m unittest tests/test_sdlc.py` run, then both pass, the tests cover each refusal of AC-10 and AC-11, and `doc` is listed in `SKILL.md`, README, the docs page, `CHANGELOG.md`, and `workflow.md`.
- **AC-12:** given a project whose documentation is not in English and has no keyword file, when `doc` runs, then it creates `.sdlc/keywords.properties` with the translated words and writes the capability files with them, and `sdlc check` requires those words; a later run keeps the file unchanged; without that file the English words apply; a keyword file with a missing or empty key is an error naming it, never a silent pass.

## Impacts and verifications

- **Risk triggers:** public contract change (new command, new artifact paths `docs/specs/` and `docs/decisions/`, and their formats)
- **Affected files, consumers, and contracts:** `skills/sdlc-lite/SKILL.md`, `commands/doc.md` (new), new templates, `keywords.properties` (new), the consuming project's `.sdlc/keywords.properties`, `guidelines/workflow.md`, `agents/openai.yaml` if it lists commands, `README.md`, `docs/index.html`, `CHANGELOG.md`; `scripts/sdlc.py` and `tests/test_sdlc.py`. Consumers: projects that already keep files in `docs/specs/` or `docs/decisions/`.
- **Applicable verification gate:** `python3 tools/skill-security-gate.py`; `python3 -m unittest tests/test_sdlc.py`; consistency, link, and diff review of the `.md` files and the docs page; a real run of `doc` on a throwaway copy of this repository for AC-01 to AC-07 and AC-09, and on a throwaway project documented in Portuguese for AC-12.

## Technical decision

- **Decision (2026-12-24):** Option B, chosen by the user, who also made the ID and the area optional: `doc` alone documents the whole project.
- **Rationale and accepted tradeoffs:** the tool guarantees the format with the pattern already used for backlog fronts; accepted cost: one more validator to maintain, and source discovery stays with the agent.

## Alternatives

### Option cards

#### Option A — Instructions and templates only

- **Approach:** `commands/doc.md` and templates; the agent reads, writes, and checks the format by itself.
- **Affected components:** skill `.md` files and documentation.
- **Estimated code impact:** low
- **Fit to criteria:** AC-01 to AC-08; partial on a guaranteed format, which depends on the agent's own care.
- **Benefits:** smallest delivery; no code to maintain.
- **Costs and risks:** a malformed requirement or scenario goes unnoticed; goes against the "nothing mechanical by hand" value and below OpenSpec, which validates its specs.
- **Constraints or conditions:** None.
- **Evidence:** `skills/sdlc-lite/commands/` (instruction-only procedures).

#### Option B — A plus static validation in `sdlc check`

- **Approach:** as A, and `sdlc check docs/specs/<capability>.md` (and a decision file) validates structure, not prose, as it does for backlog fronts; `doc` runs it after every write.
- **Affected components:** A plus `scripts/sdlc.py` and `tests/test_sdlc.py`.
- **Estimated code impact:** moderate
- **Fit to criteria:** AC-01 to AC-08, with the format verified by the tool.
- **Benefits:** format checked without agent effort; same pattern as the backlog; parity with OpenSpec validation.
- **Costs and risks:** a new validator to maintain; a hand-written file outside the format fails the check until fixed.
- **Constraints or conditions:** files under `docs/specs/` not written by `doc` are checked only when named.
- **Evidence:** `cmd_check` in `scripts/sdlc.py`, which already validates `.sdlc/backlog/<front>.md`.

#### Option C — B plus an `sdlc doc` subcommand

- **Approach:** as B, and the tool gathers the sources for a target (item folder, delivery commits, changed files) and scaffolds the capability file.
- **Affected components:** B plus a new subcommand.
- **Estimated code impact:** high
- **Fit to criteria:** AC-01 to AC-08.
- **Benefits:** repeatable source discovery for `doc <id>`; fewer tokens spent locating files.
- **Costs and risks:** most code; does not help `doc <area>`; the changed files of an old delivery may no longer be where the behavior lives, so the agent still searches the code.
- **Constraints or conditions:** None.
- **Evidence:** `cmd_evidence` in `scripts/sdlc.py` already collects changed files per item.

### Viability matrix

| Criterion | Option A | Option B | Option C |
|---|---:|---:|---:|
| Current behavior documented (AC-01 to AC-03) | ✓ | ✓ | ✓ |
| Format verified without agent effort | ✗ | ✓ | ✓ |
| Little code to build and maintain | ✓ | ⚠ | ✗ |
| Source discovery done by the tool | ✗ | ✗ | ⚠ |

**Legend:** ✓ meets · ✗ does not meet · ⚠ partial or conditional fit. Option cards explain the evidence behind every ⚠ and ✗. No scores or totals.

**Recommendation:** Option B. It keeps the format guaranteed by the tool, which the efficient and effective values ask for, at a moderate cost; C adds code for a gain that only covers part of `doc <id>`.

**Decision requested:** none pending (B chosen); this does not approve the Spec.

## Tasks

- **T011-01 — `doc` writes and validates the living documentation.**
  - **Criteria:** AC-01 to AC-12
  - **Write paths:** `skills/sdlc-lite/SKILL.md`, `skills/sdlc-lite/commands/doc.md`, `skills/sdlc-lite/templates/capability.md`, `skills/sdlc-lite/templates/decision.md`, `skills/sdlc-lite/keywords.properties`, `skills/sdlc-lite/guidelines/workflow.md`, `skills/sdlc-lite/agents/openai.yaml`, `skills/sdlc-lite/scripts/sdlc.py`, `tests/test_sdlc.py`, `README.md`, `docs/index.html`, `CHANGELOG.md`
  - **Acceptance:** given a project with code and delivered items, when `doc`, `doc <id>`, or `doc <area>` runs, then the capability and decision files are written from the current behavior and pass `sdlc check`; bad targets and malformed files are reported without other changes.
  - **Test:** new `sdlc check` tests for capability and decision files and for the project keyword file, failing before the change; a real run of `doc` on a throwaway copy of this repository and on a throwaway Portuguese project (AC-12).
  - **Gate:** `python3 -m unittest tests/test_sdlc.py`; `python3 tools/skill-security-gate.py`
