# PLAN — Optional backlog by front

**Spec:** [spec.md](spec.md) · **Date:** 2026-12-23 · **Status:** approved
**Approved commit:** 0520866

## Delivery strategy

The work splits into the old-backlog removal, the `sdlc.py` changes in a fixed order, the `backlog` command text, and the docs. `sdlc.py` and `tests/test_sdlc.py` are shared by four tasks, so those run one after another; the `.md`-only removal of the old preference runs beside the first of them. Every task keeps the full test suite green and leaves the skill usable: `new` without `--from-backlog` keeps allocating as before (AC-08). Each task adds its own tests, so AC-10 is built up, not left to the end. Task 06 checks it all in a throwaway repo, with a second clone as the "known branch" case.

## Tasks

- **T010-01 — `sdlc.py` stops reading the old backlog.**
  - **Criteria:** AC-08.
  - **Precondition:** approved Spec; `python3 -m unittest tests/test_sdlc.py` passes.
  - **Scope:** remove `BACKLOG_PATH_RE`, `BACKLOG_ID_RE`, and the backlog reading in `collect_used_ids`, plus the `Backlog path` preference parsing; `allocate_item_id` uses only specs, bugs, changes, and branches. Move the tests that seed `.sdlc/backlog.md` to plain allocation tests.
  - **Write paths:** `skills/sdlc-lite/scripts/sdlc.py`, `tests/test_sdlc.py`.
  - **Acceptance:** given a project with a leftover `.sdlc/backlog.md` listing IDs, when `sdlc new spec x --apply` runs, then the ID ignores that file and allocation is unchanged for projects without it.
  - **TDD/characterization:** new test with a leftover `.sdlc/backlog.md` containing a high ID fails before the change (the ID is skipped); the existing allocation tests keep passing.
  - **Gate:** `python3 -m unittest tests/test_sdlc.py`.
  - **Dependencies:** none.

- **T010-02 — Init, Spec, Bug, and the contract stop mentioning the old backlog.**
  - **Criteria:** AC-08, AC-09.
  - **Precondition:** approved Spec.
  - **Scope:** `init` stops asking the backlog preference and stops creating `.sdlc/backlog.md`; the preference lines leave the project-context template; `spec` and `bug` drop the backlog-ID lookup and collision rules; `workflow.md` replaces the `.sdlc/backlog.md` path row with `.sdlc/backlog/<front>.md`, adds the item fields and the `Origin:` bug header, and removes the "planned extension" line; `branching.md`, `code.md`, and `review.md` lose any mention of the old file or item statuses. Do not add `backlog` command text here (T010-05).
  - **Write paths:** `skills/sdlc-lite/commands/init.md`, `skills/sdlc-lite/commands/spec.md`, `skills/sdlc-lite/commands/bug.md`, `skills/sdlc-lite/commands/code.md`, `skills/sdlc-lite/commands/review.md`, `skills/sdlc-lite/guidelines/workflow.md`, `skills/sdlc-lite/guidelines/branching.md`, `skills/sdlc-lite/templates/project-context.md`.
  - **Acceptance:** given the skill folder, when searched for `.sdlc/backlog.md`, `Backlog path`, and the statuses `spec created` and `pending` as item statuses, then none remain in these files; `workflow.md` shows the new path row and fields.
  - **TDD/characterization:** the search above returns hits before the change; the unit tests are unaffected.
  - **Gate:** the search; manual link and consistency review of the edited files; `python3 tools/skill-security-gate.py`.
  - **Dependencies:** none.

