# POC-05 — blind-review

**Spec:** 014-end-to-end-measurement · **Status:** concluded · **Date:** 2026-12-28

## Question and decision driver

Judged by the same criteria, does what SDD Lite `code` delivers have more defects than what Spec Kit `implement` and OpenSpec `apply` deliver?

## Cost-benefit analysis and go/no-go

- **Estimated cost:** 27 reviews by Claude Sonnet, subscription quota; no code is generated again.
- **Value:** says whether `code` has to change for effectiveness.
- **Cheaper alternatives:** the hidden tests, which cover only the main paths.
- **Recommendation:** justified.
- **User go/no-go (name, date):** go, Paulo Bezerra, 2026-12-28 ("sim, pode rodar as 27 revisões")

## Context

The hidden tests rank the three close. Only SDD Lite has a review step, so its findings have no counterpart.

## Hypotheses

- **Viability:** SDD Lite deliveries have at least as many reproduced critical or major defects as the others.

## Method

`benchmarks/review.py clean`: each delivery of the clean series is rebuilt as the starting code plus the change, uncommitted, without framework folders, history, or requirement and task IDs, in a fixed shuffled order. One reviewer, one prompt, one container per delivery. A delivery with no change is not reviewed and counts as not delivered.

## Measures and success criteria (fixed before running)

Per framework: critical and major defects per delivered change, counted only after being reproduced or confirmed in the code; deliveries with none; deliveries not delivered. Minor findings are reported as given. A framework is more effective when it has fewer confirmed critical and major defects over the pairs of scenario and CLI where all three delivered.

## Budget and actual cost

- **Authorized budget:** 27 reviews
- **Actual cost:** 26 reviews kept (one delivery had no code); the planted-defect reviews were started once with a wrong starting code and discarded

## Environment and safety

As in POC-01 to POC-03; the reviewer reaches only the Claude service.

## Execution log

2026-12-28: `python3 review.py clean`. The first run used the healthy code as the planted-defect start (`runs/<scenario>/pristine` is the judge's correct version); it was stopped, those reviews discarded, and `review.py` fixed to use the start each run got.
The serious findings were all in `new-application`. They were confirmed with `docker/probe.py` and `scenarios/new-application/probes.cjs`, which apply the same checks to all eight deliveries. Applying every check to every delivery was added after seeing the findings.

## Results

No critical or major finding in `planted-defect` or `improvement`, for any framework. All 16 critical and major findings, in `new-application`, were confirmed. Minor findings were not verified.

| Over the 8 pairs where all three delivered | SDD Lite | Spec Kit | OpenSpec |
|---|---|---|---|
| Confirmed critical and major findings | 5 | 5 | 2 |
| Deliveries with none | 6 of 8 | 6 of 8 | 7 of 8 |
| Failed uniform checks on the link shortener (claude and agy) | 7 | 7 | 6 |

Outside those pairs (`new-application`, codex): SDD Lite delivered no code, Spec Kit had no serious finding, OpenSpec had 4. All deliveries, checks failed per framework and CLI: SDD Lite claude 5, agy 2; Spec Kit claude 4, agy 3, codex 2; OpenSpec claude 3, agy 3, codex 8 (of 13). All eight count a HEAD request as a click.

## Learning

By the fixed measure, OpenSpec delivered with fewer serious defects and SDD Lite tied with Spec Kit. The sample is small and every serious defect comes from one scenario, so the difference is weak. The same reviewer did not look for the same things in every delivery.

## User decision and date

Result accepted by Paulo Bezerra, 2026-12-28 ("sim, aceito o resultado").

## Consequences

Recorded in [benchmark-gaps](../../../backlog/benchmark-gaps.md), items `improve-code-stage` and `final-check-misses-breaks`.

## Spec impact

AC-04.

## Code location and runs history

- **POC branch:** none; by the exception in the spec, scripts go to `benchmarks/`.

| Run | Date | Commit | Change from previous run | Result summary |
|---|---|---|---|---|
| 1 | 2026-12-28 | working tree | first run, after the starting-code fix | confirmed serious findings: SDD Lite 5, Spec Kit 5, OpenSpec 2 |
