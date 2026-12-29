# REVIEW — `sdlc` CLI tool and generated index

**Source:** [spec.md](spec.md) · [plan.md](plan.md) · **Date:** 2026-12-23 · **Status:** complete · **Result:** pass · **Self-review:** unknown
**Verdict:** Round 2: 0 open critical/major R-NN, 1 open minor (R-04), 0 open blocking P-NN; I-01..I-04 delivered, 65 tests and the local gate pass — awaiting user acceptance.

> Sections from here to `## Conclusion` record the original feature audit (rounds 1–4, 2026-12-22); the latest round is in `## Round history`.

## Re-audit (round 4, R-02 correction)

- **Changes since round 3:** only `c902956 docs(R-02): record execution`, which touches only `execution.md` (`git diff 08d7291 HEAD --stat`: 1 file, +3/−6). `## References` now lists one entry per task (`T007-01..05`, plus prereq `cc79ebb`) with no `none (PENDING)` lines; `D-03` records the change and a `Checks` row was added. No placeholder held a real SHA, so no delivery commit was lost. R-02 is **resolved**.
- **Self-review: yes** — `code` (the R-02 fix) and `review` ran in the same session. This is informational only.
- **Checks:** `sdlc.py check … --stage review` → OK (run now); `spec.md` diff from `7870029` touches only the approval header. The unit tests (22 OK) and the security gate (PASSED) were **not rerun**: no code or skill file changed since round 3, so those results are earlier evidence from round 3.
- **Open:** no `R-NN` and no `P-NN`. Untracked `review.md` and `tests/__pycache__/`; publication and remote `skills.sh` audit remain unverified (accepted by the spec).

## Re-audit (round 3, no delivery changes)

- `HEAD` is still `08d7291` (no new commits since round 2); the working tree has only the untracked `review.md` and `tests/__pycache__/`. Rerun now: `python3 -m unittest discover -s tests` → 22 tests, OK; `sdlc.py check … --stage review` → OK; `python3 tools/skill-security-gate.py` → PASSED (1 approved `AST4`, 0 unapproved; the sandboxed run failed only on a read-only `uv` cache, so it was rerun outside the sandbox). `git diff` of `spec.md` (from `7870029`) and `plan.md` (from `a6441e0`) touches only approval headers. Result, findings, and R-02 (`minor`, open) are unchanged.

## Re-audit (round 2)

- **User decisions this session (2026-12-22, explicit in the request):** the user states that the `AST4` exception was approved by them in the `code` session and stays, and accepts the `D-01` deviation behind R-01 (Option A kept; no spec/plan amendment). The earlier approval has no independent artifact evidence beyond `cc79ebb`, `execution.md` D-01, and the exceptions table; it now rests on the user's statement in this session.
- **Changes since round 1:** `eb1b00e` adds a "What the bundled CLI does and its limits" section to `skills/sdlc-lite/SKILL.md` (a file already within the declared write paths; user-requested, no discouraging text about reading the script found by grep); `08d7291` commits `pocs/POC-01-install-alert-check.md`. `tests/__pycache__/` was deliberately not committed (still untracked).
- **New claims checked against `sdlc.py`:** the listed `git` subcommands (`rev-parse`, `status`, `show-ref`, `show`, `log`, `diff`, `add`, `commit`, `checkout -b`, `fetch origin <base>`) match every `run_git(...)` call; grep finds no `eval`/`exec`/`os.system`/`os.popen`/`shell=True`/`os.environ`/HTTP or socket code. Note the single network path is `git fetch origin <base>` in `new --apply`; the new section states it.
- **Checks run now:** `python3 -m unittest discover -s tests` → 22 tests, OK; `python3 tools/skill-security-gate.py` → PASSED (1 approved `AST4`, 0 unapproved; a first run flagged `AE1` on two new lines that bare-referenced the script path, fixed by rewording before commit); `sdlc.py check … --stage review` → OK; `git diff 7870029 -- spec.md` touches only the approval header.
- **Reassessed:** R-01 resolved, R-03 resolved, P-01 resolved, R-02 still open (`minor`). Round-1 evidence below that is not repeated above is earlier evidence, not a new run.

