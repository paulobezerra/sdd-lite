# REVIEW — Optional backlog by front

**Source:** feature: [spec.md](spec.md) · [plan.md](plan.md) · **Date:** 2026-12-24 · **Status:** complete · **Result:** pass · **Self-review:** unknown
**Verdict:** round 7 passes, awaiting user acceptance: 0 open `critical`, 0 open `major`, 2 open `minor` (R-10, R-11), 0 open blocking `P-NN`.

## Baseline and limits

- **Contract:** `I-01` to `I-03` of `execution.md` `## Round 7`, plus `spec.md` (`Approved commit: 9c2a111`, AC-03 and AC-05 changed in this round) and `plan.md` (`Approved commit: 0520866`). `sdlc check --stage review --round` passes.
- **Delivery:** `63b6070..a98b259` on `change/010-r6`. Round 6 was never reviewed, so `35eee85..63b6070` was read with it: round 7 reverts its agent-side lookup. The working tree was clean at the start of the audit. `execution.md`: `Mode: direct`, `Status: SUCCESS`.
- **Publication:** not proven. `change/010-r6` has no upstream; the local `origin/main` is at `35eee85` (not fetched in this audit).
- **Scope:** `sdlc.py`, tests, `SKILL.md`, `commands/spec.md`, `commands/bug.md`, `commands/backlog.md`, README, docs page, CHANGELOG, `spec.md`, `execution.md`, and the round marker. No `poc/` branch exists.
- **Checks run now** (2026-12-24, Python 3.13.3):
  - `python3 -m unittest tests/test_sdlc.py`: pass, 86 tests.
  - `python3 tools/skill-security-gate.py`: pass, 1 approved finding (`AST4`), 0 unapproved.
  - `git diff --check 35eee85..HEAD`: pass.
  - Throwaway-repo runs of `new --from-backlog` by `Key` and by `<front>/<item>`, unknown and wrong-case `Key`, a front with invalid UTF-8 (R-10), and a front not yet fetched (R-11).
- **Not run:** `spec <Key>` and `bug <Key>` by an agent in a fresh session. The agent behavior rests on the command text.
- **Procedure note:** the review followed the installed skill, which differs from the branch's `skills/sdlc-lite/`; the probes and the final checks used the branch's `sdlc.py` or its tests.

## Verified requirements

| Criterion | Task | State | Evidence |
| --- | --- | --- | --- |
| AC-01 | T010-06, I-01 | met | New text (structure, not prose); tests and probes; R-06 closed the structural gap. Command not exercised by an independent agent. |
| AC-02 | T010-05, T010-06 | met | Tests; prose field lines no longer break the list (R-02). |
| AC-03 | T010-03, I-01 | met | Updated text (spec by `Key`); tests and probes. |
| AC-04 | T010-04 | met | Re-approved text; tests cover approve-then-create and the stop on another front change. |
| AC-05 | T010-03, I-01 | met | Updated text; unknown and repeated `Key` refused, tests and probes. R-10 is a crash outside the listed refusals. |
| AC-06 | T010-05 | met | Tests. |
| AC-07 | T010-05 | met | Unterminated blocks no longer hide items (R-01); tests and probes. |
| AC-08 | T010-01, T010-02 | met | Tests; see R-11 for a front not yet fetched. |
| AC-09 | T010-02, T010-06 | met | Search. |
| AC-10 | all | met | Tests and security gate pass (R-07 resolved). |
| AC-11 | T010-06 | met by text | `commands/backlog.md` section 2; not exercised by an independent agent. |

## Findings

