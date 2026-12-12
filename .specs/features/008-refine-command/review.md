# REVIEW — Refine command

**Source:** [Feature](feature.md) · [Spec](spec.md) · [Plan](plan.md) · **Date:** 2026-12-12 · **Status:** complete

## Baseline and limits

Audited `feature/008-refine-command` at `ada7e33` against `origin/main` at `aa75476`. The worktree was clean. The delivery commit `15f513b` matches the five T008-01 paths recorded in [execution.md](execution.md). `git ls-remote` confirmed the integration tip and returned no feature branch. No local POC branches exist. Live Docker, subscription login and link-shortener runs are deferred until items 006–009 are delivered. [Prior prototype runs](../../backlog.md#what-was-already-tried-2026-12-12) provide historical evidence for the container and CLI approach.

Re-audited local commit `478dc4a`. Its two paths match the single correction batch and its execution entry. The approved inputs and earlier execution entry are intact.

## Verified requirements

- **T008-01 / S008-01, S008-02, S008-06.** Traced both invocation forms and single-item and ordered backlog selection in the command, README, site and routing. Invalid input stops before writes. Unrelated entries are preserved. Docker failure, unresolved access or POCs, failed checks and an undecided model table keep affected items pending. The instructions allow an earlier undelivered item under `Depends on` and preserve Docker-free manual use.
- **S008-03.** The recipe specifies the non-root user, limited build context, two volumes, explicit gate-file transfer and separate application service. The re-audit verified the corrected Git transfer and credential-file history guard in R-01 and R-02.
- **S008-04.** Compared CLI flags, subscription checks, version pins, time limits, disposable branches and persistence with the prototype. The corrected instructions configure the prototype's local probe identity and require a new commit, verified in R-03.
- **S008-05.** The example follows item 009. The instructions request current published prices and benchmarks, include correction costs and context pricing, conditionally propose Top for early stages and reuse the editable owner-decided table.
- **Checks on 2026-12-12.** `python3 .autopilot/check.py` passed (16 files, 9 commands). `git diff --check origin/main...HEAD` passed. With Git 2.39.5, a temporary clone of a bundle containing only `refs/remotes/origin/main` failed at checkout as documented below.

The correction-round check on 2026-12-12 passed `python3 .autopilot/check.py` (16 files, 9 commands), `git diff --check origin/main`, and the focused Git checks below. The re-audit matched that evidence to the committed instructions.

## Findings

- **R-01 — Bundle clone omits the integration commit.** **Status:** resolved. **Evidence at `15f513b`:** [refine.md](../../../skills/sdd-lite/commands/refine.md#prepare-isolation-and-the-gate) bundles a remote-tracking ref. Plain `git clone --no-checkout` warned that the repository was empty and checkout failed with `reference is not a tree`. **Impact:** A clean environment cannot reach the gate. **Correction:** Explicitly import the bundled ref when cloning. **Acceptance and test:** Use the documented Git commands on a bundle of a remote-tracking ref and confirm the detached HEAD equals the exported tip. **Re-audit:** The documented clone fetch configuration imported the ref, and detached HEAD matched `aa75476`.
- **R-02 — The bundle can retain a previously committed credential file.** **Status:** resolved. **Evidence at `15f513b`:** [refine.md](../../../skills/sdd-lite/commands/refine.md#prepare-isolation-and-the-gate) bundles the full reachable history before checking whether `.env.local` is currently ignored and untracked. **Impact:** Removing a credential file from the tip leaves earlier copies accessible in the agent workspace. **Correction:** Verify the host file and check the integration history for that path before exporting. Stop on a match without printing contents. **Acceptance and test:** Trace the transfer with an ignored, untracked file that was removed in an earlier commit. It must stop before bundling. **Re-audit:** The documented history command detected an earlier commit with an empty fixture, even though the file at the tip was ignored and untracked. The committed procedure places the check before export.
- **R-03 — The edit-and-commit probe relies on host Git identity.** **Status:** resolved. **Evidence at `15f513b`:** [refine.md](../../../skills/sdd-lite/commands/refine.md#prove-each-cli) requires a commit in a fresh clone but omits the repo-local probe identity configured by all three prototype scripts. `git var GIT_AUTHOR_IDENT` with user config disabled and identity required returned 128 in a temporary clone. **Impact:** The probe can fail for a working subscription CLI when the clean container has no usable author identity. **Correction:** Configure a disposable clone-local probe identity before invoking the CLI. **Acceptance and test:** Confirm the fresh clone can commit with the documented local identity and the instructions verify a new commit directly. **Re-audit:** A fresh clone using the two documented local settings produced a new commit with the expected file, content and message. The procedure requires HEAD to advance.

## Decision audit

D-01 follows S008-03's approved transfer choice. R-01 and R-02 address its implementation. D-02 follows S008-05's editable table and current-source requirement. The correction entry's D-03, D-04 and D-05 implement the approved transfer and probe requirements. No upstream deficiency, skipped or capped task review, or blocking decision point was found.

## Conclusion

One correction batch resolved R-01 through R-03. No finding or blocking decision point remains open.
