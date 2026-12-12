# SPEC — Refine command

**ID:** 008-refine-command · **Status:** approved · **Date:** 2026-12-12

## Baseline and technical decision

The backlog command creates ordered entries. Manual Feature and Spec can settle decisions later, which is too late for unattended delivery. The [prior experiments](../../backlog.md#what-was-already-tried-2026-12-12) established that Codex, Claude Code and Antigravity work with subscription logins that survive container recreation.

2026-12-12 — Add a Markdown command that adapts the existing [Dockerfile](../../../.autopilot/Dockerfile), [Compose setup](../../../.autopilot/compose.yml) and [CLI probes](../../../.autopilot/prototype/) to the consuming project. Put the short recipe in the installed command so it works outside this repository. Keep inputs and decisions in the existing artifacts. This is a low-impact change to command instructions, routing and public docs. It uses the proved path and requires Docker for refinement. Host-only preparation leaves the isolation requirement unmet.

2026-12-12 — The owner chose to mount the project directly and mask ignored secrets in the agent container.

Unattended delivery, model selection by remaining quota and production delivery are outside this command. Manual Spec retains its POC flow.

## Open product questions

None.

## Credentials, permissions, and access

- **Docker and Git** — The project owner grants use of the local Docker daemon, read access to the declared integration branch and write access to the mounted project. Run Docker on the host. The prototype verified separate workspace and home volumes.
- **Agent subscriptions** — The project owner logs into each configured CLI for service access under their subscription. The CLI reads its own login from the persisted container home. The prototype verified all three CLIs and persistence. Keep API key variables out of CLI processes and login data out of Git and the image.
- **Project credentials** — The project owner supplies the minimum access each item needs through host-only `.env.local`. Check that it exists, is ignored and is untracked. For a command that needs credentials, use a separate application service and resolve only its required environment variables from `.env.local` through host-side Compose. Mask `.env.local` and each other existing ignored secret file with read-only `/dev/null` mounts. Keep credentials and the Docker socket outside the agent container. Keep credentials out of build inputs, shared files and output. Report only variable names and whether the intended application command verified access. The disposable prototype provides no credentials for a consuming project.
- **Destructive actions and external costs** — The project owner grants permission for the precise action, target and cost limit, including for any POC that needs them. Save project-wide grants in the Init artifacts and item-specific grants in the item. Check the saved scope before marking the affected item ready.

## Requirements

- **S008-01 — Intake and decisions.** Route `refine [ID]` through the skill. With an ID, resolve one exact backlog ID or unique three-digit match and accept only a `pending` or `ready` entry. With no ID, use all entries in those two statuses in delivery order. Resolve the enabled backlog from project context using its in-project path. Report missing, disabled or ambiguous input before writing. Check Docker and Compose first after intake. If unavailable, explain and leave selected entries `pending`. Preserve unrelated entries, their order and their status. Resolve contradictions and confirm decisions, credentials, destructive actions and costs with the owner. Save shared decisions in the Init artifacts and item decisions in the item, and close resolved open points.
- **S008-02 — POCs when needed.** Analyze first. For a doubt analysis cannot settle, get the owner's authorization before running a bounded POC on a local branch from the freshly fetched integration tip. Record the question, limit, result and owner's decision in `pocs/` next to the backlog. Keep the item pending while the doubt remains.
- **S008-03 — Isolated project and gate.** Adapt the prototype's Dockerfile and Compose configuration in the consuming project's `.autopilot/`. Use the project's runtime and tools, a non-root user with the host UID, and a build context limited to `.autopilot/`. Mount the project at `/workspace/project`, protect `.git/hooks` and `.git/config` with read-only mounts, and give dependencies, run files and the whole home separate volumes. Set Git identity, disable automatic tracking, and rewrite origin to the private bare repository on the run volume through Compose environment variables. Use the credential handling above. If no useful gate exists, establish the smallest project check that can detect failure. Create a new gate in the project and commit it before delivery. Document the gate command in project context and run it from the project root. Run any credentialed application step in the separate application service. A failed gate leaves the item `pending`.
- **S008-04 — CLI proof.** Pin exact CLI versions in the image. Run probes in a disposable clone on the run volume. For each configured CLI, check in order that it runs, reaches its service, uses the owner's subscription, answers, and edits and commits a known file unattended on a disposable branch. Verify the file and commit directly. Time-limit noninteractive probes. Finish all logins before recreating the container with the same volumes, then confirm each CLI can still answer using its subscription. Reuse the prototype invocation details, including Codex device-auth setup and container-only sandbox settings, Claude subscription mode, and Antigravity's possible timeout or success exit after skipping an action.
- **S008-05 — Model table.** Propose one row per role and one column per configured CLI, using equivalent models for cost and ability in each row. Use item 009's table for the format. Cite current published prices and benchmarks and flag prices that rise with context size. Judge the table across the whole workflow by cost per delivered feature, including corrections caused by early mistakes. Propose Top for Feature, Spec and Plan where it costs little more than Strong. Local CLI probes establish operation only. Save the editable, owner-decided table and sources under `Agent model table` in `.specs/project-context.md`. Reuse it until the owner requests a change or adds a CLI.
- **S008-06 — Readiness.** Record prerequisites on earlier backlog items under `Depends on` using their backlog IDs. Those items may still be undelivered when the current item becomes `ready`. Any dependency or promise involving something else that does not yet exist keeps the item `pending`. Mark the item `ready` once those conditions are met, its open questions are closed, required access and authorizations are settled, any POC outcome is decided, the isolated gate passes, every configured CLI has passed all probes, and the model table is decided. Otherwise leave or return it to `pending` and report what remains. Deliver prerequisites first during unattended delivery.

## Proofs of concept

None required for this design. The existing experiments supply the evidence.

## Acceptance and verification

- Trace the instructions with a selected item and with the whole backlog. Check path resolution, decision storage, POC authorization, and preservation of unrelated entries. An otherwise ready item with an undelivered earlier backlog prerequisite listed under `Depends on` becomes `ready`. A dependency or promise involving something else that does not exist, missing Docker, a failed gate or CLI probe, or an undecided table leaves the affected item `pending`. Covers S008-01, S008-02 and S008-06.
- Compare the environment recipe and probe order with the prototype. Trace a new gate created and committed in the project. Check that ignored secret files are masked in the agent container, only application processes receive its required values, and reports show only variable names. Check version pinning, persistent volumes and direct Git verification. Check that the table instructions cover total delivery cost with corrections, the conditional Top recommendation, context-dependent prices and table reuse. Covers S008-03 through S008-05.
- Use `python3 .autopilot/check.py` and a manual documentation and diff review. Live Docker, subscription login and link-shortener runs are deferred until items 006–009 are delivered.
