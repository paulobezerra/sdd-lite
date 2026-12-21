# POC-NN — <slug>

**Feature:** NNN-name · **Status:** proposed | authorized | declined | concluded · **Date:** YYYY-MM-DD

<Follow the SDD Lite POC policy (`guidelines/poc.md`). Never write secret values or user data here.>

## Question and decision driver

<the single question to answer and the Spec decision it feeds>

## Cost-benefit analysis and go/no-go

- **Estimated cost:** <agent time and steps, paid services, infrastructure or licences, setup effort, risk>
- **Value:** <what the answer changes in the Spec, cost and reversibility of choosing wrong, requirements that depend on it>
- **Cheaper alternatives:** <deeper analysis or sources, reduced POC, or deciding now on a stated assumption with a reversible design>
- **Recommendation:** <justified or not; say explicitly when too costly for its value>
- **User go/no-go (name, date):** <run as proposed | reduced version | decide without the POC; if declined, the alternative chosen and the assumption or risk accepted>

## Context

<what analysis covered and the data it could not obtain; link the decision brief>

## Options and hypotheses

- **Option A — <name>:** <falsifiable hypothesis>
- **Option B — <name>:** <falsifiable hypothesis>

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

<requirement IDs or sections changed by the decision>

## Code location and runs history

- **POC branch:** `poc/NNN-POC-NN-slug` (local only; never pushed or merged; not an input to Plan or Code)

| Run | Date | Commit | Change from previous run | Result summary |
|---|---|---|---|---|
| 1 | YYYY-MM-DD | <hash> | initial | <summary> |

<A rerun appends a new row and a new run section to Execution log and Results; keep earlier runs. If the branch is deleted on the user's request, state it and keep the last commit hash.>
