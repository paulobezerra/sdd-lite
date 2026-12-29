# REVIEW — Extension contract

**Source:** [spec.md](spec.md) · **Date:** 2026-12-27 · **Status:** complete · **Result:** pass · **Self-review:** unknown
**Verdict:** AC-01 to AC-04 met; `R-01`, `R-02`, `P-01` closed; 2 minor advisory (`R-03`, `R-04`), 1 non-blocking `P-02`; awaiting user acceptance

## Baseline and limits

- **Contract:** `spec.md`, `Approved commit: 3a4733a`; `sdlc check 013 --stage review` passed. No `plan.md`.
- **Delivery:** branch `feature/013-extension-contract`, `6086c7d..HEAD`: `7dce218`, `e8fcf7c` (first audit), then `eda0c0e` (`R-01`, `P-01`), `0b8061b` (`R-02`), `4971031` (execution record). Working tree clean apart from this file. `execution.md`: `direct`, `SUCCESS`.
- **Publication:** not proven; `git ls-remote --heads origin` returned no such branch.
- **Scope:** the delivery files match the task's `Write paths`, except `skills/sdlc-lite/SKILL.md` (`P-02`). The `ID` line in the backlog front and the `.sdlc/index.md` row are tool-written workflow changes. No `poc/…` branch exists.
- **Checks run now (re-audit, 2026-12-27, local Linux, Python 3.14.4):** `python3 -B -m unittest tests/test_sdlc.py` (100 tests, pass); `python3 tools/skill-security-gate.py` (pass, 1 approved `AST4`, 0 unapproved); `sdlc check docs/specs/cli-contract.md` (pass); `git diff --check 6086c7d..HEAD` (pass); manual review of the correction diff.
- **Probes run now:** eight renames in a scratch copy of `sdlc.py` against `TestSdlcJsonContract`; approvals in temporary repositories (`--root` below the repository top with a rejected `C2` and with success, repository with no commit, sibling spec that is not UTF-8).
- **Evidence inherited from the first audit:** AC-01 and AC-04 observations and the relative link review.
- **Test retention:** no implementation-only test to remove; the source-text assertion on optional headers was replaced by a comparison with a constant.

## Verified requirements

- **AC-01 (T013-01): met.** `test_consumer_lists_validates_and_reads_status_from_json_alone` passes.
- **AC-02 (T013-01): met.** Refusals carry `code` and `message` with exit 1; a rejected `C1` or `C2` leaves content, staging area, and `HEAD` as before. Unreadable input remains advisory (`R-03`).
- **AC-03 (T013-01): met.** All eight renames now fail the contract tests; `sdlc check` passes on the contract.
- **AC-04 (T013-01): met.** Under the current procedures, parameters, exit codes, success fields, and text output are unchanged. See `R-04` for a state outside them.
- **Risk triggers:** `public contract change` is declared and `Alternatives` is present.

## Findings

- **R-01 — Contract and `sdlc.py` can drift without a failing test.** **Severity:** critical. **Status:** closed (`eda0c0e`). **Evidence:** the values are constants that `sdlc.py` uses and the test compares; `Origin` and the `Pending round` marker are in the contract; the mutations of `in progress`, `finished`, kind `plan`, `index.md`, `Origin`, `Pending round: `, `delivered`, and a `Self-review` value were all caught.
- **R-02 — A refused approval can leave files changed and the spec `approved`.** **Severity:** critical. **Status:** closed (`0b8061b`). **Evidence:** `test_refused_approval_changes_no_file` covers rejected `C1` and `C2`, with and without staged content; the probe with `--root` below the repository top also left nothing changed.
- **R-03 — An artifact that is not UTF-8 crashes with no JSON.** **Severity:** minor. **Status:** open. **Evidence:** `list --json` ends in a `UnicodeDecodeError` traceback. In `state 001 approved --apply --json`, a second spec that is not UTF-8 raises the same error after `C1`: the `C1` commit stays and `001` is left `approved`, uncommitted, because the restore catches only `SdlcError` and `OSError`. **Impact:** needs a corrupted file; the crash predates this item. **Correction:** report the read error as a `REFUSED` refusal and restore on it too. **Acceptance and test:** both commands return `ok: false` JSON and the approval changes nothing.
- **R-04 — Approval is now refused in a repository with no commit.** **Severity:** minor. **Status:** open. **Evidence:** `state 001 approved --apply` returns `REFUSED` (`Failed to read HEAD`); the script at `6086c7d` approves the same repository. **Impact:** not reachable through `new`, which creates the branch from `origin/<base>`; only a hand-made item. **Correction:** let the snapshot accept an unborn `HEAD`, or leave as is. **Acceptance and test:** approval succeeds with no prior commit.

## Decision audit

- **P-01 — Paths left out of the automated comparison.** **Status:** closed (`eda0c0e`). **Source:** `execution.md` `## Spec deviations` (`D-03`). **Criterion:** AC-03. **Classification:** blocking. `.sdlc/index.md` and `.sdlc/backlog/` are now compared; the paths still uncompared are not defined in `sdlc.py`.
- **P-02 — `SKILL.md` changed outside the task's `Write paths`.** **Status:** open. **Source:** `execution.md` `## Spec deviations` (`D-05`). **Criterion:** task `Write paths`. **Impact:** two lines that describe what the tool may run and delete. The `R-02` correction added Git subcommands and a file removal, and `project-context.md` requires references to `sdlc.py` to change with it; without the edit the description would be false. **Classification:** non-blocking. **Routing:** user acceptance.

`D-01`, `D-02`, and `D-04` are consistent with AC-02 and AC-03.

## Conclusion

`Result: pass`. All mandatory gates pass and the four acceptance criteria are met. Advisory: `R-03`, `R-04`, `P-02`. Publication is not verified. This completes the audit only; the delivery is awaiting user acceptance.