- **T010-03 — `sdlc new --from-backlog` creates a spec or bug from an item.**
  - **Criteria:** AC-03, AC-05, AC-07 (index `Front`), AC-10 (refusals, repeat, missing marker).
  - **Precondition:** T010-01 done.
  - **Scope:** rewrite `templates/backlog.md` (front objective, items as `### <item-title>`, optional `- **Key:**`, no state); add `Origin:` to `templates/bug.md`; in `templates/spec.md` replace the `Origin` example (still `../../backlog.md`) with a link to the front item, `../../backlog/<front>.md#<item>`. Add `--from-backlog <front>/<item>` to `new spec|bug`, refused together with `--id` or a slug. Slug and default title come from the item; ID is the `Key` (validated like `--id`) or the next free `NNN`. Record the origin (`Origin` section in `spec.md`, header line in `bug.md`, link `../../backlog/<front>.md#<item>`) and append the `- **ID:**` line inside the matched item block only, refusing when the block does not match exactly. Refuse, before any side effect and with a message naming the reason: unknown front or item; item already has an `ID`; the ID recorded for that item on any known branch (local and `origin` refs, via `git show`); item missing from the front file on `origin/<base>`. A missing template marker is an error, never silent. A second identical run changes nothing. `.sdlc/index.md` keeps only specs, with `Front` from the link.
  - **Write paths:** `skills/sdlc-lite/scripts/sdlc.py`, `skills/sdlc-lite/templates/backlog.md`, `skills/sdlc-lite/templates/bug.md`, `skills/sdlc-lite/templates/spec.md`, `tests/test_sdlc.py`.
  - **Acceptance:** given front `checkout` with 3 items (one keyed), when `new spec --from-backlog checkout/<keyed>` and `new bug --from-backlog checkout/<other>` run with `--apply`, then the spec ID is the key, the bug ID is the next free `NNN`, each artifact links its item, each item has its `ID` line, the third item is byte-identical, and the index has one row (the spec, with its front); each refusal case exits non-zero with no change.
  - **TDD/characterization:** tests for each AC-05 refusal, the repeat case, the missing marker, and the `--id` conflict fail before the change (flag unknown); allocation tests without the flag keep passing.
  - **Gate:** `python3 -m unittest tests/test_sdlc.py`.
  - **Dependencies:** T010-01.

- **T010-04 — Approval commit carries the item's `ID` line.**
  - **Criteria:** AC-04, AC-10.
  - **Precondition:** T010-03 done.
  - **Scope:** in `state approved --apply` (spec and bug), also stage the item's front file in `C1` when its only change against `HEAD` is the `ID` line of the approved item (found through the `Origin` link); `C2` stays header-only (plus `.sdlc/index.md` for a spec). Any other uncommitted change in that front file stops the approval before any commit and names the file. Dry-run reports the same decision.
  - **Write paths:** `skills/sdlc-lite/scripts/sdlc.py`, `tests/test_sdlc.py`.
  - **Acceptance:** given the spec and the bug from T010-03, when each is approved, then `C1` holds the artifact and the `ID` line, `C2` only the header (and index for the spec), and `git status` is clean; given an extra edit in the front file, then the approval stops with no commit and names the file.
  - **TDD/characterization:** both tests fail before the change (the `ID` line is left uncommitted); approval of items with no `Origin` is unchanged.
  - **Gate:** `python3 -m unittest tests/test_sdlc.py`.
  - **Dependencies:** T010-03.

- **T010-05 — `sdlc backlog` front view.**
  - **Criteria:** AC-02, AC-06, AC-07, AC-10.
  - **Precondition:** T010-04 done.
  - **Scope:** new read-only subcommand `sdlc backlog [<front>] [--json]`, no fetch, no write. Without a front: each front with item count and computed state (`active` | `finished`). With a front: each item with its ID and state `no spec or bug` | `in progress` | `delivered`, plus the front state. `delivered` = the item's `review.md` has `Result: pass` on `origin/<base>`; `in progress` = the item's folder exists in the working tree or on any known branch; IDs on the front file of any known branch count; an ID with no folder anywhere is `missing`, with a warning and exit 0. `finished` = at least one item and all `delivered`. Add text formatting, `--root`, and `--json` (`schema_version: 1`) like the other subcommands.
  - **Write paths:** `skills/sdlc-lite/scripts/sdlc.py`, `tests/test_sdlc.py`.
  - **Acceptance:** given front `checkout` after T010-03 and a second front `payments`, when `sdlc backlog` and `sdlc backlog checkout` (and `--json`) run, then both fronts are `active` with their counts, each item shows the right ID and state, an ID recorded only on another known branch is shown, a missing folder shows `missing` with a warning and exit 0, an all-`delivered` front is `finished` and becomes `active` when an item is added, and after the front file is deleted `sdlc list` and `sdlc check` still pass with the index `Front` kept.
  - **TDD/characterization:** tests for each state, the front state, `missing`, the no-write/no-fetch property, and the deleted front fail before the change (subcommand unknown).
  - **Gate:** `python3 -m unittest tests/test_sdlc.py`.
  - **Dependencies:** T010-04.

