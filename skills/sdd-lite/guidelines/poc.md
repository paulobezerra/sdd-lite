# POC policy

A proof of concept (POC) is a last resort for Spec or Refine to answer one question analysis cannot, so the user can make the relevant decision. The user authorizes and decides every POC; Bug never uses POCs (needing one fails triage criterion 3).

## Analysis first and authorization

- Always analyze repo code, tests, docs, and authoritative sources first. Propose a POC only when analysis cannot obtain the data needed to compare Spec options (record what was analyzed, missing data, and why in the decision brief). Never run a POC for convenience or beyond the decision under analysis.
- Before running, define the question, a falsifiable hypothesis per option, pre-set measures/success criteria, the cheapest experiment + budget (time/steps/cost), and a **cost-benefit analysis** (estimated cost/risk, decision value/reversibility, cheaper alternatives, and recommendation—explicitly stating if too costly).
- The user decides (run as proposed, reduced, or decide without POC); never run without authorization or exceed budget. Record declined POCs (`Status: declined`) with the analysis, chosen alternative, and accepted assumption/risk.

## Execution, preservation, and cleanup

- **Trivial & isolated:** Write the smallest throwaway experiment (no production structure, tests, or polish; never scaffold or anticipate Plan/Code). Run on local `poc/NNN-POC-NN-slug` from the spec branch for Spec, or the freshly fetched declared integration branch for Refine, in a separate worktree (or plain checkout if worktrees are unavailable and tree is clean)—never modify the source branch.
- **Safety:** No real user data, secret values, destructive ops, or unauthorized external effects; use only user-provided credentials for the POC; record every command; stop at budget.
- **Deciding & preservation:** Present raw evidence against pre-set criteria (never move criteria after results); the user decides. Commit code/scripts/raw outputs (no secrets/user data) locally on the POC branch (one commit per run; never push or merge; reruns append to the same record on the same branch). **POC code is never an input to Plan or Code** (never copied, adapted, cherry-picked, merged, or referenced)—only recorded learning and user decisions enter Spec.
- **Cleanup & records:** Remove the temporary worktree after each run while keeping the branch (delete the branch only on explicit user request, noting the deletion and last commit hash). Write a Spec record to `.sdd-lite/specs/NNN-name/pocs/POC-NN-slug.md` and list it in Spec’s "Proofs of concept" (missing record, go/no-go, or result decision blocks Spec approval). For Refine, resolve the configured backlog path and its symlink target inside the project and write `pocs/POC-NN-slug.md` beside that target: `.sdd-lite/pocs/` for the default backlog or the custom target parent’s `pocs/` otherwise. Link it from the relevant decision context; a missing decision keeps the item pending. Use [the POC template](../templates/poc.md) for both.

*Sources:* XP spikes (C2/Shore), SAFe exploration enablers, Test & Learning Cards (Strategyzer), ADRs (Fowler/Nygard), and prototype-vs-tracer separation (Hunt & Thomas), adapted for AI agents with pre-set criteria, budgets, reproducibility, and secret isolation.
