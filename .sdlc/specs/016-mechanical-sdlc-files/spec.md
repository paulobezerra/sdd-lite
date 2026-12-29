# SPEC — Mechanical and validated `.sdlc/` files

**ID:** 016-mechanical-sdlc-files · **Status:** approved · **Date:** 2026-12-27
**Branch:** `feature/016-mechanical-sdlc-files`
**Approved commit:** e14e698

> Parallel work (note for every later command). Backlog items 014, 015, 016, and 017 are being implemented at the same time, each in its own Git worktree. This item lives only in the worktree `../sdlc-lite-016` (sibling of the main checkout), on the branch above, created from `origin/main` at `6d9fa11`. Run `plan`, `code`, `review`, and every `sdlc.py` call with that worktree as the project root; do not switch branches in another folder or edit another item's worktree or branch. The other items may change the same files (`sdlc.py`, `tests/test_sdlc.py`, `SKILL.md`, `guidelines/`, `commands/`, `templates/`, `README.md`, the backlog front, `.sdlc/index.md`): change only what this spec needs, integrate `origin/main` before `review`, and regenerate `.sdlc/index.md` with `sdlc list --apply` instead of merging it by hand.

<!-- Keep all section headings, header keys, Status values, and structural markers (Status, Approved commit, Blocked, Return to, AC-XX, Risk triggers, Open items, Status history, TNNN-XX, etc.) fixed in English; write prose in the project's configured artifact language. Fixed sections (5) are always included. Optional sections (7) are included ONLY when populated; never render empty headings or "None" placeholders. -->

## Origin

