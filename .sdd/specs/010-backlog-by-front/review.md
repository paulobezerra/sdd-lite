Pending round: 4

# REVIEW — Optional backlog by front

**Source:** feature: [spec.md](spec.md) · [plan.md](plan.md) · **Date:** 2026-12-24 · **Status:** open · **Result:** pass · **Self-review:** unknown
**Verdict:** round 2 passes, awaiting user acceptance: 0 open `critical`, 0 open `major`, 0 open `minor`, 0 open blocking `P-NN`.

## Baseline and limits

- **Contract (round 2):** `I-01` to `I-05` of `execution.md` `## Round 2`, plus `spec.md` with `Approved commit: a0d838c` (AC-01 changed in this round; previous `196d7da`) and `plan.md` (`Approved commit: 0520866`). `sdd check --stage review` passes.
- **Delivery:** `10e035d..9cd43f3` on `feature/010-backlog-by-front`; the re-audit looked at the correction `adb9fd0` and the record `9cd43f3`. Only `review.md` was modified in the tree (the uncommitted audit). `execution.md`: `Mode: direct`, `Status: SUCCESS`.
- **Publication:** partial. After a fetch, `origin/feature/010-backlog-by-front` is at `c50de7f`; the 15 later commits are local only.
- **Scope:** the changed files match the write paths derived in D-14, plus the criterion edit in `spec.md`, `execution.md`, and the round marker in `review.md`. The correction touches only `sdd.py` and `tests/test_sdd.py`. No new risk trigger. No `poc/` branch exists.
- **Checks run now** (2026-12-24 re-audit, Python 3.13.3):
  - `python3 -m unittest tests/test_sdd.py`: pass, 84 tests.
  - `python3 tools/skill-security-gate.py`: pass, 1 approved finding (`AST4`), 0 unapproved.
  - Command-line probes in a throwaway folder: `###two`, `##Items`, the indented and tab forms fail `check` with line and reason; `####` and deeper pass; `backlog` and `new --apply` refuse the `###two` front.
- **Inherited from the first round-2 audit, not repeated:** the repeated-item and missing-front runs, and the reading of the unchanged parts.
- **Not run:** the `backlog` command by an agent in a fresh session, so AC-11 and I-03 rest on the command text.
- **Known limits:** only the working-tree front is validated (D-11, as I-02 asks); `state approved` does not validate the front. The spec `Scope` still says the item's free text has "no validation", while `##`/`###` lines in it are now errors, as I-01 asks.
- **Procedure note:** the review followed the installed skill, which is older than the branch's `skills/sdd-lite/`.

## Verified requirements

| Criterion | Task | State | Evidence |
| --- | --- | --- | --- |
| AC-01 | T010-06, I-01 | met | New text (structure, not prose); tests and probes; R-06 closed the structural gap. Command not exercised by an independent agent. |
| AC-02 | T010-05, T010-06 | met | Tests; prose field lines no longer break the list (R-02). |
| AC-03 | T010-03 | met | Tests. |
| AC-04 | T010-04 | met | Re-approved text; tests cover approve-then-create and the stop on another front change. |
| AC-05 | T010-03 | met | Tests. |
| AC-06 | T010-05 | met | Tests. |
| AC-07 | T010-05 | met | Unterminated blocks no longer hide items (R-01); tests and probes. |
| AC-08 | T010-01, T010-02 | met | Tests. |
| AC-09 | T010-02, T010-06 | met | Search. |
| AC-10 | all | met | Both commands pass now. |
| AC-11 | T010-06 | met by text | `commands/backlog.md` section 2; not exercised by an independent agent. |

## Findings