## Baseline and limits

- **Contract:** `spec.md` approved at C1 `7870029`, `plan.md` approved at C1 `a6441e0`. `git diff <C1> -- <artifact>` touches only the approval header for both (no contract-body edit). `sdlc.py check .sdlc/specs/007-sdlc-tool-and-index --stage review` → OK (run now).
- **Branch/diff:** `feature/007-sdlc-tool-and-index`; audited `37365a4..HEAD` (15 files, +3322/−57). Delivery commits from `execution.md`: `cc79ebb`, `97f8b78`, `e351faf`, `c23b08e`, `063d19d`, `8a51d9a` (plus `docs(...)` execution commits). Execution `Mode: subagent (self)`, `Status: SUCCESS`.
- **Publication:** not verified (no remote inspected; Review does not push). Working tree: untracked `.sdlc/specs/007-sdlc-tool-and-index/pocs/` and `tests/__pycache__/`.
- **Out-of-scope diff check:** every changed file is in the declared `Write paths` (`sdlc.py`, `tests/test_sdlc.py`, the 9 skill files, `README.md`, `docs/index.html`) except `.sdlc/project-context.md` (see R-01). The `execution.md` is workflow-owned.
- **Risk triggers:** spec declares public contract change + security and includes `Alternatives` (Options A/B) with a resolved decision — not improperly omitted.
- **Checks run now (2026-12-22, Python 3.13.3):**
  - `python3 -m unittest discover -s tests` → 22 tests, OK.
  - `python3 tools/skill-security-gate.py` → PASSED (1 finding, `AST4` at `sdlc.py:126`, approved exception). A first sandboxed run failed only for environment reasons (read-only `uv` cache); it passed on a rerun outside the sandbox.
  - Direct observation: grep of `sdlc.py` finds `subprocess` only in the single `run_git` helper, and no `eval`/`exec`/`os.system`/`os.popen`/`shell=True`/network/`os.environ` usage.
- **Not run:** remote `skills.sh` audit (out of scope pre-merge by spec); manual cross-file link check was done by sampling greps only, not exhaustively.

## Verified requirements

| AC | Task | Evidence | Result |
|---|---|---|---|
| AC-01 `new` | T007-01 | `test_new_*` (dry-run, apply, repeat refusal, dirty tree, existing branch, ID collision, bug/`fix/`) pass now | verified |
| AC-02 `list`/index | T007-01 | `test_list_dry_run_and_apply_idempotent` passes now | verified |
| AC-03 `check` | T007-02 | `test_check_*` (headers, status, readiness, blocked/cancelled, post-approval diff, traversal) pass now; ran `check` on this feature | verified |
| AC-04 `state` | T007-02 | `test_state_*` (dry-run, `C1→C2` isolation, C1 reuse, gates, blocked/resume, cancelled, invalid transitions, idempotency) pass now | verified |
| AC-05 `evidence` | T007-03 | `test_evidence_*` (template creation, append-preserving, refusals, bug/plan upstream) pass now | verified |
| AC-06 `--json`/safety/hygiene | T007-01..03 | `test_safety_*`, `test_sdlc_script_ast_scanner_hygiene` pass; grep above confirms | verified |
| AC-07 stage docs / index boundary | T007-04, T007-05 | `code.md` and `review.md` state "Never read `.sdlc/index.md`"; `workflow.md` freezes the index in the contract table; `spec.md` reads it; stage steps delegate to `sdlc.py` | verified (sampled, see limits) |
| AC-08 E2E + gate | T007-03 | `test_full_feature_lifecycle_spec_code_review` passes; security gate PASSED | verified |

`execution.md` claims (`Covered: AC-01..AC-08`, `Pending: None`) match the independent evidence.

## Findings

