# SPEC — Refine command

**ID:** 008-refine-command · **Status:** proposed · **Date:** 2026-12-12

## Baseline and technical decision

The backlog command creates ordered entries. Manual Feature and Spec can settle decisions later, which is too late for unattended delivery. The [prior experiments](../../backlog.md#what-was-already-tried-2026-12-12) established that Codex, Claude Code and Antigravity work with subscription logins that survive container recreation.

2026-12-12 — Add a Markdown command that adapts the existing [Dockerfile](../../../.autopilot/Dockerfile), [Compose setup](../../../.autopilot/compose.yml) and [CLI probes](../../../.autopilot/prototype/) to the consuming project. Put the short recipe in the installed command so it works outside this repository. Keep inputs and decisions in the existing artifacts. This is a low-impact change to command instructions, routing and public docs. It uses the proved path and requires Docker for refinement. Host-only preparation leaves the isolation requirement unmet.

Replace the prototype's read-only `/source` mount because it exposes ignored `.env.local` to the CLIs. Transfer committed source in a Git bundle, then copy any new gate files explicitly, following the prototype probes that copy `check.py` into their clones. This keeps the clone based on committed source and works without a host commit.

Unattended delivery, model selection by remaining quota and production delivery are outside this command. Manual Spec retains its POC flow.

## Open product questions

None.

## Credentials, permissions, and access

- **Docker and Git** — The project owner grants use of the local Docker daemon, read access to the declared integration branch and write access to the isolated clone. Run Docker and Git export commands on the host. The prototype verified the separate workspace and home volumes. The transfer uses those volumes and removes the host checkout mount.
- **Agent subscriptions** — The project owner logs into each configured CLI for service access under their subscription. The CLI reads its own login from the persisted container home. The prototype verified all three CLIs and persistence. Keep API key variables out of CLI processes and login data out of Git and the image.
- **Project credentials** — The project owner supplies the minimum access each item needs through host-only `.env.local`. Check that it exists, is ignored and is untracked. For a command that needs credentials, use a separate application service and resolve only its required environment variables from `.env.local` through host-side Compose. Keep that file, the credential values and the Docker socket outside the agent container. Keep credentials out of build inputs, shared files and output. Report only variable names and whether the intended application command verified access. The disposable prototype provides no credentials for a consuming project.
- **Destructive actions and external costs** — The project owner grants permission for the precise action, target and cost limit, including for any POC that needs them. Save project-wide grants in the Init artifacts and item-specific grants in the item. Check the saved scope before marking the affected item ready.

## Requirements

- **S008-01 — Intake and decisions.** Route `refine [ID]` through the skill. With an ID, resolve one exact backlog ID or unique three-digit match and accept only a `pending` or `ready` entry. With no ID, use all entries in those two statuses in delivery order. Resolve the enabled backlog from project context using its in-project path. Report missing, disabled or ambiguous input before writing. Check Docker and Compose first after intake. If unavailable, explain and leave selected entries `pending`. Preserve unrelated entries, their order and their status. Resolve contradictions and confirm decisions, credentials, destructive actions and costs with the owner. Save shared decisions in the Init artifacts and item decisions in the item, and close resolved open points.
- **S008-02 — POCs when needed.** Analyze first. For a doubt analysis cannot settle, get the owner's authorization before running a bounded POC on a local branch from the freshly fetched integration tip. Record the question, limit, result and owner's decision in `pocs/` next to the backlog. Keep the item pending while the doubt remains.
- **S008-03 — Isolated project and gate.** Adapt the prototype's Dockerfile and Compose configuration in the consuming project's `.autopilot/`. Use the project's runtime and tools, a non-root user, a build context limited to `.autopilot/`, and separate workspace and whole-home volumes. Keep the host checkout unmounted. On the host, bundle the committed integration ref, copy the bundle into the workspace with `docker compose cp`, and clone it at that ref. Use the credential handling above. If no useful gate exists, establish the smallest project check that can detect failure. For a new gate, use `docker compose cp` from the host to copy only its named, secret-free new or changed files into the clone at their repository-relative paths. Document the gate command in project context and run it from the clone root. Run any credentialed application step in the separate application service. A failed transfer or gate leaves the item `pending`.
- **S008-04 — CLI proof.** Pin exact CLI versions in the image. For each configured CLI, check in order that it runs, reaches its service, uses the owner's subscription, answers, and edits and commits a known file unattended on a disposable branch. Verify the file and commit directly. Time-limit noninteractive probes. Finish all logins before recreating the container with the same volumes, then confirm each CLI can still answer using its subscription. Reuse the prototype invocation details, including Codex device-auth setup and container-only sandbox settings, Claude subscription mode, and Antigravity's possible timeout or success exit after skipping an action.
- **S008-05 — Model table.** Propose one row per role and one column per configured CLI, using equivalent models for cost and ability in each row. Cite current published prices and benchmarks. Use item 009's table for the format. Local CLI probes establish operation only. Save the editable, owner-decided table and sources under `Agent model table` in `.specs/project-context.md`. Reuse it until the owner requests a change or adds a CLI.
- **S008-06 — Readiness.** Mark an item `ready` only when its open questions are closed, everything it depends on or promises has been delivered, required access and authorizations are settled, any POC outcome is decided, the isolated gate passes, every configured CLI has passed all probes, and the model table is decided. Otherwise leave or return the item to `pending` and report what remains. Treat `ready` as eligibility for unattended delivery.

## Proofs of concept

None required for this design. The existing experiments supply the evidence.

## Acceptance and verification

- Trace the instructions with a selected item and with the whole backlog. Check path resolution, decision storage, POC authorization, and preservation of unrelated entries. Check that missing Docker, an undelivered dependency, an undelivered promise that is independent of any prerequisite, a failed gate or CLI probe, and an undecided model table each leave the affected item pending. Covers S008-01, S008-02 and S008-06.
- Compare the environment recipe and probe order with the prototype. Trace a new gate from the host into the clone without a host commit. Check that `.env.local` stays on the host, only application processes receive its required values, and reports show only variable names. Check version pinning, persistent volumes, direct Git verification and table reuse. Covers S008-03 through S008-05.
- Use `python3 .autopilot/check.py` and a manual documentation and diff review. Live Docker, subscription login and link-shortener runs are deferred until items 006–009 are delivered.