- **R-01 — Free text can hide the following items.** **Severity:** critical. **Status:** resolved. **Evidence:** `front_items` in `skills/sdlc-lite/scripts/sdlc.py` treats any `<!--` or unclosed code fence in an item as opening a block. Run: item `one` with the inline text `` `<!--` `` followed by item `two` lists only `one`; with `one` delivered, `sdlc backlog p` printed `p · finished`. An unclosed fence also hides `two`. **Impact:** items disappear from the view with no warning, `--from-backlog` cannot find them, and a front with pending work is reported finished (AC-07). **Correction:** a comment or fence opened inside an item must not hide a later `### ` heading that the user wrote; at minimum ignore inline code when looking for `<!--`, and never close the view silently on an unterminated block. **Acceptance and test:** both inputs list `one` and `two`, and the front stays `active`. **Re-audit:** fixed in `09f4577`; both inputs list `one` and `two`.
- **R-02 — Field-like lines in free text are read as fields.** **Severity:** critical. **Status:** resolved. **Evidence:** `front_items` matches `- **Key:**` and `- **ID:**` anywhere in the item block. Run: an item with a `Key` line and a later prose bullet `- **Key:** the primary key` made `sdlc backlog p` and `sdlc backlog` (all fronts) fail with `more than one 'key' line`; a prose bullet `- **ID:** customer number` was reported as the item's ID, state `missing`. By code reading, `new --from-backlog` of another item in that file, and a copy of the file on any known branch, go through the same parser. **Impact:** `sdlc` rejects or misreads free text that the spec says it does not validate (AC-01, AC-02). **Correction:** read `Key` and `ID` only from the lines directly under the heading, where the template and D-03 put them. **Acceptance and test:** both inputs list the items normally, with no ID taken from prose. **Re-audit:** fixed in `09f4577`; `Key` and `ID` are read only directly under the heading.
- **R-03 — The skill description does not mention `backlog`.** **Severity:** minor. **Status:** resolved. **Evidence:** the `description` in `skills/sdlc-lite/SKILL.md` frontmatter lists `init, spec, plan, bug, code, review`; `agents/openai.yaml` was updated. **Impact:** an agent may not load the skill for a request to shape a backlog. **Correction:** add `backlog` and its trigger phrase to the description. **Acceptance and test:** the description names it. **Re-audit:** fixed in `d64a673`; the description names `backlog` and its trigger.
- **R-04 — The backlog text cited as origin is not committed.** **Severity:** minor. **Status:** resolved. **Evidence:** `git status` shows `sdlc-lite-backlog-de-melhorias.md` modified; the spec lists it as already updated. **Impact:** a pull request from this branch would not carry the rewritten item 010 or item 015. **Correction:** commit the file, with the user's OK. **Acceptance and test:** the file is clean. **Re-audit:** committed in `c50de7f`; the tree was clean at the start of the re-audit.
- **R-05 — README does not say where the `Key` line goes.** **Severity:** minor. **Status:** resolved. **Evidence:** `README.md` line 57 calls `- **Key:**` optional without position; `commands/backlog.md` and the template require it directly under the heading. **Impact:** a front written by hand with `Key` after some text gets the next `NNN` instead of the external key, with no warning. **Correction:** add "directly under the heading" to that sentence. **Acceptance and test:** README, command, and template agree. **Re-audit:** fixed in `496b1f8`.

- **R-06 — A heading without a space drops an item silently.** **Severity:** major. **Status:** resolved. **Evidence:** `FRONT_HEADING_RE` in `skills/sdlc-lite/scripts/sdlc.py` requires a space or end of line after `##`/`###`. Run: a front with items `### one` and `###two` passes `sdlc check` (exit 0), and `sdlc backlog p` lists only `one`. **Impact:** a typo makes an item disappear with no warning, `--from-backlog` cannot find it, and the front can be reported `finished` while that work is pending. It also contradicts I-01 and the delivered text ("no other line starts with `##` or `###`" in `workflow.md` and `commands/backlog.md`). **Correction:** `code R-06`: report a line starting with `##` or `###` without the space, leaving `####` and deeper as decided by the user or by the current behavior. **Acceptance and test:** `###two` and `##Items` fail `check` with line and reason; a test covers both. **Re-audit:** fixed in `adb9fd0`; both inputs fail with line and reason, tests cover both, and `####` and deeper stay free (D-15).

- **R-07 — A unit test fails after the template wording change.** **Severity:** critical. **Status:** resolved. **Evidence:** `23805dd` changed the `Key` placeholder in `skills/sdlc-lite/templates/backlog.md`; `tests/test_sdlc.py` still replaces the old text `<external ID, only when one exists>`, so the filled template keeps the placeholder and `check` rejects it at line 17. Rounds 3 and 4 did not run the unit tests. **Impact:** AC-10 is broken and a mandatory gate fails. The product behavior is unaffected. **Correction:** `code R-07`: make the test replace the current placeholder, in a way that fails clearly if the text changes again (for example, assert the placeholder is in the template). **Acceptance and test:** `python3 -m unittest tests/test_sdlc.py` passes all 84 tests. **Re-audit:** fixed in `62169a6`; the test asserts that the placeholder is in the template before replacing it, and the 84 tests pass.
- **R-08 — "Numbered front" can include task-manager keys.** **Severity:** minor. **Status:** resolved. **Evidence:** `commands/backlog.md` section 2.1 says that in a front "already numbered" a new item takes the next number of its sequence, and nothing is stored to tell the command's numbering from keys copied from a source. **Impact (inference, not exercised):** in a front with `PAY-101` from Jira, an agent could write `PAY-102` for a new item that has no task, which may be another task's identifier. **Correction:** say that a sequence is continued only when its prefix is the front's numbering, never for identifiers that came from a source. **Acceptance and test:** the command text states it. **Re-audit:** fixed in `51cf660`; `commands/backlog.md` section 2.1 counts a front as numbered only when its `Key`s follow the front's own numbering, and never continues identifiers from a source.
- **R-09 — CHANGELOG omits sources and numbering.** **Severity:** minor. **Status:** resolved. **Evidence:** the item 010 entries of `CHANGELOG.md` do not mention fronts from links or connected tools, or the numbered `Key` (D-16 and D-20 left it out because the rounds did not name it). **Impact:** the release notes miss a user-visible behavior. **Correction:** add one sentence to the item 010 entry. **Acceptance and test:** the entry names both. **Re-audit:** fixed in `2e26752`; the item 010 entry names the sources and the numbering.

