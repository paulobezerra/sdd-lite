# SPEC — End to end measurement

**ID:** 014-end-to-end-measurement · **Status:** approved · **Date:** 2026-12-28
**Branch:** `feature/014-end-to-end-measurement`
**Approved commit:** df72aae

<!-- Keep all section headings, header keys, Status values, and structural markers (Status, Approved commit, Blocked, Return to, AC-XX, Risk triggers, Open items, Status history, TNNN-XX, etc.) fixed in English; write prose in the project's configured artifact language. Fixed sections (5) are always included. Optional sections (7) are included ONLY when populated; never render empty headings or "None" placeholders. -->

## Origin

[improvements/end-to-end-measurement](../../backlog/improvements.md#end-to-end-measurement)

## Need

SDD Lite declares it is more economical and more agile than Spec Kit and OpenSpec, with the same efficiency and effectiveness. Nobody knows where it falls short. This spec finds those bottlenecks by running POCs, fixes the small ones, and sends the large ones to a new backlog front.

## Scope

- **Included:**
  - Three POCs, each with 9 runs (SDD Lite, Spec Kit, OpenSpec × Codex Luna, Antigravity Gemini Hydrogen, Claude Haiku), 27 in total: a new link shortener, a planted defect, and an improvement.
  - A fourth POC repeating the SDD Lite runs with shorter texts and flow.
  - A fifth POC judging the deliveries of the three frameworks with one blind reviewer.
  - A `benchmarks/` folder with the scripts, Docker files, requests, hidden tests, and reports, so the benchmark can be run again.
  - Five small fixes, taken out of the new front:
    - `sdd new` must not create a branch that loses `init` files committed locally and absent from the remote base.
    - `review` commits `review.md`.
    - `bug.md` states the exact form of `Open decisions` that approval accepts.
    - `code all` without a target says how to find the pending spec or bug.
    - `code` writes each update of `execution.md` in one write, after `sdd evidence`.
  - The front `.sdd/backlog/benchmark-gaps.md` for the bottlenecks that need a decision or a larger change.
- **Out of scope:** the code the models generate (kept outside the repository), any real project of the user, a run without a framework, and work on the items left in the new front.
- **Constraints and baseline:**
  - Each POC runs only after the user approves it.
  - Paid subscriptions only: no API key, no extra usage. Money is an estimate from token counts.
  - One Docker container per run. Each run aims at 5 minutes and is cut at 10.
  - SDD Lite is measured at commit `6d9fa11`, Spec Kit at 1.5.1, OpenSpec at 2.4.2. After the five fixes, the nine SDD Lite runs are repeated once, at one commit that the report records; competitor runs are not repeated.
  - `benchmarks/` is written while the POCs run, without Code or Review. This is an exception to the POC policy, decided by the user.

## Acceptance criteria

- **AC-01:** given a scenario, when its runs start, then all nine share the starting code, the request, and the scripted replies, and no run sees another.
- **AC-02:** given a finished run, when its record is read, then it shows per stage: tokens (input, cache, output), time, turns, instruction files read, failed commands, and repeated stages; and per run: messages, approvals, hidden tests passed, and whether review, documentation, and commit happened.
- **AC-03:** given a run that fails, is cut, or lacks a metric, when the report is built, then it shows the reason, never zero.
- **AC-04:** given the three POCs, when the report is read, then each of the four values says better, equal, or worse against each competitor, with raw numbers, both with all pairs and without the `new-application`/`codex` pair, in which SDD Lite delivered no code. A run that delivered no code never counts as economical. Tokens and time are equal when the difference may be chance (95% interval of the paired ratios includes 1).
- **AC-05:** given each bottleneck, when the spec ends, then it is either fixed here (small, no product decision) or it is an item with its evidence in `benchmark-gaps.md`. The fixes are shown by repeating the nine SDD Lite runs once, after all five are ready, with the measured commit recorded; a run that fails is reported, not repeated.
- **AC-06:** given the repository after delivery, when it is reviewed, then one command repeats any run, and no generated application code is committed.
- **AC-07:** given a POC about to start, when its pre-flight check runs, then any failing item stops it before the matrix starts and is shown with its reason; once started, no run waits for a person and none outlives 10 minutes.
- **AC-08:** given a run, when its container works, then it sees no Git history of the task, no hidden test, and no correct version, and reaches only its model's service; its logs are audited, and a run that looked for the answer is marked.
- **AC-09:** given `init` files committed locally (in `HEAD` or the local base branch) and absent from the remote base, when `sdd new` runs, then it refuses before creating anything; the agent explains why, names the commits a push would send, asks the user's permission, and on a yes pushes and continues the command; without it, nothing is pushed.
- **AC-10:** given a finished `review`, when the working tree is read, then `review.md` is in a local commit of its own, never pushed and with no other file.
- **AC-11:** given a `bug.md` with no open decision, when `bug` writes it from the template and command, then `Open decisions` is in the form that `sdd state approved` accepts.
- **AC-12:** given `code all` without a target, when one spec or bug is pending, then the command tells how to find it without reading `.sdd/index.md`; when more than one is, the agent asks.
- **AC-13:** given a `code` run, when `execution.md` is updated, then each update is one write made after `sdd evidence`, and an interrupted `all` run can still be resumed from it.
- **AC-14:** given `init` files present and not committed, or already on the remote base, when `sdd new` runs, then it works as before.

## Impacts and verifications

- **Risk triggers:** none
- **Affected files, consumers, and contracts:** new `benchmarks/`, the new front, `skills/sdd-lite/` (`scripts/sdd.py`, `commands/bug.md`, `commands/code.md`, `commands/review.md`, `templates/bug.md`, `guidelines/workflow.md`), `tests/test_sdd.py`, and `docs/specs/`. A fix that meets a risk trigger goes back to this spec first.
- **Why no trigger:** the new refusal of `sdd new` replaces a success that leaves an unusable branch, with no change of parameter or output format; a push happens only with the user's permission.
- **Applicable verification gate:** for skill fixes, `python3 -m unittest tests/test_sdd.py` and `python3 tools/skill-security-gate.py`; `sdd check` on the new front.
- **POC-01, new application (concluded, results accepted 2026-12-28):** SDD Lite spent more tokens than both competitors · [record](pocs/POC-01-new-application.md)
- **POC-02, planted defect (concluded, accepted):** same tests passed, most tokens · [record](pocs/POC-02-planted-defect.md)
- **POC-03, improvement (concluded, accepted):** same tests passed, more tokens with two of three CLIs, code committed · [record](pocs/POC-03-improvement.md)
- **POC-04, lean texts (concluded, accepted):** tokens and time fall with shorter texts and flow; review stays · [record](pocs/POC-04-lean-texts.md)
- **POC-05, blind review (concluded, accepted):** confirmed serious defects over eight pairs: SDD Lite 5, Spec Kit 5, OpenSpec 2; none on the defect or improvement scenarios · [record](pocs/POC-05-blind-review.md)

## Tasks

Run in this order, one at a time; T014-06 needs the other five.

- **T014-01 — `sdd new` does not lose the `init` files.**
  - **Criteria:** AC-09, AC-14
  - **Write paths:** `skills/sdd-lite/scripts/sdd.py`, `skills/sdd-lite/commands/spec.md`, `skills/sdd-lite/commands/bug.md`, `skills/sdd-lite/guidelines/branching.md`, `skills/sdd-lite/guidelines/change.md`, `skills/sdd-lite/guidelines/workflow.md`, `tests/test_sdd.py`, `docs/specs/item-creation.md`, `docs/specs/cli-contract.md`
  - **Acceptance:** given `init` files committed locally only, when `sdd new` runs for a spec, bug, or change, then it refuses with the reason and creates nothing, and the instructions make the agent ask before pushing and then continue; given them uncommitted or on the remote base, it behaves as before
  - **Test:** two tests in `tests/test_sdd.py`: committed only locally (fails before the change) and present but uncommitted
  - **Gate:** `python3 -m unittest tests/test_sdd.py`, `python3 tools/skill-security-gate.py`
- **T014-02 — `review` commits `review.md`.**
  - **Criteria:** AC-10
  - **Write paths:** `skills/sdd-lite/commands/review.md`, `skills/sdd-lite/guidelines/workflow.md`, `skills/sdd-lite/guidelines/change.md`, `docs/specs/review.md`
  - **Acceptance:** given a finished review, then `review.md` alone is in a local commit, never pushed; `pr.md` and other files are left as they are
  - **Test:** real check: run `review` on a disposable repository and read `git log` and `git status`
  - **Gate:** `python3 -m unittest tests/test_sdd.py`, `python3 tools/skill-security-gate.py`
- **T014-03 — `Open decisions` is written in the accepted form.**
  - **Criteria:** AC-11
  - **Write paths:** `skills/sdd-lite/templates/bug.md`, `skills/sdd-lite/commands/bug.md`
  - **Acceptance:** given a bug with no open decision, then the template and command require the section to read exactly `None`, with no explanation
  - **Test:** real check: a `bug.md` written that way passes `sdd check --stage bug`; one with an explanation is still refused
  - **Gate:** `python3 -m unittest tests/test_sdd.py`, `python3 tools/skill-security-gate.py`
- **T014-04 — `code all` finds the pending item.**
  - **Criteria:** AC-12
  - **Write paths:** `skills/sdd-lite/commands/code.md`
  - **Acceptance:** given `code all` without a target, then the command says how to find the pending spec or bug without reading `.sdd/index.md`, and to ask when there is more than one
  - **Test:** real check: run `code all` on a disposable repository with one approved, unimplemented spec
  - **Gate:** `python3 -m unittest tests/test_sdd.py`, `python3 tools/skill-security-gate.py`
- **T014-05 — `execution.md` is written once per update.**
  - **Criteria:** AC-13
  - **Write paths:** `skills/sdd-lite/commands/code.md`, `docs/specs/task-execution.md`
  - **Acceptance:** given a task or wave that ends, then the agent runs `sdd evidence` and writes the rest of the record in one write; an interrupted `all` run still resumes from it
  - **Test:** real check: the log of a `code` run shows one write to `execution.md` per update
  - **Gate:** `python3 -m unittest tests/test_sdd.py`, `python3 tools/skill-security-gate.py`
- **T014-06 — The benchmark is rerun, reported, and committed.**
  - **Criteria:** AC-01 to AC-08
  - **Write paths:** `benchmarks/`, `.sdd/backlog/benchmark-gaps.md`
  - **Acceptance:** given T014-01 to T014-05 committed and the user's approval to run, then the nine SDD Lite runs happen once at that recorded commit; the report gives the results before and after, includes POC-04 and POC-05, shows both comparisons of AC-04, and sends every bottleneck to a fix or an item; the README states what the runs proved; a criterion the runs do not show is listed as not met; no generated application code is committed
  - **Test:** real check: `python3 benchmarks/report.py <label>` reproduces the report's tables, and each criterion is matched against a file or a run record
  - **Gate:** `sdd check .sdd/backlog/benchmark-gaps.md`; `git status` shows only the write paths and SDD artifacts

## Dependencies

- **Approval to rerun:** T014-06 uses the saved subscription logins; no model runs until the user approves.
