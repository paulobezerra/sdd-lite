# SPEC — Extension contract

**ID:** 013-extension-contract · **Status:** approved · **Date:** 2026-12-27
**Branch:** `feature/013-extension-contract`
**Approved commit:** 3a4733a

<!-- Keep all section headings, header keys, Status values, and structural markers (Status, Approved commit, Blocked, Return to, AC-XX, Risk triggers, Open items, Status history, TNNN-XX, etc.) fixed in English; write prose in the project's configured artifact language. Fixed sections (5) are always included. Optional sections (7) are included ONLY when populated; never render empty headings or "None" placeholders. -->

## Origin

[improvements/extension-contract](../../backlog/improvements.md#extension-contract)

## Need

Authors of extensions (a runner, a dashboard, an editor plugin) need to read SDLC Lite state without parsing Markdown. `scripts/sdlc.py` already prints `--json` with `schema_version: 1`, but no document states which fields a consumer may rely on, and `.sdlc/project-context.md` says the tool is internal to the skill, so any field may change at any time. The failure shape is also not uniform: `check` findings and backlog front errors are objects (`code`, `message`, ...), while every other refusal is a list of plain strings (`main`, `scripts/sdlc.py`).

Desired outcome: a consumer lists specs, validates one, and reads its state from JSON alone, against a written contract.

## Scope

- **Included:** the extension contract, written into the existing `docs/specs/cli-contract.md` in its requirement and scenario format: the common envelope, exit codes, the compatibility rule tied to `schema_version`, the guaranteed fields of `list` (only without `--apply`), `check`, and `backlog`, and the statuses, headers, and paths frozen in item 004; every `--json` refusal as an object with `code` and `message`; a test consumer that uses only JSON; the matching change to the "`sdlc.py` is internal" statement in `.sdlc/project-context.md`; a README link.
- **Out of scope:** guaranteed fields of `new`, `state`, `evidence`, `round`, and `list --apply`; one code per refusal message; unsupervised execution, containers, model calls, or message channels; hooks or plugin APIs; writing state through the contract; new listing features (change records in `list`); Markdown body schemas.
- **Constraints and baseline:** standard library only; no new contract file; no stage command or guideline changes (no added token cost per stage); `workflow.md` stays the source of truth for frozen values; `schema_version` stays `1`, since nothing was published as a contract before. Adding a field keeps the version; removing, renaming, or retyping a contracted field raises it.

## Acceptance criteria

- **AC-01:** given a project with specs, when a test consumer runs only `--json` commands, then it lists the specs, validates one, and reads its `status` without opening any Markdown file.
- **AC-02:** given a refusal of any subcommand with `--json`, when it is printed, then it has `ok: false`, exit code 1, and every `errors` entry is an object with `code` and `message`; refusals that had only text use the single code `REFUSED`, existing codes and fields are kept, and no file changes. A usage error stays exit code 2 with no JSON.
- **AC-03:** given `docs/specs/cli-contract.md`, when a contracted JSON field, or a status, header, or artifact file name defined in `sdlc.py`, differs from it, then a unit test fails; `sdlc check` passes on the file.
- **AC-04:** given the current skill procedures, when the change is applied, then every command keeps its parameters, exit codes, success fields, and text output.

## Impacts and verifications

- **Risk triggers:** public contract change
- **Affected files, consumers, and contracts:** `docs/specs/cli-contract.md`, `skills/sdlc-lite/scripts/sdlc.py` (JSON error output), `tests/test_sdlc.py`, `.sdlc/project-context.md`, `README.md`; consumers of `--json`.
- **Applicable verification gate:** `python3 -m unittest tests/test_sdlc.py`, `python3 tools/skill-security-gate.py`, `sdlc check docs/specs/cli-contract.md`, manual consistency and link review.
- **Quick verifications:** ran `list`, `check`, `state`, and `backlog` with `--json` on this repository: success payloads carry `schema_version`, `ok`, `command`; refusals carry string errors; an invalid `--stage` exits 2 with plain text.

## Technical decision

- **Decision (2026-12-27):** Option B, documented in the existing `docs/specs/cli-contract.md`; text refusals use one generic code; `list` is covered only without `--apply`.
- **Rationale and accepted tradeoffs:** one error shape before publishing, and no guarantee without a consumer. The user preferred completing the existing capability file over a new one. Accepted: the fields of the mutating commands are not guaranteed, and the contract is read in the repository, not installed with the skill (`docs/specs/` is also excluded from the public site).

## Alternatives

### Option cards

#### Option A — Document the read-only commands as they are

- **Approach:** contract covers `list`, `check`, and `backlog`; `errors` is documented as "string or object". No change to `sdlc.py`.
- **Affected components:** contract document, tests, project context, README.
- **Estimated code impact:** low
- **Fit to criteria:** meets AC-01 to AC-04. Item decision 1 is met only for the read commands (⚠).
- **Benefits:** smallest delivery; freezes the least.
- **Costs and risks:** every consumer handles two error shapes, and unifying them later needs `schema_version: 2`.
- **Constraints or conditions:** None
- **Evidence:** `main`, `cmd_check`, `format_errors` in `scripts/sdlc.py`.

#### Option B — Read-only commands, one error shape

- **Approach:** as A, but every `errors` entry becomes an object with `code` and `message` before the contract is published. The envelope is documented for all seven commands; fields are guaranteed only for `list`, `check`, and `backlog`.
- **Affected components:** contract document, `sdlc.py` error output, tests, project context, README.
- **Estimated code impact:** low
- **Fit to criteria:** meets AC-01 to AC-04 (the only change under AC-04 is the failure shape). Item decision 1 is met only for the read commands (⚠).
- **Benefits:** one error shape; the mutating commands stay free to evolve.
- **Costs and risks:** existing tests that read string errors are updated.
- **Constraints or conditions:** None
- **Evidence:** same as A.

#### Option C — Contract for all seven commands

- **Approach:** as B, and also guarantee the fields of `new`, `state`, `evidence`, and `round`.
- **Affected components:** same as B, with a larger document and test.
- **Estimated code impact:** moderate
- **Fit to criteria:** meets AC-01 to AC-04 and item decision 1 in full.
- **Benefits:** an extension may also drive the flow.
- **Costs and risks:** every change to those payloads becomes a public contract change, with no consumer asking for it today.
- **Constraints or conditions:** None
- **Evidence:** `cmd_new`, `cmd_state`, `cmd_evidence`, `cmd_round` in `scripts/sdlc.py`.

### Viability matrix

| Criterion | Option A | Option B | Option C |
|---|---:|---:|---:|
| Consumer works through JSON only (AC-01) | ✓ | ✓ | ✓ |
| Whole `--json` output documented (item decision 1) | ⚠ | ⚠ | ✓ |
| One failure shape for consumers (effective) | ✗ | ✓ | ✓ |
| Tool stays free to change (agile) | ✓ | ✓ | ✗ |
| Small to build and keep (economical) | ✓ | ✓ | ⚠ |

**Legend:** ✓ meets · ✗ does not meet · ⚠ partial or conditional fit. Option cards explain the evidence behind every ⚠ and ✗. No scores or totals.

**Recommendation:** Option B. It meets the item's acceptance, fixes the only inconsistency a consumer would hit, and freezes nothing without a consumer. The accepted cost is that the output of the four mutating commands is not guaranteed.

**Decision requested:** answered; see `Technical decision`.

## Tasks

- **T013-01 — Published `--json` contract with one error shape.**
  - **Criteria:** AC-01, AC-02, AC-03, AC-04
  - **Write paths:** `docs/specs/cli-contract.md`, `skills/sdlc-lite/scripts/sdlc.py`, `tests/test_sdlc.py`, `.sdlc/project-context.md`, `README.md`
  - **Acceptance:** given a project with specs, when a consumer uses only `--json`, then it lists, validates, and reads state as the contract describes, and every refusal carries `code` and `message`.
  - **Test:** a refusal in JSON returns objects with `code: REFUSED` (fails today); the contract-versus-`sdlc.py` comparison (fails today); the JSON-only consumer.
  - **Gate:** `python3 -m unittest tests/test_sdlc.py`, `python3 tools/skill-security-gate.py`, `sdlc check docs/specs/cli-contract.md`
