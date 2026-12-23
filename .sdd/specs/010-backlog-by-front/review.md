# REVIEW — Optional backlog by front

**Source:** feature: [spec.md](spec.md) · [plan.md](plan.md) · **Date:** 2026-12-23 · **Status:** corrections pending · **Result:** blocked · **Self-review:** unknown
**Verdict:** blocked: 1 blocking `P-NN` routed to `spec` (AC-04 cannot hold for the AC-03 sequence); open `R-NN`: 2 `critical`, 0 `major`, 2 `minor`.

## Baseline and limits

- **Contract:** `spec.md` (`Approved commit: 213dc11`) and `plan.md` (`Approved commit: 0520866`). `sdd check --stage review` passed with no post-approval body change.
- **Delivery:** `8e2e791..d1d7699` on `feature/010-backlog-by-front` (six task commits and the execution record). `sdd evidence` matches `execution.md`: `Mode: direct`, `Status: SUCCESS`.
- **Publication:** not proven. No `origin/feature/010-backlog-by-front` ref exists locally.
- **Scope:** every changed file is in a declared write path or is the workflow's `execution.md`. `sdd-lite-backlog-de-melhorias.md` is modified in the working tree and not committed (R-04). No `poc/` code was found in the delivery paths by reading the diff.
- **Risk triggers:** the spec declares a public contract change and has `Alternatives`. No other trigger seen in the diff.
- **Checks run now** (2026-12-23, Python 3.13.3):
  - `python3 -m unittest tests/test_sdd.py`: pass, 78 tests.
  - `python3 tools/skill-security-gate.py`: pass, 1 approved finding (`AST4`), 0 unapproved.
  - Throwaway repositories with the repository's `sdd.py`: the probes behind P-01, R-01, and R-02.
  - Search for the old backlog terms in `skills/`, `README.md`, `docs/`: no old term found.
- **Not run:** the `backlog` command by an agent in a fresh session (also `not run` in `execution.md`), so AC-01 and AC-11 rest on the command text and Code's walk-through.
- **Procedure note:** the review followed the installed skill, which is older than the branch's `skills/sdd-lite/`.

## Verified requirements

| Criterion | Task | State | Evidence |
| --- | --- | --- | --- |
| AC-01 | T010-06 | not met in part | Command and template read; the free-text promise fails (R-02). |
| AC-02 | T010-05, T010-06 | not met in part | Tests pass; one front with a repeated field line breaks the list of all fronts (R-02). |
| AC-03 | T010-03 | met | Tests; spec and bug created in order in a throwaway repo. |
| AC-04 | T010-04 | **not met** | Both approvals stop after the AC-03 sequence (P-01). |
| AC-05 | T010-03 | met | Tests and code reading. |
| AC-06 | T010-05 | met | Tests and code reading. |
| AC-07 | T010-05 | **not met** | A front with a hidden undelivered item shows `finished` (R-01). |
| AC-08 | T010-01, T010-02 | met | Tests and diff. |
| AC-09 | T010-02, T010-06 | met | Search; see R-03. |
| AC-10 | all | met | Both commands pass. The tests do not cover the sequence in P-01. |
| AC-11 | T010-06 | met by text | `commands/backlog.md` section 2; not exercised by an independent agent. |

## Findings

- **R-01 — Free text can hide the following items.** **Severity:** critical. **Status:** open. **Evidence:** `front_items` in `skills/sdd-lite/scripts/sdd.py` treats any `<!--` or unclosed code fence in an item as opening a block. Run: item `one` with the inline text `` `<!--` `` followed by item `two` lists only `one`; with `one` delivered, `sdd backlog p` printed `p · finished`. An unclosed fence also hides `two`. **Impact:** items disappear from the view with no warning, `--from-backlog` cannot find them, and a front with pending work is reported finished (AC-07). **Correction:** a comment or fence opened inside an item must not hide a later `### ` heading that the user wrote; at minimum ignore inline code when looking for `<!--`, and never close the view silently on an unterminated block. **Acceptance and test:** both inputs list `one` and `two`, and the front stays `active`.
- **R-02 — Field-like lines in free text are read as fields.** **Severity:** critical. **Status:** open. **Evidence:** `front_items` matches `- **Key:**` and `- **ID:**` anywhere in the item block. Run: an item with a `Key` line and a later prose bullet `- **Key:** the primary key` made `sdd backlog p` and `sdd backlog` (all fronts) fail with `more than one 'key' line`; a prose bullet `- **ID:** customer number` was reported as the item's ID, state `missing`. By code reading, `new --from-backlog` of another item in that file, and a copy of the file on any known branch, go through the same parser. **Impact:** `sdd` rejects or misreads free text that the spec says it does not validate (AC-01, AC-02). **Correction:** read `Key` and `ID` only from the lines directly under the heading, where the template and D-03 put them. **Acceptance and test:** both inputs list the items normally, with no ID taken from prose.
- **R-03 — The skill description does not mention `backlog`.** **Severity:** minor. **Status:** open. **Evidence:** the `description` in `skills/sdd-lite/SKILL.md` frontmatter lists `init, spec, plan, bug, code, review`; `agents/openai.yaml` was updated. **Impact:** an agent may not load the skill for a request to shape a backlog. **Correction:** add `backlog` and its trigger phrase to the description. **Acceptance and test:** the description names it.
- **R-04 — The backlog text cited as origin is not committed.** **Severity:** minor. **Status:** open. **Evidence:** `git status` shows `sdd-lite-backlog-de-melhorias.md` modified; the spec lists it as already updated. **Impact:** a pull request from this branch would not carry the rewritten item 010 or item 015. **Correction:** commit the file, with the user's OK. **Acceptance and test:** the file is clean.

## Decision audit

- **P-01 — Two items of one front cannot be approved after being created in sequence.** **Status:** open. **Source:** `execution.md` `## Spec deviations` (D-05). **Criterion:** AC-04, applied to the artifacts of AC-03. **Impact:** reproduced: after `new spec` and `new bug` from `checkout`, both `state approved --apply` stop with `uncommitted changes other than the ID line`; the user must commit or undo the front by hand. AC-04 asks for a clean approval of both and also for a stop on "any other uncommitted edit", and the other item's `ID` line is such an edit. **Classification:** blocking. **Correction:** `spec`. Recommended: each approval commits only its own item's `ID` line and accepts tool-written `ID` lines of other items, which stay uncommitted until their own approval; any other edit still stops. D-05 says this needs a Git call outside the allowed set; inference, not tested: writing the reduced file, committing it with the existing `add`/`commit`, and restoring the content would not.

D-01 to D-04: consistent with the acceptance criteria and conventions.

## Conclusion

`Result: blocked`. The tests and the security gate pass, but AC-04 does not hold for the spec's own two-item scenario and needs a user decision in `spec` (P-01). R-01 and R-02 are code corrections for AC-01, AC-02, and AC-07. R-03 and R-04 are advisory. Review did not change `spec.md`, its status, or `execution.md`, and committed nothing. No `pr.md`: the project context saves no enabled preference.

After the decision: reopen and re-approve the spec, then `code corrections 010`, then `review 010`.
