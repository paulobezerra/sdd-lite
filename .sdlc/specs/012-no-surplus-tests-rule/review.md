# REVIEW — No surplus tests rule

**Source:** [spec.md](spec.md) · **Date:** 2026-12-26 · **Status:** complete · **Result:** pass · **Self-review:** unknown
**Verdict:** no `R-NN` findings (0 critical, 0 major, 0 minor), 0 blocking `P-NN`, awaiting user acceptance

## Baseline and limits

- **Contract:** `spec.md`, `Status: approved`, `Approved commit: 23c7d12`; `sdlc check --stage review` passed. No `plan.md`.
- **Delivery:** branch `feature/012-no-surplus-tests-rule`, `7a44f65..HEAD` (`311cfb2` implementation, `74d81d6` execution record). `execution.md`: `Mode: direct`, `Status: SUCCESS`. Working tree clean before this review.
- **Scope:** the diff changes only `commands/code.md` and `commands/review.md` (the declared write paths) and `execution.md`. No out-of-scope change. No `poc/*` branches.
- **Risk triggers:** the spec declares `none`; the diff (skill instructions only, no script, format, or header change) agrees.
- **Publication:** not proven; no `origin/feature/012-no-surplus-tests-rule` reference was found locally, and no fetch was run.
- **Limits:** the rule is prose. It was checked by reading both commands against each criterion; no agent was run through `code` or `review` with the new text. The installed skill in `~/.claude/skills/sdlc-lite` was used to run this review, not the branch's copy.

### Checks run in this review (2026-12-26, local Linux)

| Command | Result |
| --- | --- |
| `UV_PYTHON=3.12 python3 tools/skill-security-gate.py` | pass (1 finding, approved `AST4`; 0 unapproved) |
| `python3 -m unittest tests/test_sdlc.py` | pass (95 tests) |
| `git diff --check main...HEAD` | pass |
| `grep -rniE "implementation-only\|surplus\|leftover\|test level\|protects behavior" skills/ README.md docs/` | rule found only in `commands/code.md` and `commands/review.md`; the other "test levels" matches (`commands/init.md`, `templates/implementation.md`) are generic and not part of this delivery |

The gate under the system Python 3.14 was not rerun; its failure (`yara-python` build) is the record in `execution.md`.

## Verified requirements

All criteria belong to `T012-01`, claimed as covered in `execution.md`.

- **AC-01:** `code.md` section 4, step 4 deletes the passing implementation-only tests the delivery added, as shown by its diff, before completion, and records each as `D-NN` in `## Spec deviations`. No artifact format change. Bug tasks, corrections, change records, and rounds reach section 4 through section 8 and `guidelines/change.md`.
- **AC-02:** the same step keeps failing tests, pre-existing tests, and behavior-protecting tests (characterization included), and states the cleanup never weakens or skips a test or gate.
- **AC-03:** step 4 keeps the regression test of a reproducible bug when automatable, otherwise the check in `bug.md`; `review.md` section 1, step 5 says it is never a leftover.
- **AC-04:** test levels are stated in `code.md` step 4 and `review.md` step 5, including that the end-to-end check of `quality.md` still applies without a permanent test per flow or error, and that a case covered lower is not missing.
- **AC-05:** `review.md` step 5 sets leftover = `minor`, checks only that listed deletions no longer exist, mismatch = `minor`, improper deletion of a pre-existing test = `major`. It defines the terms itself, so `code.md` is not needed.
- **AC-06:** confirmed by the search above.

The delivery added no tests, so there was nothing to clean up and no leftover. The step renumbering in `code.md` section 4 breaks no reference found: other sections cite section 4 as a whole.

## Findings

None.

## Decision audit

None. `D-01` (security gate run with `UV_PYTHON=3.12`) is an environment choice: same pinned scanner and gate script, reproduced here with a pass.

## Conclusion

`Result: pass`. AC-01 to AC-06 are delivered within scope; the security gate, the unit tests, and the whitespace check passed. `pass` completes the review audit only and does not close or accept the delivery: final acceptance belongs to the user. No PR draft was prepared, since no enabled preference is saved in `project-context.md`.
