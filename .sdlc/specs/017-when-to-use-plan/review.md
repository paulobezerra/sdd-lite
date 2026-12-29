# REVIEW — When to use plan

**Source:** [spec.md](spec.md) · **Date:** 2026-12-28 · **Status:** complete · **Result:** pass · **Self-review:** unknown
**Verdict:** AC-01 to AC-08 met; no `R-NN` findings, no `P-NN` points; awaiting user acceptance

## Baseline and limits

- **Contract:** `spec.md`, `Approved commit: b343df3`, intact (`sdlc check --stage review`: OK). No `plan.md`.
- **Delivery:** branch `feature/017-when-to-use-plan` in the `sdlc-lite-017` worktree, `ec7507e..HEAD`: `dc63c74` (change) and `a29b246` (execution record). `execution.md`: `direct`, `SUCCESS`. The only uncommitted path is the untracked `.idea/`, which is not part of the delivery.
- **Publication:** not proven. No remote-tracking branch contains `HEAD`; no fetch was run, and the local `origin/main` is still the branch point `6d9fa11`.
- **Scope:** the changed files are inside the declared write paths (`skills/sdlc-lite/` Markdown only, `README.md`, `docs/index.html`, `docs/specs/`) plus the item's own `execution.md`. `sdlc.py`, the `plan.md` format and lifecycle, and the bug and change flows are unchanged. The `.sdlc/index.md` and backlog `ID` lines come from the approval commits.
- **POC:** `poc/014-POC-01-noninteractive-questions` belongs to another item and has no commit on the skill, `README.md`, or `docs/`.
- **Checks run in this review (2026-12-28, local):**
  - `python3 tools/skill-security-gate.py`: pass (1 approved `AST4`, 0 unapproved).
  - `python3 -m unittest tests/test_sdlc.py`: pass, 100 tests.
  - `sdlc.py check` on `docs/specs/{planning,specification,task-execution}.md`: pass.
  - `git diff --check 6d9fa11..HEAD`: pass.
  - Relative links of the changed Markdown (templates and `.sdlc/` skipped): pass.
  - Search for `dependen|wave|multi-task|multiple tasks|several tasks|plan.md` in the skill, `README.md`, and `docs/`: no statement of the old criterion.
- **Limits:** AC-01 to AC-07 were verified by reading the procedures, not by running an agent through each case. These are instructions whose behavior depends on agent judgment (what counts as a large delivery, whether a task needs a pending result), as accepted in the spec's `Technical decision`.
- **Outside this delivery:** as before this change, an unapproved `plan.md` in the folder makes `check --stage code` refuse the item. A user who starts `plan` on a spec with `Tasks` and gives up has to deal with that file before running `code`. `sdlc.py` is out of scope here.

## Verified requirements

All criteria belong to `T017-01`; `execution.md` claims all eight as covered.

| Criterion | Evidence in the delivered text | Result |
| --- | --- | --- |
| `AC-01` | `commands/spec.md` section 4.2: tasks in `## Tasks` by default, in execution order; dependencies alone do not call for `plan`; next step is `code` | met |
| `AC-02` | `commands/spec.md` section 4.2, first sub-item: omit `## Tasks` on request or for parallel subagents and direct to `plan` | met |
| `AC-03` | `commands/spec.md` section 4.2, second sub-item: one-line suggestion, no fixed number, tasks stay without a positive answer | met |
| `AC-04` | `commands/spec.md` section 4.2 and `templates/spec.md`: dependency stated in `Acceptance`, no new field; `commands/code.md` section 3.2 reads it there | met |
| `AC-05` | `commands/code.md` sections 7.3.1 and 7.4: a task that needs, or may need, a `PENDING` result is not implemented and the reason is recorded; clearly independent tasks run | met |
| `AC-06` | `commands/plan.md` opening paragraph: spec `## Tasks` left unchanged, `plan.md` used once approved; `commands/code.md` and `commands/review.md` read `plan.md` when present | met |
| `AC-07` | `code` and `review` still read `plan.md` when it exists; waves and gates unchanged | met |
| `AC-08` | `SKILL.md`, `guidelines/workflow.md`, `commands/plan.md`, `templates/{spec,plan,review}.md`, `README.md`, `docs/index.html`, and `docs/specs/{planning,specification}.md` state the new criterion; search above finds no leftover | met |

`Risk triggers: none` matches the diff: no command, parameter, file format, or `--json` field changed, so no `Alternatives` section was required. No tests were added or removed by the delivery.

## Findings

None.

## Decision audit

None

## Conclusion

The delivery matches the approved spec. `Result: pass`: the security gate, unit tests, `docs/specs` checks, diff and link checks passed; there are no open findings or decision points. `pass` completes the review audit only and does not close or accept the delivery — final acceptance belongs to the user. Items 014 to 016 are being worked on in parallel: whoever merges later integrates `origin/main` and reruns the gates, as the spec's parallel work note says.
