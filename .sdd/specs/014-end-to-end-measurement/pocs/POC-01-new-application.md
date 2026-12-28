# POC-01 — new-application

**Spec:** 014-end-to-end-measurement · **Status:** concluded · **Date:** 2026-12-28

## Question and decision driver

Where does SDD Lite fall short against Spec Kit and OpenSpec when building a new application?

## Cost-benefit analysis and go/no-go

- **Estimated cost:** up to 9 runs of 10 minutes, in parallel; subscription quota, amount not known before this POC.
- **Value:** First numbers for the four values, and proof that the harness works.
- **Cheaper alternatives:** published comparisons; none of those read includes SDD Lite.
- **Recommendation:** justified.
- **User go/no-go (name, date):** go, Paulo Bezerra, 2026-12-28 ("rode a POC-01")

## Context

A link shortener in Next.js with SQLite: identification by e-mail only, link creation, list with a click counter per link, and public redirect. See [spec.md](../spec.md).

## Hypotheses

- **Viability:** the nine runs finish unattended, within 10 minutes each, and leave per-stage numbers that point to where SDD Lite spends more or delivers less.

## Method

First 3 runs, one per CLI, to catch harness errors; then the other 6. Hidden black-box tests judge each result. Each run aims at 5 minutes and is cut at 10.

## Isolation

- The starting code is copied without history into a new repository with one commit.
- The project name, README, and links that identify the original are removed.
- The container reaches only its model's service, through an allow list; dependencies are installed in the image; the CLI's web tools are off.
- Hidden tests and the correct version never enter the run container; judging happens in a separate clean one.
- A script searches the logs for history commands and web access, and marks the run.
- If the allow list stops a CLI from working, that CLI runs with web tools off and the audit only, and the report says so.

## Pre-flight

Run before the matrix; any failure stops the POC.

1. The image builds, and each CLI and tool answers its version.
2. The starting application builds and runs with no internet.
3. Hidden tests fail on the faulty or empty start and pass on the correct version.
4. One minimal call per CLI succeeds inside the restricted network: login valid, no permission prompt.
5. Each flow's commands are listed in its container, and no other flow's.
6. The script closes standard input, cuts at 10 minutes, and keeps the logs of a cut run.

## Measures and success criteria (fixed before running)

9 of 9 runs have per-stage numbers or a recorded reason; hidden tests reject an empty application and accept a correct one.

## Budget and actual cost

- **Authorized budget:** 9 runs, plus 3 reruns for harness errors, on subscription quota; one extra rerun of SDD Lite with Antigravity authorized by the user on 2026-12-28
- **Actual cost:** subscription quota only, no extra charge seen; tokens per run in Results

## Environment and safety

One throwaway container per run, only that CLI's saved login, no real project or user data, generated code outside the repository.

## Execution log

2026-12-28:

1. `python3 preflight.py new-application --call`: every check passed except the Codex call, refused by the plan's usage limit until 21:54 UTC. Claude and Antigravity answered through the allow list.
2. `python3 run.py new-application first sdd-lite:claude speckit:agy`.
3. Harness errors found: the request in the first stage asked for the whole delivery, so SDD Lite with Haiku ran everything inside `spec` and approved its own spec; Antigravity reports cumulative tokens in its result event.
4. Fixed both: the delivery sentence moved to the project context, each prompt says to run only its step, and Antigravity tokens are added up from the steps.
5. `python3 run.py new-application r1 sdd-lite:claude speckit:agy` (2 of the 3 authorized reruns).
6. Third harness error: the SDD Lite script had no `plan` stage. The spec left out `## Tasks`, as the skill requires for dependent tasks, so `code` and `review` correctly did nothing. The script now runs `plan` when the spec lists no tasks.
7. Checked without a model: the tests Spec Kit's agent wrote fail and do not exit, also outside the harness, so that cut is a result.
8. `python3 run.py new-application r2 sdd-lite:claude openspec:agy` (last authorized rerun, and first OpenSpec run).
9. `python3 run.py new-application r3 sdd-lite:agy speckit:claude openspec:claude`.
10. Fourth harness error: `plan.md` needs its own approval (`commands/plan.md`, step 4) and the script did not give it, so SDD Lite with Antigravity stopped at `code`. The script now approves the plan.
11. Codex cells scheduled after the limit resets (label `r4`), after a new minimal call.
12. Extra rerun authorized by the user: `python3 run.py new-application r5 sdd-lite:agy`.

