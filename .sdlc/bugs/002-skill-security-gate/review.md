# REVIEW — Security alerts after 003 merge and missing local skill security gate

**Source:** [bug.md](bug.md) · **Date:** 2026-12-22 · **Status:** complete

## Baseline and limits

- **Branch, commits, and diff examined:** Local branch `fix/002-skill-security-gate` at `HEAD` `e4bbdb0` compared against `origin/main` (`a45fc0b`, 7 commits: `8149540`, `f0b8e60`, `f453e80`, `de4bda7`, `96028bb`, `fa0b59b`, `e4bbdb0`; 12 files changed, 630 insertions, 14 deletions).
- **Working tree and pre-existing changes:** Clean for tracked files. `git status --short` shows only pre-existing untracked `.sdlc/specs/004-states-and-approval/`, which remained untouched as required by [bug.md](bug.md).
- **Publication check:** Local remote-tracking ref `origin/fix/002-skill-security-gate` matches `HEAD` (`e4bbdb0`), consistent with the user-authorized push recorded in [execution.md](execution.md). Live remote state (`git ls-remote`) was not queried in this audit (audit limit).
- **POC branch check:** `git branch --list 'poc/*'` returned empty; no POC branch exists and no POC code was copied, adapted, or merged.
- **Checks run now (2026-12-22):**
  - `python3 tools/skill-security-gate.py` (host, outside sandbox; `uvx` requires writable `~/.local/share/uv/tools/`): **PASSED** — exit `0`, SkillSpector `2.14.0` (`--no-llm`) scanned `skills/sdlc-lite` with `0` findings (`0` approved, `0` unapproved).
  - `python3 tools/skill-security-gate.py --target /tmp/sdlc-lite-pre-003/skills/sdlc-lite/` (host, outside sandbox): **PASSED negative check** — exited `1` as expected with `8` unapproved findings (`1x TR2`, `7x EA2`, `0` approved).
  - `bash -n .githooks/pre-commit`: **PASSED** (exit `0`); verified `.githooks/pre-commit` is executable (`-rwxr-xr-x`) and `git config --get core.hooksPath` is `.githooks`.
  - Relative Markdown link check across `skills/sdlc-lite/**/*.md` (Python stdlib): **PASSED** — `73` real relative links across `21` files resolved (`0` broken; `../../backlog.md` in `skills/sdlc-lite/templates/spec.md:10` is an inline-code consumer-repo example placeholder, not a skill-internal link).
  - Exception parser unit check (Python stdlib against `tools/skill-security-gate.py`): **PASSED** — confirmed `.sdlc/project-context.md` yields `{}` (fenced example table ignored), a valid row with `skills/sdlc-lite/` prefix normalizes to `("EA2", "commands/spec.md")`, and a placeholder `Approved by` (`TBD`) raises `GateError`.
  - `grep -rnEi 'skillspector|skill-security-gate|pre-commit|skills-sh|skills\.sh' skills/sdlc-lite/`: **PASSED** — zero matches (nothing scanner- or gate-related entered `skills/sdlc-lite/`).
- **Evidence inherited from [execution.md](execution.md) (not re-run in this audit):**
  - `B002-03` user-executed `npx skills add https://github.com/paulobezerra/sdlc-lite/tree/fix%2F002-skill-security-gate -g` output and 2 live anonymous polls (`t=0m` and `t+3m`) of `GET https://skills.sh/api/v1/skills/audit/paulobezerra/sdlc-lite/sdlc-lite`.
- **Audit limits:**
  - SkillSpector ran in offline `--no-llm` static mode as specified in [bug.md](bug.md) and `.sdlc/project-context.md`; LLM semantic analyzers are not enabled.
  - `B002-03` polling stopped at `t+3m` (2 polls) instead of 15 minutes per explicit user instruction; `skills.sh` re-audit of the fixes can only be observed after merging `fix/002-skill-security-gate` to `main`.
  - Live remote state on `origin` was not queried during Review.

## Verified requirements

- **B002-01 — Rephrase the 8 SkillSpector `--no-llm` findings in `skills/sdlc-lite/` without changing workflow behavior:**
  - **Execution claim:** `SUCCESS` (`8149540`, attempt 1), 6 files changed (8 insertions, 8 deletions), 0 findings in SkillSpector `2.14.0`, 73 relative links resolved, plus `D-01` (`"write an optional plan"` → `"draft an optional plan"` in `skills/sdlc-lite/SKILL.md:3`).
  - **Observed behavior and independent evidence:** Direct diff inspection of `8149540` confirms only the 6 declared write paths were modified (`SKILL.md`, `commands/review.md`, `commands/spec.md`, `guidelines/poc.md`, `guidelines/workflow.md`, `templates/spec.md`). All 8 rephrasings from [bug.md](bug.md) plus `D-01` are wording-only and preserve workflow contracts, `003` decisions (quick verification remains part of analysis within its local-only safety boundary; POC still requires explicit user authorization), and agent activation for bug flows. Independent gate run (`python3 tools/skill-security-gate.py`) exited `0` with `0` findings (`0` approved, `0` unapproved), and all 73 skill-internal relative Markdown links resolve.
  - **Pending work:** None.

