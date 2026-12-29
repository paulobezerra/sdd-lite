# SPEC — Optional backlog by front

**ID:** 010-backlog-by-front · **Status:** approved · **Date:** 2026-12-23
**Branch:** `feature/010-backlog-by-front`
**Approved commit:** 9c2a111

<!-- Keep all section headings, header keys, Status values, and structural markers (Status, Approved commit, Blocked, Return to, AC-XX, Risk triggers, Open items, Status history, TNNN-XX, etc.) fixed in English; write prose in the project's configured artifact language. Fixed sections (5) are always included. Optional sections (7) are included ONLY when populated; never render empty headings or "None" placeholders. -->

## Origin

Item 010 of the improvement backlog: [sdlc-lite-backlog-de-melhorias.md](../../../sdlc-lite-backlog-de-melhorias.md), as reopened and rewritten by the user on 2026-12-23 (decisions 2, 3, and 4 changed; the backlog file already carries the new text). Archiving is item 015 and is out of scope here.

## Need

Whoever shapes work for SDLC Lite (the user, QA, PO, several devs at once) has no place to give each line of work its direction before it becomes specs or bugs. The only intake is a single `.sdlc/backlog.md`, created by Init on a yes/no question, which carries execution status (`pending` → `spec created` → `delivered`) that duplicates what the specs and the index already say, and reserves IDs from hand-written text.

Wanted: an optional `backlog` command that creates one file per front, `.sdlc/backlog/<front>.md`, whose objective gives the front its direction. Several fronts can be active at once. Each item has a title, optionally an external key (Jira, Businessmap), and free text, written in the order the items should be done; nothing classifies a front or an item by type of work. An item becomes a spec or a bug through `sdlc new` and receives its ID then (the external key, when it has one). The tool shows the view of a front: each item, its ID, and whether it is without spec or bug, in progress, or delivered. Whether a front is finished is computed, never stored.

## Scope