**Invalid for the comparison (user, 2026-12-28):** the runs above kept one session across commands, against the SDD Lite README's advice to use a clean context for each command. The script now starts a clean session per command; no run has been made that way.

**Rerun authorized by the user, 2026-12-28:** all 27 runs again with a clean session per command, plus up to 3 reruns per POC for harness errors (label `clean`).

## Results

Clean-session series, 9 of 9 runs, no rerun used. Full comparison in [the report](../../../../benchmarks/reports/2026-12-28.md).

| Scenario | CLI | Flow | Seconds | Tests | Tokens (M) | New tokens (k) | Code committed | Cut |
|---|---|---|---|---|---|---|---|---|
| new-application | claude | openspec | 305 | 10/10 | 2.7 | 206 | no | no |
| new-application | claude | sdd-lite | 475 | 10/10 | 4.15 | 374 | yes | no |
| new-application | claude | speckit | 496 | 10/10 | 3.8 | 343 | no | no |
| new-application | codex | openspec | 255 | 5/10 | 0.69 | 67 | no | no |
| new-application | codex | sdd-lite | 214 | 0/10 | 0.69 | 89 | no | no |
| new-application | codex | speckit | 525 | 10/10 | 1.34 | 110 | no | no |
| new-application | agy | openspec | 600 | 10/10 | 0.94 | 150 | no | yes |
| new-application | agy | sdd-lite | 402 | 10/10 | 2.55 | 315 | yes | no |
| new-application | agy | speckit | 600 | 10/10 | 1.26 | 263 | no | yes |

## Learning

SDD Lite spent more tokens than both on the new application; its time was not clearly different from theirs.

## User decision and date

Results accepted by Paulo Bezerra, 2026-12-28 ("sim, aceito os resultados").

## Consequences

The gaps found are items in [benchmark-gaps](../../../backlog/benchmark-gaps.md).

## Spec impact

AC-02, AC-04, AC-05.

## Code location and runs history

- **POC branch:** none; by the exception in the spec, scripts and reports go to `benchmarks/`.

| Run | Date | Commit | Change from previous run | Result summary |
|---|---|---|---|---|
| first, sdd-lite:claude | 2026-12-28 | 6d9fa11 (skill) | first run | 470 s, 5 of 10 hidden tests; redirects point to `localhost`; spec self-approved |
| first, speckit:agy | 2026-12-28 | v1.5.1 | first run | cut at 600 s in `implement`, waiting on `npm test`; 10 of 10 hidden tests; nothing committed |
| r1, sdd-lite:claude | 2026-12-28 | 6d9fa11 (skill) | prompt per step | discarded: no `plan` stage in the script, so no code |
| r1, speckit:agy | 2026-12-28 | v1.5.1 | prompt per step, token count | cut at 600 s in `implement`, own end-to-end test hangs; 10 of 10 hidden tests; nothing committed |
| r2, sdd-lite:claude | 2026-12-28 | 6d9fa11 (skill) | `plan` stage when the spec lists no tasks | 321 s, 5 of 10; redirects point to `localhost`; review passed it; `review.md` not committed |
| r2, openspec:agy | 2026-12-28 | 2.4.2 | first run | 304 s, 10 of 10; nothing committed |
| r3, sdd-lite:agy | 2026-12-28 | 6d9fa11 (skill) | first run | discarded: plan not approved by the script, so no code |
| r3, speckit:claude | 2026-12-28 | v1.5.1 | first run | 354 s, 5 of 10; redirects point to `localhost`; committed |
| r3, openspec:claude | 2026-12-28 | 2.4.2 | first run | 434 s, 10 of 10; archive left uncommitted |
