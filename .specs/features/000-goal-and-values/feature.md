# FEATURE — Project goal and four values in README, docs page, and skill entry point

**ID:** 000-goal-and-values · **Status:** approved · **Date:** 2026-12-21

**Branch:** `feature/000-goal-and-values`

## Business need

Today, the definition of what "lite" means for SDD Lite, its four core values with market-relative targets, and the decision rule governing trade-offs exist only in the improvement backlog and ad-hoc prompts. Maintainers and agents working on the repository do not see this framing in the README or the skill entry point, so every design and execution decision depends on remembering or re-pasting the prompt.

## Desired outcome

- The repository README opens with SDD Lite's goal, followed immediately by its four values (each with its market-relative target) and the decision rule:
  - **Goal:** Being lite means delivering at the same level as other market players (Spec Kit, OpenSpec, Kiro) while eliminating their bureaucracy.
  - **Values:**
    - **Economical:** more economical than other players (lower total token spend per delivered feature).
    - **Agile:** more agile than other players (fewer steps, approvals, and user interactions to delivery).
    - **Efficient:** same level as other players (nothing mechanical decided or performed by hand by the agent; no rework).
    - **Effective:** same level as other players (right, safe, reviewed, and documented delivery).
  - **Decision rule:** bureaucracy cuts that drop efficiency or effectiveness below market level do not enter; controls that only add a step without improving efficiency or effectiveness come out.
- The skill entry point presents the exact same goal, values, and decision rule using the same formulation, kept concise as a criterion the agent applies at every stage.
- The public documentation page (`docs/index.html`) mirrors the same goal, four values with targets, and decision rule from the README using the same formulation.
- Existing statements in the README, the skill entry point, or `docs/index.html` that contradict this goal or these values are not modified in this feature; instead, they are identified and recorded as open points in `review.md` (`.specs/features/000-goal-and-values/review.md`), each linked to the improvement backlog item that will address it.

## Boundaries and context

- **Source:** Improvement backlog item `000` in [sdd-lite-backlog-de-melhorias.md](../../../sdd-lite-backlog-de-melhorias.md).
- **Included:** Framing the README opening and the skill entry point around the project goal, four values with targets, and decision rule using one shared formulation; mirroring that same information from the README into `docs/index.html`; documenting existing contradictions found in those files as open points in `review.md`, each linked to the corresponding backlog item.
- **Out of scope:** Changing any workflow, command, stage gate, or artifact template; fixing existing contradictions in the README, skill entry point, or `docs/index.html` (deferred to subsequent backlog items `001`–`013`).
- **Product constraints:** Keep a single formulation across all three files; keep the skill entry point concise so it does not add unnecessary reading overhead; keep the skill project-agnostic and multi-agent compatible.

## Success signals

- A reader opening the README or the public docs page (`docs/index.html`) immediately sees the goal, the four values with their market-relative targets, and the decision rule before installation and command details.
- An agent loading the skill entry point receives the same goal, four values, and decision rule in a concise form framed as a criterion to apply at every stage.
- No workflow, command, or template behavior changes in this feature.
- Every statement in the README, skill entry point, or `docs/index.html` that currently contradicts the goal or values is listed as an open point in `review.md`, each linked to the improvement backlog item that will address it.