- **Included:**
  - New command `backlog` (`commands/backlog.md`, dispatch and stage-to-files map in `SKILL.md`) that creates and extends `.sdlc/backlog/<front>.md` from a new template: front objective plus items, no execution state.
  - Minimal model: the front objective, then items in the order they should be done. An item has only three fixed parts: a `### <item-title>` heading (lowercase kebab-case, unique inside the front, also the slug of the spec or bug), an optional `- **Key:** <external ID>` line, and a tool-written `- **ID:** <id>` line that appears when the item becomes a spec or bug. Everything else in the item is free text: no required field, no validation, no type or classification of front or item. How content varies from item to item is the user's choice (the improvement backlog file is only an example of that variation, not a structure to copy).
  - `backlog` warns, whenever it creates or changes a front, that the front must be on the base branch before it can generate a spec or bug, and offers to commit and push it, doing so only with the user's explicit OK in that session.
  - `sdlc new <spec|bug> --from-backlog <front>/<item>`: slug and default title come from the item; ID is the item's `Key` when present (validated like `--id`), otherwise the next free `NNN`; `--id` and a slug argument are not accepted together with it. It records the origin (the `Origin` section of `spec.md`; a header line `Origin:` in `bug.md`, linking `../../backlog/<front>.md#<item>`) and writes the `ID` line on the item.
  - Refusals before any side effect: unknown front or item; item already has an `ID` line; the item's front file records an ID for that item name on any known branch (local and `origin` refs); the item does not exist in the version of the front file on `origin/<base>` (so it would not exist on the new branch).
  - Approval commit (`sdlc state approved --apply`; `C2` keeps carrying `.sdlc/index.md` for a spec, as today) also stages the front file when its only change against `HEAD` is the `ID` line of the approved item, so that line is part of `C1` and no loose change is left; any other uncommitted change in the front file stops the approval before any commit.
  - Front view, read-only: `sdlc backlog [<front>] [--json]`. Without a front, lists the fronts with item counts and computed state (`active` | `finished`). With a front, lists each item with its ID and state `no spec or bug` | `in progress` | `delivered`, plus the computed front state. `delivered` = the item's `review.md` has `Result: pass` on `origin/<base>`; `in progress` = the item's folder exists in the working tree or on any known branch without that; IDs recorded on the front file of any known branch count. An ID with no folder anywhere is reported as `missing` with a warning (exit 0). A front is `finished` when it has at least one item and all are `delivered`; it is `active` otherwise, so a new item reactivates it. The view reads known refs only and does no fetch.
  - `.sdlc/index.md` is unchanged: specs only, `Front` from the `Origin` link; items without spec and all bugs stay out of it.
  - Backlog is opt-in by the command itself: Init stops asking the backlog preference and stops creating `.sdlc/backlog.md`; the `spec` and `bug` commands accept a backlog item as input and drop the backlog-ID lookup and collision rules; `sdlc.py` stops reading `.sdlc/backlog.md`, the `Backlog path` preference, and backlog IDs for allocation.
  - Frozen contract in `guidelines/workflow.md`: the path row for `.sdlc/backlog/<front>.md` replaces `.sdlc/backlog.md`, the `Origin:` bug header and the item fields are added, and the "planned extension" line is removed.
  - README, `docs/index.html`, `CHANGELOG.md` (breaking note: the old `.sdlc/backlog.md` and the Init preference are no longer used; no migration, per item 001's no-legacy rule) and tests.
- **Out of scope:** archiving or removing items (item 015); migrating an existing `.sdlc/backlog.md`; the `doc` command (011); changing the flows or states of spec, plan, bug, code, or review; any status or progress stored in the backlog; fetching from `origin` in the front view. A front deleted by hand stays allowed.
- **Constraints and baseline:** `sdlc.py` stays one stdlib file with the single `run_git` helper (`show` and `for-each-ref` are already allowed commands); `sdlc.py` is internal to the skill, so changing its parameters is not a public contract change provided every `.md` reference and the docs are updated in the same change. Verified baseline in `scripts/sdlc.py`: `collect_used_ids` reads backlog files (`BACKLOG_PATH_RE`, `BACKLOG_ID_RE`); `extract_front` derives the index `Front` from an `Origin` link to `backlog/<front>.md` and still matches a link with an `#<item>` anchor; `branch_item_folders` and `find_item_on_branches` already list item folders on local and `origin` branches; `state approved` stages only the artifact file; `insert_header_line` exists; `bug.md` has no `Origin`. Tests in `tests/test_sdlc.py` seed `.sdlc/backlog.md`.

## Acceptance criteria

- **AC-01:** given a project with no backlog, when the user runs `backlog` for front `checkout` with an objective and 3 items in order (one with an external key, and items whose free text differs in kind and length, one of them with no text beyond the title), then `.sdlc/backlog/checkout.md` exists with the objective and the 3 items in that order, no status, progress, approval, or type field, no required field other than the title, and `sdlc` validates the file's structure and not its prose; Init was not needed for a backlog preference.
- **AC-02:** given front `checkout` and a second front `payments` created independently, when `sdlc backlog` runs, then both are listed as `active` with their item counts, and creating or editing one front file never touches the other.
- **AC-03:** given the 3 items, when `sdlc new spec --from-backlog <Key> --apply` (the keyed item's `Key`; `sdlc` finds the item in the fronts) and `sdlc new bug --from-backlog checkout/<other-item> --apply` (an item with no `Key`) run, then the spec's ID is that `Key`, the bug's ID is the next free `NNN`, each artifact records the link to its item, each item shows its `ID` line, the third item is byte-identical to before, and `.sdlc/index.md` has a row only for the spec (with the front) and none for the bug or the item without ID.
- **AC-04:** given the spec and the bug created as in AC-03, each item approved by the user before the same working copy creates the next item of the same front, when `sdlc state <target> approved --apply` runs on each, then `C1` contains the artifact and the item's `ID` line, `C2` only the header (plus `.sdlc/index.md` for the spec, as today), and `git status` shows no leftover change; when the front file has any other uncommitted edit, including the `ID` line of another item created out of that order, the approval stops before any commit, naming the file.
- **AC-05:** given an unknown front, an unknown item, an item that already has an `ID` line, an item whose ID is recorded on another known branch, an item that is missing from the front file on `origin/<base>`, a `Key` that no item has or that items of more than one front have (all of them named), when `sdlc new --from-backlog` runs (dry-run or `--apply`), then it exits non-zero with a clear message naming the reason and no side effect (no fetch-dependent change, branch, folder, item edit, or index change); running the successful command twice changes nothing the second time.
- **AC-06:** given front `checkout` after AC-03, when `sdlc backlog checkout` (and `--json`) runs, then each item shows its ID and state: the item without ID `no spec or bug`, the item whose folder exists on any known branch `in progress`, and an item whose `review.md` has `Result: pass` on `origin/<base>` `delivered`; an ID recorded only on another known branch is still shown; an ID with no folder anywhere is shown `missing` with a warning and exit code 0; the command writes nothing and does no fetch.
- **AC-07:** given a front whose items are all `delivered`, when `sdlc backlog` runs, then the front is `finished`; when a new item is added, then it is `active` again; no front state is written in any file; and after the front file is deleted by hand, `sdlc list` and `sdlc check` still pass and the index rows of its specs keep their `Front` value.
- **AC-08:** given a demand with no backlog item, when `spec` or `bug` runs with free text, then it behaves exactly as before and needs no front file; a `new` without `--from-backlog` allocates IDs as before.
- **AC-09:** given the finished change, when the skill, README, docs page, and templates are searched, then no instruction mentions `.sdlc/backlog.md`, the backlog preference in project context, or the statuses `pending`, `spec created`, `delivered` as backlog item statuses; `backlog` is listed in `SKILL.md`, README, the docs page, and the frozen contract in `workflow.md`.
- **AC-10:** given the finished change, when `python3 -m unittest tests/test_sdlc.py` and `python3 tools/skill-security-gate.py` run, then both pass, and the tests cover each refusal and the repeat case of AC-05, the approval commit of AC-04, the states and front state of AC-06 and AC-07, and a missing template marker (error, never silent).
- **AC-11:** given `backlog` creates or changes a front, when it finishes, then it tells the user that the front must be on the base branch to generate a spec or bug and offers to commit and push it; with no explicit OK nothing is committed or pushed, and with the OK only that front file is committed and pushed.

## Impacts and verifications

- **Risk triggers:** public contract change (frozen artifact path `.sdlc/backlog.md` → `.sdlc/backlog/<front>.md`, new command `backlog`, new item fields and `Origin:` bug header, and a removed Init preference, all frozen or documented in `workflow.md`, `SKILL.md`, and README)
- **Affected files, consumers, and contracts:** `skills/sdlc-lite/SKILL.md`, `commands/backlog.md` (new), `commands/spec.md`, `commands/bug.md`, `commands/init.md`, `guidelines/workflow.md`, `guidelines/branching.md`, `templates/backlog.md`, `templates/bug.md`, `templates/spec.md`, `templates/project-context.md` (preference lines), `scripts/sdlc.py`, `tests/test_sdlc.py`, `README.md`, `docs/index.html`, `CHANGELOG.md`, `sdlc-lite-backlog-de-melhorias.md` (already updated). Consumers: projects with an existing `.sdlc/backlog.md` (no migration; noted in the changelog).
- **Applicable verification gate:** `python3 -m unittest tests/test_sdlc.py`; `python3 tools/skill-security-gate.py`; manual consistency, link, and diff review of the `.md` files and the docs page; a throwaway-repo run of AC-01 to AC-08 and AC-11 with the real tool, including a second clone as the "known branch" case.
- **Quick verifications:** none run; the decision below depends only on reading `sdlc.py` and the templates.

## Technical decision

- **Decision (2026-12-23):** Option B. The item is identified by its name inside its front; `sdlc new --from-backlog` allocates (or takes the external key as) the ID and writes it back as one tool-owned `ID` line, committed with the approval.
- **Rationale and accepted tradeoffs:** no ID is consumed or chosen at intake, which fits the "nothing mechanical by hand" value, and an external key becomes the ID directly. Accepted cost: the tool edits one line of a file the user authors, limited to the matched item block, refused when the block does not match exactly, and never left uncommitted.

## Alternatives

### Option cards

#### Option A — Item carries its own ID from intake

- **Approach:** each item gets a full ID when written in the front and the spec or bug takes it; no write-back to the backlog.
- **Affected components:** `sdlc.py` (ID allocation at intake, backlog scan kept in `collect_used_ids`), `backlog` command, templates, `spec` lookup rules.
- **Estimated code impact:** moderate
- **Fit to criteria:** meets AC-03 to AC-11 in outcome; partial on "the item receives the ID when it becomes a spec or bug", because the ID exists before that moment.
- **Benefits:** the tool never edits a user-authored file; ID known at intake.
- **Costs and risks:** IDs consumed by intentions that never become work; an allocation step at intake (mechanical, by hand or by another tool command); keeps the collision rules (bare number vs. backlog item) in `spec`; an external key still needs a separate rule.
- **Constraints or conditions:** none.
- **Evidence:** `collect_used_ids` and `BACKLOG_ID_RE` in `scripts/sdlc.py`; collision rules in `commands/spec.md` section 1.

#### Option B — Item identified by name; `sdlc new` writes the ID back (chosen)

- **Approach:** an item is a `### <item-name>` block; `sdlc new --from-backlog` creates the spec or bug, records the origin, and appends the `ID` line; the approval commit carries that line.
- **Affected components:** `sdlc.py` (`new`, `state approved` staging, new `backlog` view; backlog ID scan and `Backlog path` regex removed), `backlog` command, templates, `spec` and `bug` commands simplified.
- **Estimated code impact:** moderate
- **Fit to criteria:** AC-01 to AC-11 met as written.
- **Benefits:** no IDs consumed at intake, no collision rules, external key maps straight to the ID, backlog can be written by hand or by agent with no tool.
- **Costs and risks:** the tool edits a user-authored file (one appended line); needs the refusal checks across known branches and the approval-commit staging rule.
- **Constraints or conditions:** edit limited to the matched item block; refused if the block cannot be matched exactly.
- **Evidence:** `cmd_new`, `scaffold_item`, `insert_header_line` and the `state approved` staging in `scripts/sdlc.py`; `extract_front` already derives the index `Front` from the `Origin` link.

### Viability matrix

| Criterion | Option A | Option B |
|---|---:|---:|
| Item receives its ID when it becomes a spec or bug (AC-03) | ⚠ | ✓ |
| No side effect on refusal, repeat changes nothing (AC-05) | ✓ | ✓ |
| Backlog holds no state, index holds only specs (AC-03, AC-09) | ✓ | ✓ |
| No mechanical ID step left to the agent at intake | ✗ | ✓ |
| `sdlc new` never edits a user-authored file | ✓ | ⚠ |
| Less code and fewer rules in `spec` and `sdlc.py` | ⚠ | ✓ |

**Legend:** ✓ meets · ✗ does not meet · ⚠ partial or conditional fit. Option cards explain the evidence behind every ⚠ and ✗. No scores or totals.

**Recommendation:** Option B (chosen by the user on 2026-12-23).

**Decision requested:** none pending; this does not approve the Spec.
