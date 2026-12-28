# POC-04 — lean-texts

**Spec:** 014-end-to-end-measurement · **Status:** concluded · **Date:** 2026-12-28

## Question and decision driver

How much does SDD Lite spend with shorter texts and without the approval and review steps, and does it deliver as well?

## Cost-benefit analysis and go/no-go

- **Estimated cost:** 9 runs, SDD Lite only; subscription quota, about a third of one series.
- **Value:** decides what goes into the `benchmark-gaps` items.
- **Cheaper alternatives:** subtraction from the existing logs covers the removed steps, not the shorter texts.
- **Recommendation:** justified.
- **User go/no-go (name, date):** go, Paulo Bezerra, 2026-12-28 ("vamos prosseguir então com alteração dos textos do sdd lite e rodar novamente os cenarios apenas pra ele")

## Context

The 014 series found more tokens in SDD Lite, with `code` the largest share and, inside it, the execution record.

## Hypotheses

- **Viability:** with the lean texts, total tokens fall and hidden tests pass at least as often.

## Method

A copy of the skill at `6d9fa11` with the files of `benchmarks/variants/lean/` on top: short `SKILL.md` and workflow; `spec` always lists tasks; `code` approves what it is asked to implement, checks the request at the end, keeps test-first without recording the failing run, and writes `execution.md` once. The flow is `init`, `spec` or `bug`, `code`. `sdd.py` and the installed skill are unchanged.

## Measures and success criteria (fixed before running)

Against the clean-session SDD Lite series, paired by scenario and CLI: total and new tokens, seconds, hidden tests, code committed. Success: lower total tokens and no fewer runs passing all hidden tests (8 of 9 before).

## Budget and actual cost

- **Authorized budget:** 9 runs, plus 3 reruns for harness errors
- **Actual cost:** 9 runs and 4 reruns (2 after correcting the variant texts, 2 after the provisional `init` fix)

## Environment and safety

As in POC-01 to POC-03.

## Execution log

2026-12-28: `python3 run.py improvement lean sdd-lite:claude sdd-lite:agy sdd-lite:codex --variant lean`.
Then the same three cells on `new-application` and `planted-defect`. No script error in the first batch; no rerun used.
The two missing instructions were added to the variant and `planted-defect` was run again for claude and codex (label `lean2`), by the user's go ("pode corrigir e rodar o defeito de novo com Haiku e Codex").

## Results

Lean variant against the clean SDD Lite series (in parentheses). Tokens include cache.

| Scenario | CLI | Seconds | Tokens (M) | Hidden tests | Note |
|---|---|---|---|---|---|
| new-application | claude | 367 (475) | 4.38 (4.15) | 10/10 (10/10) | pages built as plain HTML strings, not React; recorded as D-02 and marked SUCCESS |
| new-application | agy | 223 (402) | 1.19 (2.55) | 10/10 (10/10) | `tsconfig.json` left uncommitted |
| new-application | codex | 369 (214) | 1.07 (0.69) | 5/10 (0/10) | marked SUCCESS; the baseline delivered no code |
| planted-defect | claude | 84 (175) | 0.67 (2.40) | 6/7 (7/7) | no code: approval refused, `Open decisions` had text after `None` |
| planted-defect | agy | 140 (178) | 0.74 (1.39) | 7/7 (7/7) | |
| planted-defect | codex | 113 (189) | 0.30 (0.98) | 6/7 (7/7) | no code: `code all` found nothing to implement |
| improvement | claude | 162 (272) | 1.62 (2.90) | 12/12 (12/12) | |
| improvement | agy | 172 (212) | 0.88 (1.68) | 12/12 (12/12) | |
| improvement | codex | 174 (475) | 0.42 (1.89) | 7/12 (12/12) | no code: `init` files committed on local `main` only |

The two `planted-defect` failures come from the lean texts: `bug.md` no longer asked for exactly `None`, and `code.md` no longer said how to find the item for `code all` without a target.

Mean paired ratio over the 5 pairs where both series delivered code (new-application claude and agy, planted-defect agy, improvement claude and agy), with 95% interval:

| Lean SDD Lite against | Total tokens | New tokens | Seconds |
|---|---|---|---|
| SDD Lite before | 0.60 [0.40-0.89] | 0.59 [0.52-0.67] | 0.69 [0.56-0.87] |
| Spec Kit | 0.87 [0.66-1.14] | 0.65 [0.59-0.72] | 0.63 [0.42-0.96] |
| OpenSpec | 1.02 [0.68-1.52] | 1.02 [0.85-1.22] | 0.82 [0.45-1.51] |

Rerun of the two invalid cells with the corrected texts (`lean2`): claude 124 s, 1.10 M, 7/7, against 175 s, 2.40 M, 7/7 before; codex 164 s, 6/7, no code, because its `init` committed on local `main` only and the bug branch lacked the files (item `new-branch-loses-init-files`). The paired ratios above do not include the rerun.

With a provisional fix of the `init` bug in the variant only (`benchmarks/variants/lean.patch`, 100 unit tests pass), the two blocked Codex cells ran again (`lean3`): improvement 263 s, 0.65 M, 12/12 (before 475 s, 1.89 M, 12/12); planted-defect 200 s, 0.56 M, 7/7 (before 189 s, 0.98 M, 7/7).

Success criterion not met: all hidden tests passed in 5 of 9 runs, against 8 of 9 before.

## Learning

Shorter texts and the shorter flow lower tokens and time where code was delivered. The cut removed two instructions the flow needs, and the final check in `code` did not stop a wrong technology or failing behavior.

## User decision and date

Results accepted by Paulo Bezerra, 2026-12-28 ("sim, aceito os resultados").

## Consequences

The gaps found are items in [benchmark-gaps](../../../backlog/benchmark-gaps.md). Review stays in SDD Lite, by the user's decision.

## Spec impact

AC-04, AC-05.

## Code location and runs history

- **POC branch:** none; by the exception in the spec, the variant and reports go to `benchmarks/`.

| Run | Date | Commit | Change from previous run | Result summary |
|---|---|---|---|---|
| 1 | 2026-12-28 | 6d9fa11 + `benchmarks/variants/lean` | first run | 5 of 9 passed all hidden tests; 2 invalid by the lean texts |
| 2 | 2026-12-28 | 6d9fa11 + corrected variant | `Open decisions` exactly `None`; how to find the item | claude 7/7; codex blocked by the `init` bug |
| 3 | 2026-12-28 | 6d9fa11 + variant + `lean.patch` | provisional fix of the `init` bug | codex improvement 12/12, planted-defect 7/7 |