- **R-01 — Out-of-scope edit of `.sdlc/project-context.md`.** **Severity:** major. **Status:** resolved (user accepted the deviation in round 2; Option A kept, no amendment). **Evidence:** `git diff 37365a4..HEAD -- .sdlc/project-context.md` adds the `AST4` exception table row; the file is not in the `Scope` or any task's `Write paths` in `spec.md`/`plan.md`. **Impact:** an unplanned change to project-level security configuration was made without a contract amendment. It was user-approved on 2026-12-22 and recorded as `D-01`, and the gate relies on it, so there is no functional defect. **Correction:** the user explicitly accepts the deviation, or the contract is amended and re-approved (`spec`/`plan`, `C1 → C2`) to list `.sdlc/project-context.md` for this exception. Review does not edit upstream artifacts. **Acceptance and test:** recorded acceptance or an amended and approved contract; the re-audit sees the file covered by scope.
- **R-02 — `execution.md` keeps stale `none (PENDING)` delivery-commit lines.** **Severity:** minor. **Status:** resolved (round 4: `c902956`, one entry per task). **Evidence:** `## References` lists `T007-01..05: none (PENDING)` alongside the real `SUCCESS` commits. **Impact:** contradictory evidence for readers; the append-preserving rule allowed it but the record is misleading. **Correction:** Code removes or marks the placeholder lines as superseded. **Acceptance and test:** `## References` shows one entry per task.
- **R-03 — POC record `pocs/POC-01-install-alert-check.md` is untracked.** **Severity:** minor. **Status:** resolved (round 2: committed in `08d7291`, `git ls-files` lists it). **Evidence (round 1):** `git status --short` showed `?? .sdlc/specs/007-sdlc-tool-and-index/pocs/`, yet the approved `spec.md` links to it. **Impact:** a broken link on the branch once merged. **Correction:** the user commits the record (Spec owns `pocs/`). **Acceptance and test:** `git ls-files` lists the file.
- **R-04 — Approved `spec.md` `Scope` text still describes the old `new`/`state` behavior.** **Severity:** minor. **Status:** open (advisory, from round 2). **Evidence:** `spec.md` lines 27, 30, and 87 still say `new` "verifies a clean working tree" and `state` stages "only the target artifact" for both commits, while AC-01, AC-04, and AC-06 now say otherwise; recorded as `D-04` (only the criteria were changed, as the change-mode criterion path allows). **Impact:** the contract contradicts itself in prose; the criteria (which are audited) are correct and the delivery matches them. **Correction:** optionally amend the `Scope` text through `spec` and re-approve (`C1 → C2`); Review does not edit upstream artifacts. **Acceptance and test:** the `Scope` text agrees with AC-01/AC-04/AC-06.

## Decision audit

- **P-01 — D-01: AST4 exception and `allowed-tools` frontmatter.** **Status:** resolved (user confirmed approval and acceptance in round 2). **Source:** `execution.md` `## Spec deviations` D-01. **Criterion:** AC-08 (zero unapproved findings) and the `decided` rule that exceptions need user approval. **Impact:** consistent with AC-08 and approved by the user. The scope gap is tracked in R-01. **Classification:** non-blocking. **Correction:** none beyond R-01. **Re-audit:** the `AST4` exception is limited to `sdlc.py` and the gate confirms it.
- **P-03 — D-04..D-06 (round 2).** **Status:** resolved. **Source:** `execution.md` D-04, D-05, D-06. **Criterion:** the round's `I-01`..`I-04` and AC-01/AC-04/AC-06. **Impact:** D-04 is tracked as R-04; D-05 (`dont_write_bytecode` in the test runner) and D-06 (`collect_used_ids` counts only directories) are consistent with the instruction and tests. **Classification:** non-blocking. **Correction:** none beyond R-04. **Re-audit:** 65 tests pass; the gate passes.
- **P-02 — D-02: scanner-safe wording in `SKILL.md`/`workflow.md`.** **Status:** resolved. **Source:** `execution.md` D-02. **Criterion:** AC-08. **Impact:** wording only. **Classification:** non-blocking. **Correction:** none. **Re-audit:** the gate passes.

