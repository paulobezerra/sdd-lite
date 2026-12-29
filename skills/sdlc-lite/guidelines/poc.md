# POC policy

A proof of concept (POC) is Spec's second investigation level (after analysis and local quick verification). It answers one question that analysis and quick verification cannot — because verification requires external access, credentials, or cost, or determines whether the spec is viable (including comparing alternatives when `Alternatives` is triggered). When in doubt between quick verification and POC, treat it as a POC. The user authorizes and decides every POC; the agent never does. The Bug flow does not use POCs: needing one fails bug triage and redirects to `$sdlc-lite spec`.

## Analysis first

- Analysis (reading repository code, tests, project documents, and authoritative sources) and safe local quick verification always come first and are never skipped in favour of a POC.
- Propose a POC only when analysis and quick verification cannot settle the doubt: external access, credentials, or cost are required, or the result determines spec viability or distinguishes alternatives in the Spec.
- Before proposing a POC, record in `spec.md` under `Open items` what was analysed, which data is missing, and why analysis and quick verification cannot obtain it.
- Never propose a POC for convenience, to save analysis effort, or to explore beyond the Spec's need. A doubt that analysis or local quick verification can settle produces no POC.

## Before running

- Formulate the question and a falsifiable hypothesis (one per option when comparing alternatives, or a viability hypothesis when validating a single approach).
- Define the measure and the success criteria **before** execution.
- Propose the cheapest experiment that can answer the question, with a budget in time, steps, or cost.
- Run a **cost-benefit analysis** and present it to the user before anything runs:
  - **Estimated cost:** agent time and steps, paid services, infrastructure or licences, setup effort, and any risk the experiment carries.
  - **Value:** what the answer changes in the Spec, the cost and reversibility of choosing wrong without it, and how many criteria or requirements depend on it.
  - **Cheaper alternatives:** deeper analysis or authoritative sources, a reduced POC answering only the decisive part, or deciding now on a stated assumption with a design that keeps the choice reversible.
  - **Recommendation:** whether the POC is justified, saying explicitly when it is too costly for its value.
- The user decides: run as proposed, run a reduced version, or decide without the POC. Never run a POC the user has not authorized, and obtain explicit renewed user authorization before exceeding the authorized budget.
- A declined POC is still recorded (`Status: declined`) with the analysis, the alternative chosen, and the assumption or risk the user accepted, so the Spec shows how the doubt was closed.

## Running

- **Trivial by design:** run the smallest experiment that produces the missing data and nothing else, with throwaway quality (no production structure, tests, or polish).
- Never implement, scaffold, or anticipate any part of the delivery, Plan tasks, or Code work.
- Work on an isolated local branch `poc/NNN-POC-NN-slug`, created from the feature branch and checked out in a separate worktree outside the feature's working tree. When the agent cannot use worktrees and the feature tree is clean, use a plain checkout instead. The feature branch is never modified.
- Use no real user data or secret values.
- No destructive operations or unauthorized external effects.
- Use only credentials the user explicitly authorizes for the POC, supplied by reference only (an environment variable name or an existing secret store). Keep raw secret values out of agent context, prompts, recorded commands, and artifacts.
- Record every command so the result can be reproduced.
- Stop at the budget and report what was learned.

## Deciding

Present the raw evidence measured against the pre-set criteria, the options or viability outcome, and their consequences. The user decides. The agent never decides and never moves criteria after seeing results.

## Preservation

- Commit the POC code, its scripts, and raw outputs (without secrets or user data) locally on the POC branch, one commit per run. Never push the branch and never merge it into the feature branch.
- The record names the branch and the commit of each run.
- A rerun with a change proposed by the user checks out the same branch, commits a new run, and appends a new run section to the same record, keeping earlier runs.
- POC code is never an input to Plan or Code: it is not copied, adapted, cherry-picked, merged, or referenced as a starting point. Only the recorded learning and the user's decision flow into the Spec; Code implements from the approved contract alone.
- **Purpose:** the branch exists only for reruns and traceability of the evidence. It follows the prototype side of the prototype-versus-tracer distinction ([Hunt and Thomas](https://www.artima.com/articles/tracer-bullets-and-prototypes)): prototype code answers a question and is not grown into the system; code meant to stay is written in Code under the approved contract. Keeping the branch preserves learning, not a starting point for delivery.

## Cleanup

Remove the temporary worktree after each run; keep the branch. Delete a POC branch only on the user's explicit request; the record then states it was deleted and keeps its last commit hash.

## Records

Create each record with `python3 <skill-dir>/scripts/sdlc.py new poc <target> <slug> --apply` (it writes `.sdlc/specs/NNN-name/pocs/POC-NN-slug.md`; shape: [POC template](../templates/poc.md)), fill it, and run `python3 <skill-dir>/scripts/sdlc.py check <record>`. Parts that only exist once the POC runs or is decided may keep their markers until the `Status` requires them. While a POC is proposed, authorized, or undecided, list it in `spec.md`'s `Open items` section with its question, status, user decision, and link. A POC without a record, without the user's go/no-go, or (when run) without the user's decision on its result blocks Spec approval. Once resolved (concluded or declined with the user's decision), move its link and outcome to `Impacts and verifications` and remove it from `Open items`.

## Sources

The policy draws on:

- the XP spike ([C2 wiki](https://c2.com/xp/SpikeSolution.html), [James Shore](https://www.jamesshore.com/v2/books/aoad1/spike_solutions)): the simplest program that answers a question, never promoted into production;
- SAFe exploration enablers ([SAFe Spikes](https://scaledagileframework.com/spikes/)): a timebox, an explicit question, acceptance criteria, and an output that is a decision, a prototype, or metrics;
- Test and Learning Cards ([Strategyzer](https://www.strategyzer.com/library/validate-your-ideas-with-the-test-card)): hypothesis, measure, and success criteria fixed before testing;
- ADR context, decision, and consequences ([Fowler / Nygard](https://www.martinfowler.com/bliki/ArchitectureDecisionRecord.html));
- the rule that prototype code does not become delivery code ([Hunt and Thomas](https://www.artima.com/articles/tracer-bullets-and-prototypes)).

AI-agent adaptations: a step and time budget agreed with the user, criteria fixed before execution so the agent cannot rationalize results afterwards, recorded commands for reproducibility, a sandbox, and no secrets.