- **T010-06 — `backlog` command, dispatch, and the docs.**
  - **Criteria:** AC-01, AC-02, AC-08, AC-09, AC-10, AC-11.
  - **Precondition:** T010-02 and T010-05 done.
  - **Scope:** write `commands/backlog.md`: create and extend `.sdlc/backlog/<front>.md` from the template (objective, items in order, kebab-case unique titles, optional `Key`, free text unvalidated, no state); after every create or change, warn that the front must be on the base branch before it can generate a spec or bug and offer to commit and push only that file, doing so only on explicit OK. Add `backlog` to the `SKILL.md` dispatch table, stage-to-files map, and CLI table (`sdlc backlog`, `new --from-backlog`). `spec.md` and `bug.md` commands accept an item as input via `--from-backlog`, and free text behaves as before. Update the approval protocol text where it says `C1` carries only the approved file, so it reflects the front's `ID` line: `guidelines/workflow.md` (approval commit protocol), and the `C1 → C2` wording in `commands/spec.md`, `commands/bug.md`, and `commands/plan.md` (plan unchanged in behavior, wording kept consistent), and the `state` row in `SKILL.md`. Add `backlog` to the `short_description` in `agents/openai.yaml`. Update `README.md`, `docs/index.html` (command list and artifact paths), and `CHANGELOG.md` (breaking note: old `.sdlc/backlog.md` and the Init preference no longer used, no migration).
  - **Write paths:** `skills/sdlc-lite/commands/backlog.md`, `skills/sdlc-lite/commands/spec.md`, `skills/sdlc-lite/commands/bug.md`, `skills/sdlc-lite/commands/plan.md`, `skills/sdlc-lite/guidelines/workflow.md`, `skills/sdlc-lite/SKILL.md`, `skills/sdlc-lite/agents/openai.yaml`, `README.md`, `docs/index.html`, `CHANGELOG.md`.
  - **Acceptance:** given the finished change, when the skill, README, docs page, and templates are searched, then `backlog` appears in `SKILL.md`, README, the docs page, and `workflow.md`, and nothing mentions `.sdlc/backlog.md`, the backlog preference, or `pending`, `spec created`, `delivered` as item statuses; `backlog.md` states the base-branch warning and the explicit-OK rule.
  - **TDD/characterization:** the search for the old terms and for `backlog` in the four places is the check; run it before (fails) and after (passes).
  - **Gate:** the searches; manual link, consistency, and diff review of the `.md` files and the docs page; `python3 -m unittest tests/test_sdlc.py`; `python3 tools/skill-security-gate.py`; a throwaway-repo run of AC-01 to AC-08 and AC-11 with the real tool, including a second clone for the known-branch case.
  - **Dependencies:** T010-02, T010-05.

## Execution waves

- **Wave 1:** T010-01, T010-02.
- **Wave 2:** T010-03.
- **Wave 3:** T010-04.
- **Wave 4:** T010-05.
- **Wave 5:** T010-06.

## Risks and final verification

- The tool edits one line of a user-authored file: the match must be exact within the item block, and the refusal and approval-staging tests are the guard against a stray or uncommitted edit.
- Known-branch checks depend on local and `origin` refs only; the throwaway run in T010-06 uses a second clone to prove an ID recorded elsewhere is seen.
- Frozen contract change (path, command, fields, `Origin:` header, removed preference) must match in `workflow.md`, `SKILL.md`, README, and docs; the T010-06 search covers this.
- Every criterion AC-01 to AC-11 appears in at least one task, and each task delivers an identifiable criterion.