## Conclusion

**Latest (round 2, 2026-12-23):** `Result: pass`. `I-01`..`I-04` are delivered and verified (see `## Round history`); only the advisory minor R-04 is open. `pass` completes the audit only; it does not merge, publish, or accept the delivery — final acceptance belongs to the user.

**Original audit (2026-12-22):** the delivery meets AC-01..AC-08. The 22 tests pass and the local security gate passes. R-01, R-02, and R-03 are resolved; no finding is open. `Result: pass` completes the audit only (awaiting user acceptance); it does not merge, publish, or accept the delivery. Remote `skills.sh` audits remain unverified before publishing, as the spec accepts. No `pr.md` was written because no Feature PR drafts preference is saved in `.sdlc/project-context.md`.

## Round history

### Round 2 — 2026-12-23

- **Instruction audited** (`execution.md` `## Round 2`, branch `change/007-r2`, `Base commit` `4b64d36`, audited `4b64d36..HEAD`: 15 files, +1014/−1000; commits `debcda7`, `0cf0745`, `5fd45cf`, `01f0603`):
  - **I-01 (`--base`, `--branch-name`):** both flags exist on `new` and `round`; names go through `validate_ref_name` (checked now: `-x`, `--orphan`, and `a b` are refused; `a/b` and `feat/x-1` are accepted); an item's own branch is read from its `Branch` header. `TestSdlcBaseAndBranchName` passes. Delivered.
  - **I-02 (no lock on its own file):** `C2` carries the regenerated `.sdlc/index.md`; `new` and `round --branch new` need no clean tree; `round --branch continue` still does; Git's own error is shown on refusal. The covering tests pass. Delivered.
  - **I-03 (cohesion):** one `KINDS`/`CONTRACT_STATUS_ORDER` table and shared helpers; no behavior change observed beyond D-06. All earlier tests pass except the three updated for I-02. Delivered (structure judged by reading the diff and the tests, not by a metric).
  - **I-04 (faster tests):** the suite ran in 9.9 s now (record: 21 s → 12 s); `TestSdlcCommandLine` and the end-to-end test keep the command-line path. Delivered.
- **Risk triggers:** the recorded line is `public contract change — user chose to proceed` (the user stated `sdlc.py` is internal; the exemption was written in `.sdlc/project-context.md` on condition that every reference is updated in the same round). The diff matches: `SKILL.md`, `branching.md`, `workflow.md`, `change.md`, `spec.md`, `bug.md`, `README.md`, `docs/index.html`, and `CHANGELOG.md` all reflect the new flags and behavior; a `user chose to proceed` is not a finding. No other trigger applies: no new dependency, schema, or irreversible operation. The only network path remains `git fetch origin`.
- **Criterion audit:** the round changed AC-01, AC-04, and AC-06 (previous `Approved commit` `7870029`, new `C1` `debcda7`, `C2` `0cf0745`). `sdlc.py check 007 --stage review --round` → OK; `git diff 0cf0745 HEAD -- spec.md` is empty (no post-approval body edit). The delivery matches the updated criteria. The `Scope` prose was not updated (R-04, minor).
- **Checks run now:** `python3 -m unittest discover -s tests` → 65 tests, OK; `python3 tools/skill-security-gate.py` → PASSED (1 approved `AST4` at `sdlc.py:183`, 0 unapproved; run outside the sandbox); grep of `sdlc.py` finds no `eval`/`exec`/`os.system`/`os.popen`/`shell=True`/`os.environ`/network code, and `subprocess` only in `run_git`. Working tree clean.
- **Not run / limits:** publication not verified (no push inspected); the remote `skills.sh` audit is unverified, as the spec accepts; the refactor was not compared line by line with the old code (behavior is covered by the tests). `Self-review: unknown` (`execution.md` does not record who implemented the round).
- **Result:** `pass` (`Status: complete`), awaiting user acceptance. No `pr.md` was written (no Feature PR drafts preference saved, and this is a round).
