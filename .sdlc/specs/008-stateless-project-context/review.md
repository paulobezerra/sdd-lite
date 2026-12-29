# REVIEW — Stateless project context

**Source:** [spec.md](spec.md) · **Date:** 2026-12-22 · **Status:** complete · **Result:** pass · **Self-review:** yes
**Verdict:** 0 open R-NN, 0 open blocking P-NN; awaiting user acceptance.

## Baseline and limits

- **Contract:** `spec.md` `Status: approved`, `Approved commit: 495e253` (C1); C2 is `f58cccf`. No post-approval contract-body diff (only the header changed between C1 and C2). Branch `feature/008-stateless-project-context`.
- **Diff examined:** `495e253..HEAD`, 18 files. Delivery commits: `3bd3f1c` (T008-01), `9070a2a` (T008-02), `03fd986` (T008-03), `fdaa1ad` (T008-04), `0c1ec39` (execution record). Untracked `.sdlc/index.md` and `tests/__pycache__/` are not part of the delivery.
- **Scope check:** every changed file is inside the declared `Write paths` of T008-01..04 plus `execution.md` and the C1 → C2 commits. No out-of-scope file was changed. No `poc/*` branch exists.
- **Publication:** nothing was pushed or verified remotely. This is an audit limit.
- **Execution record:** `Mode: direct`, `Status: PENDING`. `sdlc.py check --stage review` fails with `MISSING_SECTION` for `## References` and `## Checks` (see R-01). `sdlc.py evidence` could not run for the same reason.
- **Checks run now:**
  - `python3 -m unittest tests/test_sdlc.py`: 24 tests, OK.
  - `python3 tools/skill-security-gate.py`: PASSED (1 finding, the approved `AST4`).
  - `grep` for leftover wording: only unrelated hits remain (user-authorized exception in `workflow.md`, bug-triage "insists", `README.md:90`; see R-03).
  - `grep -rniE "no (general )?test runner" .sdlc/*.md` and `grep -rni "current state" skills .sdlc/project-context.md`: no matches.
- **Not run:** the agent-driven `spec → code → review` on a throwaway project (AC-05). The throwaway run in `execution.md` covers only the tool.

### Re-audit 2 (corrections `387f078`, `073781e`)

- **Run now:** `python3 -m unittest tests/test_sdlc.py` 24 tests OK; `skill-security-gate.py` PASSED (only the approved `AST4`); `sdlc.py check <target> --stage review` exit 0; `sdlc.py evidence` (dry-run) lists all 8 delivery commits and every commit in `495e253..HEAD` is an ancestor of `HEAD`.
- **Earlier evidence (not rerun):** AC-01..AC-05 verification from the earlier audits; since `1864567` only `README.md` (one line) and `execution.md` changed.
- **Self-review:** `yes` because the corrections and this re-audit ran in the same session.
- **PR draft:** none enabled, no `pr.md` written.

### Re-audit (corrections `1864567`)

- **Earlier evidence (first audit, not rerun):** AC-01..AC-04 verification, scope check and the 24-test run of the first audit still apply: the only change since `0c1ec39` is `execution.md` (`git diff --stat 0c1ec39 HEAD`: 1 file).
- **Run now:** `sdlc.py check <target> --stage review` passes (exit 0); `python3 -m unittest tests/test_sdlc.py` 24 tests OK; `skill-security-gate.py` PASSED (only the approved `AST4`). `sdlc.py evidence` (dry-run) lists delivery commits including `1864567`.
- **Self-review:** `yes` because the corrections and this re-audit ran in the same session; the original T008-01..04 delivery came from an earlier session.
- **PR draft:** no enabled Feature PR drafts preference in `.sdlc/project-context.md`, so no `pr.md` was written.

## Verified requirements

- **AC-01 (T008-02) — verified.** `require_project_files` is called from `cmd_new`, `cmd_check`, and `read_project_context`. The message names the missing file and says to run init. The new tests cover each file missing, for `new` and `check`, text and `--json`, with a repeat run and a no-writes snapshot. The behavior with both files present is unchanged (the test helper now creates `implementation.md`). Evidence: tests run now plus code observation. Risk triggers: `none` is consistent with the diff (one extra precondition error, no format or flag change).
- **AC-02 (T008-01) — verified by reading.** `init.md` keeps interview and analysis modes and still fills both templates in full. It has no precondition on the files. Not exercised in a real run.
- **AC-03 (T008-01) — verified.** The "Current state" section is gone from the template and from this repository's `.sdlc/project-context.md`. Step 5 is removed from `init.md` and the numbering is fixed. The test-runner lines in `.sdlc/project-context.md` and `.sdlc/implementation.md` are updated.
- **AC-04 (T008-03, T008-04) — verified, with R-03 as a note.** The five commands and `SKILL.md` say only to stop and run `init` when `sdlc` refuses. `workflow.md` states that the gate is not waivable. The README and the docs FAQ answer yes. `CHANGELOG.md` records the change. No wording that tolerates missing project files remains.
- **AC-05 (T008-04) — verified, with a limit (D-03).** `execution.md` `## Checks` records a throwaway project outside the repository with both files in place: `new`, an approved spec, `check --stage code`, a red then green task, `evidence`, and `check --stage review`. The recorded `sha256sum -c` shows both files unchanged and no output suggests `init`. The run was tool-driven by the session agent, not a separate agent session; the user may accept that or re-run it in a fresh agent. Evidence: `execution.md` (inherited, not re-run by this review).