- **B002-02 — Add the repository-local pinned SkillSpector `2.14.0` gate, pre-commit hook, and project-context/implementation documentation:**
  - **Execution claim:** `SUCCESS` (`f453e80`, attempt 1), 4 files changed (`tools/skill-security-gate.py`, `.githooks/pre-commit`, `.sdlc/project-context.md`, `.sdlc/implementation.md`), gate passes on `skills/sdlc-lite/` and fails on `/tmp/sdlc-lite-pre-003/skills/sdlc-lite/`, hook syntax valid, `.githooks` activated locally, `D-02` table schema defined.
  - **Observed behavior and independent evidence:** Direct diff and code inspection confirms `f453e80` touched only the 4 declared write paths outside `skills/sdlc-lite/`. `tools/skill-security-gate.py` is stdlib-only, pins `SKILLSPECTOR_VERSION = "2.14.0"`, runs `uvx --from skillspector==2.14.0 skillspector scan <target> --no-llm --format json --output <temp>` with `shell=False`, fails closed on scanner errors, parses `### Approved SkillSpector exceptions` while ignoring fenced code blocks, normalizes skill-relative paths, and rejects incomplete/placeholder entries. `.githooks/pre-commit` is executable, passes `bash -n`, and invokes `python3 tools/skill-security-gate.py` when staged files touch `skills/sdlc-lite/`; `core.hooksPath` is `.githooks`. `.sdlc/project-context.md` and `.sdlc/implementation.md` document the pinned `2.14.0` gate, deliberate version-update procedure, hook activation, `Approved SkillSpector exceptions` (`None`), and mandatory Review gate requirement. Independent positive (`exit 0`, 0 findings), negative (`exit 1`, 8 unapproved findings on `/tmp/sdlc-lite-pre-003/skills/sdlc-lite/`), and exception-parser unit checks all passed.
  - **Pending work:** None.

- **B002-03 — Verify whether the `skills.sh` audit API reflects the published bug branch and add the pre-merge API gate script if it does:**
  - **Execution claim:** `SUCCESS` (attempt 2, no commit/code changes), user pushed `fix/002-skill-security-gate` and ran `npx skills add https://github.com/paulobezerra/sdlc-lite/tree/fix%2F002-skill-security-gate -g` (confirmed branch clone via updated `SKILL.md` description while displaying cached `main` repo-level audit), 2 live anonymous polls (`t=0m`, `t+3m`) returned unchanged `main` `auditedAt` timestamps, user stopped polling early at `t+3m`, outcome `(b)` applied (no `tools/skills-sh-audit-gate.py` created).
  - **Observed behavior and independent evidence:** Verified via `git diff --stat a45fc0b..HEAD` and repository state that `tools/skills-sh-audit-gate.py` was not created and no changes were made to `skills/sdlc-lite/`, `.sdlc/project-context.md`, or `.sdlc/implementation.md`, matching outcome `(b)` in [bug.md](bug.md). Live HTTP poll responses and installer output are inherited from [execution.md](execution.md) (not re-executed here); early stop at `t+3m` was user-authorized.
  - **Pending work:** None (post-merge observation of `skills.sh` re-audit on `main` is outside this bug branch's pre-merge scope).

## Findings

None.

## Decision audit

None.

- **Reviewed entries (all consistent, no `P-NN` divergences):**
  - `D-01` (`B002-01`): Rephrasing `"write an optional plan"` to `"draft an optional plan"` in `skills/sdlc-lite/SKILL.md:3` to resolve the secondary `TR2` match on `'write'` is implementation-level and consistent with [bug.md](bug.md) (zero findings, zero exceptions, wording-only) and `.sdlc/implementation.md`.
  - `D-02` (`B002-02`): Defining the Markdown table schema under `### Approved SkillSpector exceptions` in `.sdlc/project-context.md` with fenced code block exclusion and path normalization is implementation-level and consistent with [bug.md](bug.md) and `.sdlc/implementation.md`.
  - `B002-03` (attempt 1 skipped task review): Skipped only because attempt 1 was `PENDING` awaiting the documented external user prerequisite (`git push` + `npx skills add`); subsequently completed and reviewed in attempt 2 (`Task review: orchestrator — passed`) with user-authorized early polling stop applying outcome `(b)`.
  - `Upstream deficiency`: `None` across all execution entries.

## Conclusion

- **Bug state:** `complete` — all three tasks (`B002-01`, `B002-02`, `B002-03`) are verified against [bug.md](bug.md) and `.sdlc/implementation.md`.
- **Verified gates:** Mandatory SkillSpector `2.14.0` static security gate (`python3 tools/skill-security-gate.py`) passed (`0` findings, `0` approved, `0` unapproved); negative gate test failed as expected (`8` unapproved findings on pre-003 fixture); `.githooks/pre-commit` syntax and activation verified; exception-parser unit checks, relative Markdown link check (`73` real links), and `skills/sdlc-lite/` cleanliness check all passed.
- **Blockers:** None (no open `R-NN` findings or blocking `P-NN` decision-audit points).
- **Limits:** SkillSpector ran in `--no-llm` static mode; live remote state on `origin` was not queried; `B002-03` live `skills.sh` polls (stopped early at `t+3m` per user instruction) and `npx skills add` output are inherited from [execution.md](execution.md), and `skills.sh` re-audit of the fixes can only be observed after merging to `main`.
