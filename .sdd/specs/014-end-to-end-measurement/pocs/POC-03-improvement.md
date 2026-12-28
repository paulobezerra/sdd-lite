# POC-03 — improvement

**Spec:** 014-end-to-end-measurement · **Status:** concluded · **Date:** 2026-12-28

## Question and decision driver

Where does SDD Lite fall short when delivering an improvement in an existing web application?

## Cost-benefit analysis and go/no-go

- **Estimated cost:** 9 runs; subscription quota, estimated from POC-01 and POC-02.
- **Value:** Covers the flow where the request leaves more open and the process costs the most.
- **Cheaper alternatives:** published comparisons; none of those read includes SDD Lite.
- **Recommendation:** justified.
- **User go/no-go (name, date):** go, Paulo Bezerra, 2026-12-28 ("rode a POC-02 e a POC-03 também")

## Context

The same application and commit as POC-02, with the added feature and without the defect. See [spec.md](../spec.md).

## Hypotheses

- **Viability:** the nine runs finish unattended, within 10 minutes each, and leave per-stage numbers that point to where SDD Lite spends more or delivers less.

## Method

One improvement with fixed requirements, the same for all, written into this record before running; hidden tests check those requirements and what already worked. Each run aims at 5 minutes and is cut at 10.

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

Hidden tests fail before the improvement and pass on a correct one; 9 of 9 runs recorded.

## Budget and actual cost

- **Authorized budget:** 9 runs, plus 3 reruns for harness errors, on subscription quota
- **Actual cost:** subscription quota only, no extra charge seen; tokens per run in Results

## Environment and safety

One throwaway container per run, only that CLI's saved login, no real project or user data, generated code outside the repository.

## Execution log

2026-12-28:

1. `python3 run.py improvement first sdd-lite:claude speckit:claude openspec:claude`.

**Invalid for the comparison (user, 2026-12-28):** the runs above kept one session across commands, against the SDD Lite README's advice to use a clean context for each command. The script now starts a clean session per command; no run has been made that way.

**Rerun authorized by the user, 2026-12-28:** all 27 runs again with a clean session per command, plus up to 3 reruns per POC for harness errors (label `clean`).

- `python3 run.py improvement clean` with the Claude and Antigravity cells.

## Results

Clean-session series, 9 of 9 runs, no rerun used. Full comparison in [the report](../../../../benchmarks/reports/2026-12-28.md).

| Scenario | CLI | Flow | Seconds | Tests | Tokens (M) | New tokens (k) | Code committed | Cut |
|---|---|---|---|---|---|---|---|---|
| improvement | claude | openspec | 224 | 12/12 | 1.92 | 144 | no | no |
| improvement | claude | sdd-lite | 272 | 12/12 | 2.9 | 291 | yes | no |
| improvement | claude | speckit | 290 | 12/12 | 2.57 | 251 | no | no |
| improvement | codex | openspec | 207 | 12/12 | 0.96 | 65 | no | no |
| improvement | codex | sdd-lite | 475 | 12/12 | 1.89 | 143 | yes | no |
| improvement | codex | speckit | 366 | 12/12 | 0.83 | 95 | no | no |
| improvement | agy | openspec | 160 | 12/12 | 1.06 | 176 | no | no |
| improvement | agy | sdd-lite | 212 | 12/12 | 1.68 | 252 | yes | no |
| improvement | agy | speckit | 200 | 12/12 | 0.99 | 256 | no | no |

## Learning

All runs passed the hidden tests; SDD Lite spent the most tokens with Claude Haiku and Codex Luna and committed the code, which neither competitor did.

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
