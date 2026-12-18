# SDD Lite workflow

Paths here are relative to this skill; project artifacts live under `.specs/` in the user's repository (an enabled backlog may retain a documented in-project path).

## Migration guard

Every non-Init command checks the project root before reading configuration, setup, writes, locks, hooks, fetches or branch operations. If `.sdd-lite-migration.json` exists, stop and direct the user to `$sdd-lite init` to resume. With legacy `.specs/` only, stop and direct the user to Init. With both `.specs/` and `.sdd-lite/` and no marker, stop and direct the user to collision recovery; leave both untouched. Check root entries including symlinks. A new-only root without a marker or a fresh project proceeds. Init owns migration and recovery; no ordinary command silently migrates or bypasses this check.

## Flows and project knowledge

- **Feature:** `Feature → Spec → Plan → Code → Review` (then `Code → Review` for corrections). Folder: `.specs/features/NNN-name/` (`feature.md`, `spec.md`, `plan.md`, `execution.md`, `review.md`, optional `pocs/` with [POC](poc.md) records, and optional `pr.md` owned by feature Review).
- **Bug:** `Bug → Code → Review` for pinpoint defects (no product decision, contract change, migration, or design alternatives). Folder: `.specs/bugs/NNN-name/` (`bug.md`, `execution.md`, `review.md`; no spec or plan).
- **Project files:** Every command reads `.specs/project-context.md`; `spec`, `code`, `bug`, and `review` also read `.specs/implementation.md` (`assumption` rules are not enforced). The skill is project-agnostic: project rules live in `.specs/`, never here.
- **Multi-agent premise:** Executable procedures live in [commands](../commands/), shared rules in [guidelines](.), and schemas in [templates](../templates/). Every rule must work from repository files alone; adapters may aid discovery but cannot be the sole enforcement or state mechanism.

## Immutability, `Status`, and write boundaries

- **Immutable inputs:** Later stages never edit earlier artifacts (`Plan` preserves `Spec`; `Code` preserves `Spec`/`Plan`/`Bug`/`Review`; `Review` preserves `Spec`/`Plan`/`Bug`). Record any discovered conflict or gap in the current stage's artifact; contract changes take effect only upon explicit approval.
- **`Status` as sole approval state:** For `Spec`, `Plan`, and `Bug`, header `Status` (`proposed`, `open`, `decision pending` → `approved`) is the only approval state. Update it to `approved` only on explicit user approval, adding no approval prose, logs, names, or dates. Technical choices, silence, clarifications, or next-command requests are not approval. At stage entry on legacy artifacts, normalize unambiguous explicit legacy approval fields by setting `Status: approved` and removing the obsolete field without editing the contract.
- **Stage write boundaries:**
  - `init`: `.specs/project-context.md`, `.specs/implementation.md`, and initializing the enabled backlog (default `.specs/backlog.md`, never `pr.md`).
  - `backlog`: configured in-project backlog (if not `disabled`) and updating project-context backlog path/preference.
  - `refine`: configured backlog, Init artifacts, `.autopilot/` setup/gate files, and backlog `pocs/`.
  - `feature`, `spec`, `plan`, `bug`, `review`: only their stage-owned artifact(s) in `.specs/features/` or `.specs/bugs/` (`spec` also owns `pocs/` and local `poc/NNN-POC-NN-slug` branches; feature `review` also owns optional `pr.md`; `bug` clarifications update only `bug.md`).
  - `code`: implementation files in approved task scope and only the workflow folder's `execution.md` among SDD artifacts.

### Backlog legacy replacement registration

For an unfinished migrated backlog item, Spec uses the original full backlog ID for selection and the free replacement ID for the new Spec and branch. Discovery inspects migrated folders and committed retained `feature/` refs, rejects ambiguity, and preserves old records. Spec commits the proposed replacement Spec alone on its branch, then commits only the one-to-one mapping, pinned seed SHA and `pending` readiness in integration project context. This is the narrow Spec stage write exception; it does not authorize merging the seed, changing the backlog, or bringing forward legacy approval. The matching seed and row can be reused idempotently; mismatches and unsaved work stop. Refine alone updates readiness after its checks. The original entry and ID remain the source for dependencies and delivery evidence.

## Stage gates, context, and exceptions

- **Approval and readiness gates:** Require a ready Spec with `Status: approved` before manual `Plan` and an approved Plan before the first `Code` task. Authorized Autopilot may draft Plan from a ready proposed Spec, but independent joint approval of both is required before Code. `Spec` cannot become `approved` while "Open product questions" is not `None`, a business/scope/technology decision is unresolved, "Credentials, permissions, and access" is incomplete, or a POC lacks its record, go/no-go, or result decision. `bug.md` cannot become `approved` while "Open decisions" is not `None`, a decision is unresolved, or required credentials/permissions are unnamed in Fix. Code tasks do not require per-task approval; they follow Plan order/dependencies (or legacy sequential order) with prerequisites verified in `execution.md`, code, diff, and checks.
- **Context and scope:** Never inspect, warn, or block based on conversation context cleanliness; proceed from the current request and repository artifacts. Execute only the requested command or scope—completing one task never authorizes the rest of the Plan.
- **User-authorized exceptions:** Do not block an explicit request with an SDD Lite rule. Explain the rule, why it protects quality, and the concrete risk; if the user insists, proceed within the authorized scope, note the exception, and never invent validation, tests, or passed gates. Never waive destructive-operation or external restrictions.

## Branches, safety, and unattended delivery

- **Branches and publication:** `Feature` and `Bug` create local `feature/NNN-name` or `fix/NNN-name` from a freshly fetched `origin/<declared-branch>` (declared in `.specs/project-context.md`; ask if missing, never infer from current checkout or base on a stale local ref if remote is unreachable) and record it in `feature.md`/`bug.md`. `Review` inspects branch state, diff, local commit, and remote without committing or pushing, noting unverified publication as an audit limit.
- **Change policy and economy:** Never commit, push, publish, deploy, send messages, or run destructive operations without an explicit request—except Code's local task commits (`<type>(<task ID>): <summary>`, or `wip(<task ID>): …` when `PENDING`; orchestrator commits `execution.md`; `commit=no` disables all), which are never pushed and never sweep pre-existing user changes. Never add credentials, real `.env`, tokens, sensitive logs, or dumps; check need and compatibility before adding dependencies; never start subagents or autonomous loops without explicit authorization (`agent=<name>` for Code). Report spec/code conflicts with the smallest proposed fix; locate before reading large files; skip vendored/generated/lock/`.git` internals; keep formatting separate; never repeat passed checks without changes or report unrun tests as passed.
- **Unattended delivery:** Only `autopilot` may draft Plan from a proposed Spec (with Spec readiness gates still enforced). A separate read-only approver on a different model approves Spec and Plan together before Code. `Review` owns re-audits and at most two batched correction rounds; manual commands retain normal gates.