- **R-10 — A front that is not UTF-8 crashes every lookup by `Key`.** **Severity:** minor (first recorded as `major`; lowered because it needs a corrupted front, changes nothing, breaks no `AC-XX`, scope, or convention, and `<front>/<item>` still works). **Status:** open. **Evidence:** `find_item_by_key` in `skills/sdlc-lite/scripts/sdlc.py` reads every known front with `read_front` before any validation. Run: with a valid `checkout` front and an unrelated `legacy.md` holding one invalid byte, `new spec --from-backlog PROJ-7` ends in a `UnicodeDecodeError` traceback, also with `--json`. **Impact:** `spec <Key>` and `bug <Key>`, now the main way to call an item, stop working because of another front, and the message does not name the file (I-01 of round 7). Nothing is changed on disk. **Correction:** `code R-10`: report the file and line, as `front_file_errors` does, or skip a front that cannot be decoded and cannot hold the item. **Acceptance and test:** the same input gives no traceback; a test covers it.
- **R-11 — A front not yet fetched is taken as free text.** **Severity:** minor. **Status:** open. **Evidence:** `new` fetches only with `--apply`, and `commands/spec.md` and `commands/bug.md` treat "no item has that `Key`" on the preview as free text. Run: after a teammate pushes a front, the preview of `PAY-1` answers `No backlog item has Key 'PAY-1'`; after `git fetch` it finds `payments/pay`. A `Key` typed in another case (`proj-7`) takes the same path. **Impact (inference, not exercised):** the agent may write a spec without the item's text and link. **Correction:** make the command text say that no item was found for that ID, and offer to fetch, before treating a `Key`-like input as free text. **Acceptance and test:** both commands say so.

## Decision audit

- **P-01 — Two items of one front cannot be approved after being created in sequence.** **Status:** resolved. **Source:** `execution.md` `## Spec deviations` (D-05). **Criterion:** AC-04, applied to the artifacts of AC-03. **Impact:** reproduced: after `new spec` and `new bug` from `checkout`, both `state approved --apply` stop with `uncommitted changes other than the ID line`; the user must commit or undo the front by hand. AC-04 asks for a clean approval of both and also for a stop on "any other uncommitted edit", and the other item's `ID` line is such an edit. **Classification:** blocking. **Correction:** `spec`. Recommended: each approval commits only its own item's `ID` line and accepts tool-written `ID` lines of other items, which stay uncommitted until their own approval; any other edit still stops. D-05 says this needs a Git call outside the allowed set; inference, not tested: writing the reduced file, committing it with the existing `add`/`commit`, and restoring the content would not. **Re-audit:** resolved by the user's decision in `spec`: AC-04 was rewritten and re-approved (`196d7da`) to require approving one item before creating the next, and to stop on another item's `ID` line. The code already does this; `README.md` states it.

D-09 to D-15 (round 2): consistent with the instructions and conventions. D-13 replaces D-06.

D-16 to D-20 (rounds 3 and 4): consistent with the instructions. D-17 departs from the tradeoff recorded in the Spec's technical decision ("no ID is consumed or chosen at intake"); it follows the user's instruction, changes no acceptance criterion, and leaves that rationale in `spec.md` out of date. Non-blocking.

D-21 (R-08): consistent with `I-02` and `I-05` of round 4.

D-22 (round 5): consistent with `I-01`. The suggestion sits inside the free-text placeholder and stays optional. `README.md`, the docs page, and `CHANGELOG.md` were not named and do not mention it; nothing in them contradicts it.

