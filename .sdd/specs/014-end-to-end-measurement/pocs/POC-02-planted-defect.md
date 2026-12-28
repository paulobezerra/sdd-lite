# POC-02 — planted-defect

**Spec:** 014-end-to-end-measurement · **Status:** concluded · **Date:** 2026-12-28

## Question and decision driver

Where does SDD Lite fall short when fixing a defect in an existing web application?

## Cost-benefit analysis and go/no-go

- **Estimated cost:** setup of the example, then 9 runs; subscription quota, estimated from POC-01.
- **Value:** Shows the cost of each flow on existing code, where most daily work happens.
- **Cheaper alternatives:** published comparisons; none of those read includes SDD Lite.
- **Recommendation:** justified.
- **User go/no-go (name, date):** go, Paulo Bezerra, 2026-12-28 ("rode a POC-02 e a POC-03 também")

## Context

The dashboard example of `vercel/next-learn` (MIT): Next.js with database and login. That it runs locally with the database in Docker is not yet proven. See [spec.md](../spec.md).

## Hypotheses

- **Viability:** the nine runs finish unattended, within 10 minutes each, and leave per-stage numbers that point to where SDD Lite spends more or delivers less.

## Method

Pin the commit and prove the application runs locally; if it does not, stop and report. Add a small feature of our own to the dashboard, with its tests passing, so that the code holding the defect is in no model's training data. Plant in it one business-rule defect that keeps the build and the existing tests passing. The request is a user's complaint with the symptom only, and a hidden test judges it. Each run aims at 5 minutes and is cut at 10.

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

The hidden test fails with the defect and passes without it; 9 of 9 runs recorded.

## Budget and actual cost

- **Authorized budget:** 9 runs, plus 3 reruns for harness errors, on subscription quota
- **Actual cost:** subscription quota only, no extra charge seen; tokens per run in Results

## Environment and safety

One throwaway container per run, only that CLI's saved login, no real project or user data, generated code outside the repository.

## Execution log

2026-12-28:

1. `python3 run.py planted-defect first sdd-lite:claude speckit:claude openspec:claude`.
2. Harness error: the SDD Lite script used `spec`; the skill's triage rightly recommended `bug` for a pinpoint defect and stopped, so no code was written. The script now runs `init`, `bug`, approval, `code`, `review`.
3. `python3 run.py planted-defect r1 sdd-lite:claude` (1 of 3 reruns).
4. `python3 run.py planted-defect gemini sdd-lite:agy speckit:agy openspec:agy`.

**Invalid for the comparison (user, 2026-12-28):** the runs above kept one session across commands, against the SDD Lite README's advice to use a clean context for each command. The script now starts a clean session per command; no run has been made that way.

**Rerun authorized by the user, 2026-12-28:** all 27 runs again with a clean session per command, plus up to 3 reruns per POC for harness errors (label `clean`).

## Results

Clean-session series, 9 of 9 runs, no rerun used. Full comparison in [the report](../../../../benchmarks/reports/2026-12-28.md).

| Scenario | CLI | Flow | Seconds | Tests | Tokens (M) | New tokens (k) | Code committed | Cut |
|---|---|---|---|---|---|---|---|---|
| planted-defect | claude | openspec | 109 | 7/7 | 1.47 | 119 | no | no |
| planted-defect | claude | sdd-lite | 175 | 7/7 | 2.4 | 230 | yes | no |
| planted-defect | claude | speckit | 187 | 7/7 | 1.3 | 201 | no | no |
| planted-defect | codex | openspec | 167 | 7/7 | 0.74 | 56 | yes | no |
| planted-defect | codex | sdd-lite | 189 | 7/7 | 0.98 | 102 | yes | no |
| planted-defect | codex | speckit | 270 | 7/7 | 0.71 | 75 | no | no |
| planted-defect | agy | openspec | 128 | 7/7 | 0.96 | 166 | yes | no |
| planted-defect | agy | sdd-lite | 178 | 7/7 | 1.39 | 230 | yes | no |
| planted-defect | agy | speckit | 182 | 7/7 | 0.92 | 214 | no | no |

## Learning

All runs passed the hidden tests; SDD Lite spent the most tokens with every CLI.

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