## Findings

- **R-01 — `execution.md` is malformed and lacks the required evidence sections.** **Severity:** major. **Status:** resolved. **Re-audit:** `execution.md` now has the closed comment and all five sections; `sdlc.py check --stage review` exits 0 (run now). **Evidence:** `execution.md` lines 5–12 open an HTML comment that is never closed (no `-->`), and the file has no `## References` or `## Checks` heading (`grep '^## '` finds only `## Acceptance criteria`, `## Spec deviations`, `## Pending items`). The Checks table sits directly under the header. `sdlc.py check .sdlc/specs/008-stateless-project-context --stage review` exits with `MISSING_SECTION` for both. There are also no `Approved commit`, `Base commit`, `Delivery commits`, or `Changed files` entries. **Impact:** the frozen 5-section contract (workflow.md, item 005) is broken, so the Git-anchored evidence is missing and the unclosed comment can hide every section after it in a rendered view. Review cannot use `sdlc evidence` as a baseline. **Correction:** in `code`, close the comment, add `## References` (run `sdlc evidence <target> --apply`) and a `## Checks` heading above the existing rows, preserving the recorded rows. **Acceptance and test:** `sdlc.py check <target> --stage review` reports no structural errors.
- **R-02 — AC-05 has no evidence.** **Severity:** major. **Status:** resolved. **Re-audit:** `## Checks` has a `pass` row for AC-05 and D-03 records the limit that it was not a separate agent session; accepted as sufficient for the spec wording, final call is the user's. **Evidence:** the spec requires a throwaway project with `init` already run to go through `spec → code → review` without editing either file and without suggesting `init`. `execution.md` records this check as `not run` and lists AC-05 under `Pending`. The tool-level run (`new` and `check`) shows only that `sdlc.py` leaves the files alone. **Impact:** a required acceptance criterion and verification (`Behavior check for AC-05`) are unproven, so the delivery cannot be accepted. **Correction:** run the full flow on a throwaway project outside this repository and record command, result, and date in `## Checks`; if it cannot be run, record the limit and ask the user to accept it. **Acceptance and test:** `## Checks` has a `pass` row for AC-05, and `git diff` on the throwaway project shows the two files unchanged after the flow.
- **R-03 — README still says "Never blocks you … when you insist".** **Severity:** minor. **Status:** resolved. **Re-audit 2:** `README.md` now reads "…when you insist, except the `init` gate, which is not waivable." **Evidence:** `README.md:90`: "rule exceptions are explained and recorded when you insist." **Impact:** it reads as contradicting the non-waivable `init` gate stated in the README quick start and in `workflow.md`. It does not tolerate missing project files, so no AC-04 violation. **Correction:** optionally add "except the `init` gate". **Acceptance and test:** read-through of the README. Advisory only.

- **R-04 — `execution.md` lists a delivery commit that is not on the branch.** **Severity:** minor. **Status:** resolved. **Re-audit 2:** `267b7b6` is gone from `## References`; all listed commits are ancestors of `HEAD`. **Evidence:** `## References` in `execution.md` (commit `1864567`) lists `267b7b6` for the correction record; `git merge-base --is-ancestor 267b7b6 HEAD` fails because the commit was amended into `1864567`. **Impact:** a stale hash in the evidence; no criterion affected. **Correction:** optionally re-run `sdlc.py evidence <target> --apply` to append `1864567` (the tool preserves old rows, so the stale line needs a manual edit). **Acceptance and test:** advisory only.

## Decision audit

- **P-01 — D-01 and D-02 are consistent with the spec.** **Status:** resolved. **Source:** `execution.md` `## Spec deviations` (`D-01`, `D-02`; `D-03` is the AC-05 limit above, non-blocking). **Criterion:** T008-01 acceptance (D-01), AC-04 and the Technical decision (D-02). **Impact:** none; both changes are inside the declared `Write paths` and follow the criteria. **Classification:** non-blocking. **Correction:** none. **Re-audit:** diff of `.sdlc/project-context.md`, `.sdlc/implementation.md`, and `workflow.md` matches the recorded reasons.

The pending item (AC-05) is tracked as R-02.

## Conclusion

`Result: pass` (`Status: complete`). R-01 and R-02 are resolved; AC-01..AC-05 are verified (AC-05 with the D-03 limit). The 24 unit tests, the structural check and the SkillSpector gate pass. R-03 and R-04 (advisory) are also resolved. Limits: nothing was pushed or checked remotely, and AC-05 was tool-driven rather than run by a separate agent. `pass` completes the review audit only; it does not close, merge or accept the delivery. Final acceptance belongs to the user. Review did not edit `spec.md` or `execution.md` and made no commit.
