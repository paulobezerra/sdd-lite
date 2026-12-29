# POC-NN — <slug>

**Spec:** NNN-name · **Status:** proposed | authorized | declined | concluded · **Date:** YYYY-MM-DD

<Follow the SDLC Lite POC policy (`guidelines/poc.md`). Transitions: `proposed` → `authorized` → `concluded`, or `proposed` → `declined`. Keep all section headings, header keys, `Status` values, and structural markers (`POC-NN`, `AC-XX`, etc.) fixed in English; write prose in the project's configured artifact language. Never write secret values or user data here.>

## Question and decision driver

<the single question to answer — spec viability, external/credential/cost doubt, or distinguishing alternatives — and the Spec decision it feeds>

## Cost-benefit analysis and go/no-go

- **Estimated cost:** <agent time and steps, paid services, infrastructure or licences, setup effort, risk>
- **Value:** <what the answer changes in the Spec, cost and reversibility of choosing wrong, criteria that depend on it>
- **Cheaper alternatives:** <deeper analysis or sources, reduced POC, or deciding now on a stated assumption with a reversible design>
- **Recommendation:** <justified or not; say explicitly when too costly for its value>
- **User go/no-go (name, date):** <run as proposed | reduced version | decide without the POC; if declined, the alternative chosen and the assumption or risk accepted>

## Context

<what analysis (and any quick verification) covered, the data it could not obtain, and why external access, credentials, cost, or spec viability requires a POC; link `spec.md`>

## Hypotheses

- **<Viability hypothesis or Option A — name>:** <falsifiable hypothesis>
- **<Option B — name (if comparing alternatives)>:** <falsifiable hypothesis>

## Method

<the cheapest experiment that produces the missing data and nothing else>

## Measures and success criteria (fixed before running)

<measure and threshold per hypothesis; never change after seeing results>

## Budget and actual cost

- **Authorized budget:** <time, steps, or cost>
- **Actual cost:** <per run>

## Environment and safety

<environment, isolation, data used (no real user data), authorized credentials by reference only (environment variable name or existing secret store; references/names only, never secret values), destructive or external effects (none)>

## Execution log

<every command run, in order, per run>

## Results

<raw evidence per run, measured against the criteria>

## Learning

<what was learned; no decision here>

## User decision and date

<the user's decision on the result, with date; the agent never decides>

## Consequences

<what becomes easier or harder>

## Spec impact

<acceptance criteria IDs (AC-XX) or `spec.md` sections changed by the decision>

## Code location and runs history

- **POC branch:** `poc/NNN-POC-NN-slug` (local only; never pushed or merged; not an input to Plan or Code)

| Run | Date | Commit | Change from previous run | Result summary |
|---|---|---|---|---|
| 1 | YYYY-MM-DD | <hash> | initial | <summary> |

<A rerun appends a new row and a new run section to Execution log and Results; keep earlier runs. If the branch is deleted on the user's request, state it and keep the last commit hash.>