[improvements/mechanical-sdlc-files](../../backlog/improvements.md#mechanical-sdlc-files)

## Need

Users of SDLC Lite depend on the agent getting the format of `.sdlc/` files right. `scripts/sdlc.py` creates only `spec.md`, `bug.md`, and `execution.md`; `plan.md`, `review.md`, POC records, `pr.md`, `project-context.md`, `implementation.md`, and the backlog front are written by the agent from a template. `sdlc check` does not support POC records, `pr.md`, `project-context.md`, or `implementation.md` (`Unsupported artifact file`), and for the files it does support it does not notice template placeholders left unfilled or malformed tasks, findings, and criteria.

Desired outcome: every `.sdlc/` file starts from a tool-made skeleton and has a static structural check whose messages say what to correct.

## Scope

- **Included:** tool creation of the skeleton (headers, sections, dates) of `plan.md`, `review.md`, POC records, `pr.md`, `project-context.md`, `implementation.md`, and the backlog front, keeping the existing creation of `spec.md`, `bug.md`, and `execution.md`; `sdlc check` for every one of these; leftover template markers; format of the items the agent writes (tasks, findings, decisions, criteria, instructions); the command instructions calling the tool; documentation saying hand editing is strongly discouraged.
- **Out of scope:** commands that insert or edit items (the agent still writes all content); judging prose; rewriting or migrating existing artifacts, including specs 001–006 and bugs 001–002, which keep failing `check`; `docs/specs/` and `docs/decisions/` creation or new checks; `.sdlc/index.md` and `.sdlc/keywords.properties` behavior (already mechanical); the `archive` command (015), the criterion for `plan` (017), and measurement (014).
- **Constraints and baseline:** Python standard library only; dry run by default; `--json` stays at `schema_version` 1 with additions only (`docs/specs/cli-contract.md`); the tool never overwrites a file a person or agent already wrote.

## Acceptance criteria

- **AC-01:** given a project and any of `plan.md`, `review.md`, a POC record, `pr.md`, `project-context.md`, `implementation.md`, or a backlog front that does not exist, when the tool is asked to create it with `--apply`, then the file is created from its template with headers, sections, and dates filled; without `--apply` nothing changes.
- **AC-02:** given an existing target file, a missing item folder, or an unknown kind, when creation is requested, then it is refused with the reason and no file changes.
- **AC-03:** given a command that produces one of these files (`init`, `backlog`, `spec`, `plan`, `bug`, `code`, `review`), when its instructions are followed, then the skeleton comes from the tool, and no instruction tells the agent to create the file from the template by hand.
- **AC-04:** given any `.sdlc/` artifact of the kinds above with a missing required header or section, or an invalid fixed value, when `sdlc check <file>` runs, then it fails and each finding names the file and says what to correct. This and the rules of AC-05 and AC-06 are the new rules; when they block is set by AC-09 and AC-10.
- **AC-05:** given an artifact that still holds a marker of its own template (exact comparison, in the same form as in the template, plain or code span), when `sdlc check` runs, then it fails naming the marker and line; other `<...>` text, and a marker merely quoted inside a longer code span, a code block, or a comment, is accepted. In a POC record only the parts already due at its `Status` count: `proposed` may leave the go/no-go, the budget, and everything produced by running or deciding open; `authorized` and not yet executed may leave results, learning, the decision, and the other parts produced by running open; `declined` needs the go/no-go and may leave the parts produced by running open; `concluded` needs everything filled.
- **AC-06:** given a malformed task, finding, `P-NN`, `D-NN`, `I-NN`, or acceptance criterion written by the agent, when `sdlc check` runs, then it fails and says which item and which field or format to correct; the prose of a well-formed item is not judged.
- **AC-07:** given the public documentation and the skill guidelines, when a reader looks up `.sdlc/` files, then they state that editing any of them by hand is strongly discouraged.
- **AC-08:** given the current repository and the validations that exist today, when the change is applied, then those validations keep their codes, severity, and effect; `project-context.md`, `implementation.md`, and the backlog front pass `check`; `backlog` and `new --from-backlog` refuse a front only for the reasons they refuse today; existing commands keep their parameters and behavior apart from AC-09; and no existing artifact is modified.
- **AC-09:** given a `spec.md`, `plan.md`, or `bug.md` not yet approved that breaks a new rule, when `sdlc check` (direct or by stage) or `sdlc state <target> approved` runs, then it is refused with the findings and nothing changes; for a spec, this includes its POC records. A change record, which has no approval, also fails on the new rules.
- **AC-10:** given an approved spec, plan, or bug, or a round on a delivered item, when a new rule is broken, then it is reported in `warnings`, `ok` stays true if nothing else fails, `code` and `review` proceed, and a re-approval inside a round is not refused for it. A direct `sdlc check` of a file that has no approval (`execution.md`, `review.md`, POC, `pr.md`) still fails outside a round, so the agent that wrote it corrects it.

## Impacts and verifications

- **Risk triggers:** data schema change (the required format of persisted `.sdlc/` files is enforced on work not yet approved: a draft spec, plan, or bug, or a change record, that does not conform is refused until corrected; approved items and rounds on delivered items only receive warnings)
- **Affected files, consumers, and contracts:** `skills/sdlc-lite/scripts/sdlc.py`, `tests/test_sdlc.py`, `skills/sdlc-lite/templates/`, `commands/`, `guidelines/workflow.md`, `guidelines/poc.md`, `SKILL.md`, `README.md`, `docs/index.html`, `docs/specs/cli-contract.md` (additions: artifact `kind` values, and `warnings` filled outside round mode).
- **Applicable verification gate:** `python3 -m unittest tests/test_sdlc.py`, `python3 tools/skill-security-gate.py`, manual consistency and link review.
- **Quick verifications:** compared plain `<...>` markers of each template with the artifacts of specs 007–013: the only three hits are quotations inside longer code spans, so a plain text search would give false positives and AC-05 compares the form too.

## Technical decision

- **Decision (2026-12-27):** Option B, rules declared in `sdlc.py`, with template markers read from the templates.
- **Rationale and accepted tradeoffs:** smaller change that follows the existing tables and adds no text for the stages to read; accepted that a unit test, not the design, keeps tables and templates aligned.

## Alternatives

### Option cards

#### Option A — Rules derived from the templates

- **Approach:** `check` reads required headers, sections, and markers from each template at run time; optional sections and fields get a machine-readable annotation in the template.
- **Affected components:** all templates, `sdlc.py`.
- **Estimated code impact:** high
- **Fit to criteria:** AC-04 and AC-05 met; AC-06 still needs item rules in code.
- **Benefits:** changing a template changes the check; one source for structure.
- **Costs and risks:** annotations add text to templates that the stages read; a parsing mistake in a template changes what passes; existing table-based checks have to be rewritten.
- **Constraints or conditions:** every template needs the annotations.
- **Evidence:** `templates/spec.md` marks optional sections only in prose (`<Optional — ...>`).

#### Option B — Rules declared in the tool

- **Approach:** extend the per-kind tables in `sdlc.py` (`REQUIRED_HEADERS`, `EXECUTION_SECTIONS`) with the other kinds; only the markers are read from the templates; a unit test fails when a table and its template diverge.
- **Affected components:** `sdlc.py`, `tests/test_sdlc.py`.
- **Estimated code impact:** moderate
- **Fit to criteria:** AC-04, AC-05, and AC-06 met.
- **Benefits:** follows the existing pattern; no template annotations and no added tokens per stage.
- **Costs and risks:** structure is written in two places, kept in step by the test and not by construction.
- **Constraints or conditions:** None
- **Evidence:** `validate_artifact_file` and `REQUIRED_HEADERS` in `skills/sdlc-lite/scripts/sdlc.py`.

### Viability matrix

| Criterion | Option A | Option B |
|---|---:|---:|
| Structural checks and markers (AC-04, AC-05) | ✓ | ✓ |
| One source for the structure | ✓ | ⚠ |
| No added text for stages to read | ✗ | ✓ |
| Reuses the current checks | ✗ | ✓ |

**Legend:** ✓ meets · ✗ does not meet · ⚠ partial or conditional fit. Option cards explain the evidence behind every ⚠ and ✗. No scores or totals.

**Recommendation:** Option B. It is the smaller change and costs no tokens in the stages; it accepts that a unit test, not the design, keeps tables and templates aligned.

## Tasks

Run in this order, one at a time.

- **T016-01 — The tool creates every missing skeleton.**
  - **Criteria:** AC-01, AC-02
  - **Write paths:** `skills/sdlc-lite/scripts/sdlc.py`, `skills/sdlc-lite/templates/`, `tests/test_sdlc.py`
  - **Acceptance:** given a project or item without the file, when `sdlc new` is run for `plan`, `review`, `poc`, `pr`, `front`, `project-context`, or `implementation` (the last two without project files present), then dry run changes nothing and `--apply` creates the file with no branch; an existing file, missing item, or unknown kind is refused without changes
  - **Test:** new tests in `tests/test_sdlc.py`, one creation and one refusal per kind, failing before the change
  - **Gate:** `python3 -m unittest tests/test_sdlc.py`, `python3 tools/skill-security-gate.py`
- **T016-02 — `check` and approval apply structure and marker rules with the right severity.**
  - **Criteria:** AC-04, AC-05, AC-08, AC-09, AC-10
  - **Write paths:** `skills/sdlc-lite/scripts/sdlc.py`, `tests/test_sdlc.py`
  - **Acceptance:** given each artifact kind broken or with a leftover marker, when `check` or `state approved` runs, then it fails before approval and warns when approved or in a round; POC parts follow its `Status`; quoted markers pass
  - **Test:** tests per kind, per POC status, and for draft, approved, and round; a test that tables and templates agree
  - **Gate:** `python3 -m unittest tests/test_sdlc.py`, `python3 tools/skill-security-gate.py`
- **T016-03 — `check` validates the items the agent writes.**
  - **Criteria:** AC-06, AC-09, AC-10
  - **Write paths:** `skills/sdlc-lite/scripts/sdlc.py`, `tests/test_sdlc.py`
  - **Acceptance:** given a malformed task, `AC-XX`, `R-NN`, `P-NN`, `D-NN`, or `I-NN`, when `check` runs, then the finding names the item and the field to correct, with the severity of T016-02; well-formed items pass whatever their prose
  - **Test:** one failing and one passing case per item type
  - **Gate:** `python3 -m unittest tests/test_sdlc.py`, `python3 tools/skill-security-gate.py`
- **T016-04 — Instructions and documentation use the tool.**
  - **Criteria:** AC-03, AC-07, AC-08
  - **Write paths:** `skills/sdlc-lite/SKILL.md`, `skills/sdlc-lite/commands/`, `skills/sdlc-lite/guidelines/`, `skills/sdlc-lite/templates/`, `README.md`, `docs/index.html`, `docs/specs/cli-contract.md`, `tests/test_sdlc.py`
  - **Acceptance:** given each command that produces a `.sdlc/` file, when its instructions are read, then they create it with the tool and check it; hand editing is stated as strongly discouraged; the CLI contract lists the new kinds; this repository's project files and front pass `check`
  - **Test:** contract test for the new kinds; manual consistency and link review
  - **Gate:** `python3 -m unittest tests/test_sdlc.py`, `python3 tools/skill-security-gate.py`, `sdlc check docs/specs/cli-contract.md`