D-01 to D-08: consistent with the acceptance criteria and conventions. Known limit of D-06, reproduced: a bare fence left open in one item pairs with a bare fence of a later item and hides the headings between them, as Markdown also renders it.

D-23 (round 6): replaced by D-25; the agent-side lookup was reverted.

D-24 to D-26 (rounds 6 and 7): consistent with the instructions and conventions.

The `Scope` text of `spec.md` still describes `--from-backlog <front>/<item>` and its refusals without the `Key` form. Only the criteria are updated on a criterion change, so this is expected. Non-blocking.

## Conclusion

`Result: pass`. Round 7 delivers calling an item by its `Key` and keeps `<front>/<item>`; AC-03 and AC-05 were updated and re-approved, and the tests and security gate pass. Two `minor` findings stay open as advice: R-10 and R-11. Limits: no agent ran `spec <Key>` or `bug <Key>`, and the branch is not pushed. `pass` completes the review audit only; it does not close, merge, or accept the delivery, which remains the user's decision. Review changed only `review.md` and committed nothing. No `pr.md` for a round.

## Round history

### Round 7 — 2026-12-24

**Instruction audited:**

| Item | State | Evidence |
| --- | --- | --- |
| I-01 call an item by its `Key` | met, with R-10 | `find_item_by_key`; `test_key_alone_finds_the_item`, `test_key_refusals`; probes. |
| I-02 `<front>/<item>` still works | met | Tests and probes, with and without `Key`. |
| I-03 tests, commands, README, docs | met | Diff review; see R-11. |

**Risk triggers:** `none` matches the diff: the `--from-backlog` parameter is internal to the skill and `<front>/<item>` still works.

**Criterion change:** AC-03 and AC-05 are updated in `spec.md`, recorded with what, why, and previous `Approved commit` (a0d838c); the new approval (9c2a111) is intact.

**Result:** `pass`, awaiting user acceptance.

### Round 6 — 2026-12-24

Not reviewed on its own. Its instruction was withdrawn and reverted by round 7 (`94cf700`), which was audited instead.

### Round 5 — 2026-12-24

**Instruction audited:**

| Item | State | Evidence |
| --- | --- | --- |
| I-01 suggest what helps the spec in an item's free text | met | `commands/backlog.md` section 2, item 2; `templates/backlog.md` free-text placeholder; title-only item passes `sdlc check`. |

**Risk triggers:** `none` matches the diff.

**Result:** `pass`, awaiting user acceptance.

### Round 4 — 2026-12-24

**Instruction audited:**

| Item | State | Evidence |
| --- | --- | --- |
| I-01 front from any source | met by text | `commands/backlog.md` section 1. |
| I-02 source identifier becomes `Key` | met by text | Section 2.1. |
| I-03 ask once to number | met by text | Section 2.1; sample keys against `sdlc check`. |
| I-04 no leaves items without `Key` | met by text | Section 2.1. |
| I-05 numbered front continues | met by text | Section 2.1; see R-08. |
| I-06 recommend numbering | met by text | Section 2.1. |
| I-07 README and docs example | met | Diff review of both. |

**Risk triggers:** `none` accepted: file format and CLI are unchanged, and the command is not yet merged.

**Result:** `pass`, awaiting user acceptance (first audit: `changes_requested`, R-07; R-07 to R-09 resolved on re-audit).

### Round 3 — 2026-12-24

**Instruction audited:**

| Item | State | Evidence |
| --- | --- | --- |
| I-01 advise a `Key` per item | met | Its text was replaced by the round 4 advice in the command, README, and docs page, which keeps the parallel-`NNN` reason. |

**Risk triggers:** `none` matches the diff.

**Result:** `pass`, audited together with round 4.

### Round 2 — 2026-12-24

**Instruction audited:**

| Item | State | Evidence |
| --- | --- | --- |
| I-01 static front validation | met | Tests and probes; R-06 resolved in `adb9fd0`. |
| I-02 `backlog` and `new` refuse an invalid front | met | Tests and command-line run. |
| I-03 command checks after every write | met by text | `commands/backlog.md` section 2, step 4. |
| I-04 template and docs updated | met | Diff review. |
| I-05 item 016 committed | met | `69fe663`, made just before the round's `Base commit`; the file is clean. |

**Risk triggers:** `public contract change — user chose to proceed` matches the diff; no other trigger applies.

**Criterion change:** AC-01 is updated in `spec.md`, recorded with what, why, and previous `Approved commit`; the new approval is intact.

**Result:** `pass`, awaiting user acceptance (first audit: `changes_requested`, R-06; resolved on re-audit).