- **R-01 — Free text can hide the following items.** **Severity:** critical. **Status:** resolved. **Evidence:** `front_items` in `skills/sdd-lite/scripts/sdd.py` treats any `<!--` or unclosed code fence in an item as opening a block. Run: item `one` with the inline text `` `<!--` `` followed by item `two` lists only `one`; with `one` delivered, `sdd backlog p` printed `p · finished`. An unclosed fence also hides `two`. **Impact:** items disappear from the view with no warning, `--from-backlog` cannot find them, and a front with pending work is reported finished (AC-07). **Correction:** a comment or fence opened inside an item must not hide a later `### ` heading that the user wrote; at minimum ignore inline code when looking for `<!--`, and never close the view silently on an unterminated block. **Acceptance and test:** both inputs list `one` and `two`, and the front stays `active`. **Re-audit:** fixed in `09f4577`; both inputs list `one` and `two`.
- **R-02 — Field-like lines in free text are read as fields.** **Severity:** critical. **Status:** resolved. **Evidence:** `front_items` matches `- **Key:**` and `- **ID:**` anywhere in the item block. Run: an item with a `Key` line and a later prose bullet `- **Key:** the primary key` made `sdd backlog p` and `sdd backlog` (all fronts) fail with `more than one 'key' line`; a prose bullet `- **ID:** customer number` was reported as the item's ID, state `missing`. By code reading, `new --from-backlog` of another item in that file, and a copy of the file on any known branch, go through the same parser. **Impact:** `sdd` rejects or misreads free text that the spec says it does not validate (AC-01, AC-02). **Correction:** read `Key` and `ID` only from the lines directly under the heading, where the template and D-03 put them. **Acceptance and test:** both inputs list the items normally, with no ID taken from prose. **Re-audit:** fixed in `09f4577`; `Key` and `ID` are read only directly under the heading.
- **R-03 — The skill description does not mention `backlog`.** **Severity:** minor. **Status:** resolved. **Evidence:** the `description` in `skills/sdd-lite/SKILL.md` frontmatter lists `init, spec, plan, bug, code, review`; `agents/openai.yaml` was updated. **Impact:** an agent may not load the skill for a request to shape a backlog. **Correction:** add `backlog` and its trigger phrase to the description. **Acceptance and test:** the description names it. **Re-audit:** fixed in `d64a673`; the description names `backlog` and its trigger.
- **R-04 — The backlog text cited as origin is not committed.** **Severity:** minor. **Status:** resolved. **Evidence:** `git status` shows `sdd-lite-backlog-de-melhorias.md` modified; the spec lists it as already updated. **Impact:** a pull request from this branch would not carry the rewritten item 010 or item 015. **Correction:** commit the file, with the user's OK. **Acceptance and test:** the file is clean. **Re-audit:** committed in `c50de7f`; the tree was clean at the start of the re-audit.
- **R-05 — README does not say where the `Key` line goes.** **Severity:** minor. **Status:** resolved. **Evidence:** `README.md` line 57 calls `- **Key:**` optional without position; `commands/backlog.md` and the template require it directly under the heading. **Impact:** a front written by hand with `Key` after some text gets the next `NNN` instead of the external key, with no warning. **Correction:** add "directly under the heading" to that sentence. **Acceptance and test:** README, command, and template agree. **Re-audit:** fixed in `496b1f8`.

- **R-06 — A heading without a space drops an item silently.** **Severity:** major. **Status:** resolved. **Evidence:** `FRONT_HEADING_RE` in `skills/sdd-lite/scripts/sdd.py` requires a space or end of line after `##`/`###`. Run: a front with items `### one` and `###two` passes `sdd check` (exit 0), and `sdd backlog p` lists only `one`. **Impact:** a typo makes an item disappear with no warning, `--from-backlog` cannot find it, and the front can be reported `finished` while that work is pending. It also contradicts I-01 and the delivered text ("no other line starts with `##` or `###`" in `workflow.md` and `commands/backlog.md`). **Correction:** `code R-06`: report a line starting with `##` or `###` without the space, leaving `####` and deeper as decided by the user or by the current behavior. **Acceptance and test:** `###two` and `##Items` fail `check` with line and reason; a test covers both. **Re-audit:** fixed in `adb9fd0`; both inputs fail with line and reason, tests cover both, and `####` and deeper stay free (D-15).

## Decision audit

- **P-01 — Two items of one front cannot be approved after being created in sequence.** **Status:** resolved. **Source:** `execution.md` `## Spec deviations` (D-05). **Criterion:** AC-04, applied to the artifacts of AC-03. **Impact:** reproduced: after `new spec` and `new bug` from `checkout`, both `state approved --apply` stop with `uncommitted changes other than the ID line`; the user must commit or undo the front by hand. AC-04 asks for a clean approval of both and also for a stop on "any other uncommitted edit", and the other item's `ID` line is such an edit. **Classification:** blocking. **Correction:** `spec`. Recommended: each approval commits only its own item's `ID` line and accepts tool-written `ID` lines of other items, which stay uncommitted until their own approval; any other edit still stops. D-05 says this needs a Git call outside the allowed set; inference, not tested: writing the reduced file, committing it with the existing `add`/`commit`, and restoring the content would not. **Re-audit:** resolved by the user's decision in `spec`: AC-04 was rewritten and re-approved (`196d7da`) to require approving one item before creating the next, and to stop on another item's `ID` line. The code already does this; `README.md` states it.

D-09 to D-15 (round 2): consistent with the instructions and conventions. D-13 replaces D-06.

D-01 to D-08: consistent with the acceptance criteria and conventions. Known limit of D-06, reproduced: a bare fence left open in one item pairs with a bare fence of a later item and hides the headings between them, as Markdown also renders it.

## Conclusion

`Result: pass`. R-06 is resolved, I-01 to I-05 are delivered, all acceptance criteria are met, and the tests and security gate pass. Limits: the `backlog` command was not run by an independent agent, and the last 15 commits are not pushed. `pass` completes the review audit only; it does not close, merge, or accept the delivery, which remains the user's decision. Review changed only `review.md` and committed nothing. No `pr.md` for a round.

## Round history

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
