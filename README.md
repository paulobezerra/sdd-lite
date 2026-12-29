# SDD Lite

**Goal:** Being lite means delivering at the same level as other market players (Spec Kit, OpenSpec, Kiro) while eliminating their bureaucracy.

**Values:**
- **Economical:** more economical than other players (lower total token spend per delivered feature).
- **Agile:** more agile than other players (fewer steps, approvals, and user interactions to delivery).
- **Efficient:** same level as other players (nothing mechanical decided or performed by hand by the agent; no rework).
- **Effective:** same level as other players (right, safe, reviewed, and documented delivery).

**Decision rule:** Bureaucracy cuts that drop efficiency or effectiveness below market level do not enter; controls that only add a step without improving efficiency or effectiveness come out.

Lightweight **spec-driven development** as a single, globally installable agent skill. Install once, run `$sdd-lite <command>` in any project.

📖 **Docs:** https://paulobezerra.github.io/sdd-lite/

## Install

```bash
npx skills add paulobezerra/sdd-lite -g
```

## Quick start

1. `$sdd-lite init` (mandatory first command; every other command refuses to run without its files): creates `.sdd/project-context.md` and `.sdd/implementation.md`, which hold only stable project knowledge (stack, architecture, validation gate, conventions), never progress. Interviews you on an empty project; analyzes the code on an existing one. Saves the choice for feature PR drafts.
2. Optional: `$sdd-lite backlog` to shape fronts of work (see Backlog below).
3. New capability: `$sdd-lite spec` → `plan` (optional) → `code` → `review`.
4. Pinpoint defect: `$sdd-lite bug` → `code` → `review`.
5. Small fix or adjustment with no spec: `$sdd-lite code "<instruction>"` → `review` (see Change mode below).
6. Optional, at any time: `$sdd-lite doc` to document what the system does today (see Living documentation below).

Syntax: `$sdd-lite <command> [ID or free text]` in Codex, `/sdd-lite <command> ...` in Claude Code and similar agents. A new chat or cleared context (`/clear`) is recommended for each command, but not required. You may explicitly request multiple commands in one chat. `code` executes directly by default (`$sdd-lite code all 005`) and accepts optional parameters like `agent=<name>` or `commit=no` (see Code below).

## Commands

| Command | What it does | Writes |
|---|---|---|
| `init` | Creates/refreshes the project context and implementation conventions (interview, analysis or refresh mode) | `.sdd/project-context.md`, `.sdd/implementation.md` |
| `backlog` | Optional: creates and extends one file per front (objective plus items in order, no status or type, free text per item) and shows each item's state. Checks the file after every write, then offers to commit and push it, only with your OK | `.sdd/backlog/<front>.md` |
| `spec` | Single proportional entry point for non-bug work; delegates ID allocation, template scaffolding, clean-tree check, branch creation (`feature/NNN-name`), and `.sdd/index.md` sync to `sdd new` and transitions/approval to `sdd state`. Reads `.sdd/index.md` for triage (never scanning every spec folder by hand). Uses 5 fixed sections + 7 optional sections omitted when empty, inline `Tasks` in execution order unless `plan` is used, risk-triggered `Alternatives` (option cards + viability matrix only on user request or 5 risk triggers: external library swap, data schema change, public contract change, security, irreversible operation), an `Open items` readiness gate blocking approval until removed, and two-level investigation (local quick verification vs. authorized POC) | `.sdd/specs/NNN-name/spec.md`, `.sdd/index.md` (via `sdd.py`), optional `…/pocs/POC-NN-slug.md` |
| `plan` | Optional, on your request or for parallel subagents (dependencies alone stay in the spec; a large delivery only gets a suggestion): splits a spec into vertical tasks (`T<ID>-XX`) with write paths and execution waves; verifies upstream `spec.md` with `sdd check` and manages `plan.md` status/approval with `sdd state` | `…/plan.md` |
| `bug` | Triage (reads `.sdd/index.md` when needed; redirects product decisions, non-local causes, POCs, or any of the 5 risk triggers to `$sdd-lite spec`), root cause and a regression-test task (`B<ID>-XX`); delegates ID/folder/branch (`fix/NNN-name`) setup to `sdd new` and status/approval to `sdd state`; does not fix. `bug.md` cannot be approved with open decisions or unnamed credentials | `.sdd/bugs/NNN-name/bug.md` |
| `code` | Implements tasks directly in the session agent by default, or delegates to optional worker subagents when `agent=<name>` is explicitly passed: `code <scope> [agent=<name>] [commit=no]`, with scope a task ID, `all <target>`, `corrections <target>`, one `R-NN`/`P-NN`, or a free-text instruction (change record or round). Verifies `Status: approved`, a valid `Approved commit`, and no post-approval contract diff via `sdd check` (refusing `blocked`, `cancelled`, or invalidated contracts; never reads `.sdd/index.md`). Runs tasks from `plan.md` (in dependency/wave order) or directly from `spec.md`'s `Tasks` section (sequentially when no `plan.md` exists). Commits each task locally and uses `sdd evidence` to record Git references and changed files in the minimal 5-section `execution.md` | updates the 5-section `execution.md` in the feature/bug folder |
| `review` | Independently audits the delivery against the approved contract at `Approved commit` (`spec.md`, plus `plan.md` when present, or `bug.md`) verified via `sdd check`, the actual Git diff (including out-of-scope change detection against approved `Scope` and declared `Write paths`), `execution.md`, `Risk triggers`, and checks (never reads `.sdd/index.md`). Records severity-rated `R-NN` findings (`critical \| major \| minor`), decision audit (`P-NN`), and `Self-review: yes \| no \| unknown` (never inferred). Produces a consolidated top-level `Result: pass \| changes_requested \| blocked` (`blocked` for upstream contract defects/invalidated approval or blocked mandatory gates; `changes_requested` for open `critical`/`major` `R-NN` or code-routed blocking `P-NN`; `pass` with `Status: complete` when no blocking issues remain, awaiting final user acceptance) | `review.md` in the feature/bug folder, plus `pr.md` for enabled feature drafts |
| `doc` | Optional, on request: documents the current behavior from the code, by capability, and hard-to-reverse decisions; `doc`, `doc <id>`, or `doc <area>`. Commits nothing | `docs/specs/<capability>.md`, `docs/decisions/NNNN-<title>.md`, optional `.sdd/keywords.properties` |
| `archive` | On request only: takes a backlog front, spec, bug, or change record out of the working tree, keeping its ID, references, and content under a tag (see Archive below) | tag `archive/<type>/<id\|slug>`, one local removal commit |

## Code: direct execution and optional subagents

`code` implements tasks **directly in the session agent by default** (`Mode: direct`), asking only when the **scope** is missing or ambiguous. Subagents start **only** when you explicitly pass `agent=<name>` (`Mode: subagent (<name>)`); if the running agent cannot start subagents or the named agent is unknown, Code stops rather than silently falling back and lets you choose another agent or re-run without `agent=`. A single ID authorizes only that ID, while `all` or `corrections` authorizes a multi-task run.

With `all`, direct mode runs tasks sequentially in `plan.md` dependency/wave order (or `spec.md`'s inline `Tasks` order when no `plan.md` exists). When `agent=<name>` is explicitly passed and `plan.md` exists, its execution waves decide what runs together: tasks in a wave have no mutual dependency and no overlapping write paths, a later wave starts only after the earlier one ends, and workers edit only their declared implementation write paths while only the session agent updates `execution.md`. There is no review gate inside `code` — quality auditing belongs to `review`. Each task ends in a **local commit** (`commit=no` disables it); Code never pushes. `execution.md` records a minimal 5-field handoff anchored to Git commits (`References`, `Checks`, `Acceptance criteria`, `Spec deviations`, `Pending items`) without copying diffs or full command outputs, preserving prior `References` commits and `Checks` rows across subsequent runs. A task blocked by a missing business or technology decision, credential or permission ends `PENDING` with an upstream deficiency in `Pending items` and the run continues with remaining independent tasks. Bug tasks and Review corrections run sequentially under the same rules.

During Spec, analysis comes first. When a technical doubt can be tested locally in a temporary folder (no external access, credentials, cost, or project changes), Spec runs a **quick verification** without user approval or reading `guidelines/poc.md`, recording a one-line result under `Impacts and verifications`. When verification requires external access, credentials, or cost, or determines spec viability (and when in doubt between quick verification and POC), Spec escalates to a **POC**: listed in `Open items` (blocking approval), authorized and decided by you, following `guidelines/poc.md`, recorded in `pocs/`, and kept on a local `poc/NNN-POC-NN-slug` branch that is never pushed or merged. POC code is never an input to Plan or Code. Review's decision audit checks Code's decisions and POC reuse, and a blocking `P-NN` point keeps the Review from `complete`.

Init resolves the feature PR draft preference from a saved enabled/disabled value first, then documented active use in either existing project document, then a yes/no question. It saves the answer immediately and records it without creating a PR draft. Only Init asks it.

## Backlog: fronts of work

The backlog is optional and needs no preference. `$sdd-lite backlog` creates `.sdd/backlog/<front>.md`: the front's objective, then its items in the order they should be done. An item is a `### <item-title>` heading (kebab-case), an optional `- **Key:**` directly under the heading, and any free text. No status is stored. Several fronts can be active at once, and `archive backlog <front>` takes one out, keeping it recoverable.

A front can come from your request, a file, a link, or a connected tool (MCP):

```text
$sdd-lite backlog checkout from https://example.com/checkout-notes
$sdd-lite backlog payments from the open tasks of the PAY epic in Jira
```

A task identifier found in the source becomes the item's `Key`. When there is none, the command offers to number the items (`CHECKOUT-01`, `CHECKOUT-02`). **Accept it, mainly in a team:** without a `Key`, two developers working in parallel can get the same `NNN` for different items, and a front with a repeated `ID` is refused after the merge.

**Editing a front by hand is strongly discouraged; create and change it with `$sdd-lite backlog`.** `sdd check .sdd/backlog/<front>.md` validates the file's structure, not the prose, and names line and reason: missing title, `## Objective` (or empty), or `## Items`; any other `##`/`###` line, even inside a code block or comment; an item name that is not kebab-case or is repeated; a `Key`/`ID` line that is not directly under its item title, is empty, invalid, or repeated; an unclosed code block or HTML comment. `sdd backlog` and `new --from-backlog` refuse an invalid front.

- **Item to work:** call it by its ID, the `Key`: `$sdd-lite spec CHECKOUT-01` or `$sdd-lite bug CHECKOUT-02`; the item name is only a nickname for the folder and branch. `<front>/<item>` also works for any item (`$sdd-lite spec checkout/add-cart`); an item without a `Key` gets the next free `NNN`. A spec or bug that already has the ID is continued; a `Key` used in more than one front is refused, naming them. A new one runs `sdd new --from-backlog`: the spec or bug links the item, and the item gets an `ID` line that is committed with the approval. The front must be on the base branch first. Approve one item before creating the next: an uncommitted `ID` line of another item in the same front stops the approval.
- **View:** `sdd backlog [<front>]` shows `no spec or bug`, `in progress`, or `delivered` (a `review.md` with `Result: pass` on `origin/<base>`) per item; a front is `finished` when all its items are delivered. It reads local and known `origin` references and does not fetch.

Free-text intake (`$sdd-lite spec add a calendar export`) works with or without a backlog.

## Change mode: an instruction as the contract

Small fixes and post-delivery adjustments (QA or PO findings, pointed improvements) do not need a spec. `$sdd-lite code "<instruction>"` records the instruction as `I-NN` items (each with its expected observable result and the check that proves it) in `.sdd/changes/<ID>[-slug]/execution.md` (`<ID>` and the slug are optional; the next free `NNN` is used, and an external ID such as `PROJ-123` is accepted), implements it directly, and `review` compares the delivery with that instruction. No spec, plan, or approval step exists for it.

- **Risk gate:** only the 5 risk triggers stop the agent, never size. Before any file, branch, or record changes it gives one warning naming each trigger hit, what can break, and who is affected, and offers three choices (recommended first): follow without a spec, open the spec now (the explicit request to run `spec`; it stops at the finished spec), or skip that part. A mixed instruction warns only about the risky parts.
- **Rounds:** `code 007 "<instruction>"` on a delivered item adds a dated entry to that item's `execution.md` and `review.md`. `sdd round` reports whether the item is already on `origin/<base>` and which branch holds its latest round, and you choose to continue on that branch (updated from `origin` and the base) or create `change/<ID>-r<N>` from the base (offered only when the item is there). Anything done outside SDD Lite in Git is yours: `sdd` shows Git's error and stops. `review.md` carries `Pending round: N` (a `complete` review becomes `open`) until `review` writes the round. An invalid earlier approval never blocks a round; a changed acceptance criterion is asked once, confirmed by you, and re-approved through `sdd state`.
- **Where it lives:** all change-mode rules are in `skills/sdd-lite/guidelines/change.md`, read only when the target is a change record or a round. Items can point to each other with a `Relates to:` header line.

## Living documentation: `doc`

Delivered specs are history. `$sdd-lite doc` writes what the system does **today**, read from the code:

```text
$sdd-lite doc              # the whole project, capability by capability
$sdd-lite doc 005          # what item 005 (spec, bug, or change record) touched, as it behaves now
$sdd-lite doc approval     # a part of the system, with or without a spec
```

- **Capabilities** go to `docs/specs/<capability>.md` in the OpenSpec format (`## Purpose`, `### Requirement:` with SHALL or MUST, `#### Scenario:` with WHEN and THEN). A new run updates the file in place: stale requirements are corrected and your other text stays.
- **Decisions** go to `docs/decisions/NNNN-<title>.md` (MADR), only for a hard-to-reverse decision (the 5 risk triggers) whose reason is recorded. No rationale is invented.
- **Checked format:** `sdd check <file>` validates structure, not prose. For documentation in another language, `doc` creates `.sdd/keywords.properties` with the translated `shall`, `must`, `when`, and `then` words; headings stay in English.
- It is not a gate or a step of any flow, and it commits nothing. If you publish `docs/` (GitHub Pages), these files are published with it.

## Archive

`$sdd-lite archive <backlog|spec|bug|change> <id|slug>` removes a finished or abandoned item without losing it. It tags the commit that still holds it (`archive/<type>/<id|slug>`), then removes the folder (and a spec's index row) or the front file in one local commit. It previews first, refuses uncommitted changes in what it removes, and asks you before archiving anything not delivered. Nothing is pushed: push the tag so other clones keep the ID reserved and the references valid.

An archived ID is never reused, `Relates to` may still name it, `backlog` reads its state from the tag, and `check`, `state`, and `round` on it name the tag. To recover it, run the printed `git checkout refs/tags/archive/… -- <path>`. It is the only command that deletes files.

## Flows

```
Feature:  spec → plan (optional) → code → review   (spec, optional plan, execution, review, optional PR draft)
Bug:      bug → code → review                     (bug, execution, review)
Change:   code "<instruction>" → review           (execution with the instruction, review; no spec or approval)
```

`bug` only accepts pinpoint defects (clear expected behavior, local cause, no product decision, POC, or any of the 5 risk triggers: external library swap, data schema change, public contract change, security, or irreversible operation) and redirects everything else to `$sdd-lite spec`. `code` and `review` serve all flows; the folder holding the item selects the flow (`sdd` resolves the ID, which is `NNN` by default or an external ID; task IDs are `T<ID>-XX` and `B<ID>-XX`).

With feature PR drafts enabled, Review writes a copyable title and description to `pr.md` beside `review.md`, including when findings remain open. Every audit, including the first, refreshes an existing draft (such as a hand-written one) with current check results and preserves compatible contributor edits. Opening or publishing a PR is a separate action.

## Bundled CLI (`scripts/sdd.py`)

SDD Lite bundles a Python 3 standard-library-only CLI at `skills/sdd-lite/scripts/sdd.py` (zero third-party runtime dependencies, installed automatically with `npx skills add paulobezerra/sdd-lite -g`). Stage instructions invoke it as `python3 <skill-dir>/scripts/sdd.py <subcommand> ...` so mechanical workflow steps run deterministically instead of by hand.

| Subcommand | What it does | Key flags |
|---|---|---|
| `new` | Allocates the next free `NNN` (or validates `--id`: 1 to 16 characters of letters, digits, `_`, `-`, `.`, never reformatted) across `.sdd/specs/`, `.sdd/bugs/`, and `.sdd/changes/`; refreshes the base branch from `origin` (the declared integration branch, or the `--base` the agent passes); creates `feature/<ID>-name`, `fix/<ID>-name`, or `change/<ID>[-slug]` (or the `--branch-name` the agent passes); needs no clean working tree, leaves the user's changes untouched and out of its files, and shows Git's own error when Git refuses the switch; scaffolds `spec.md`, `bug.md`, or a change record's `execution.md` from template; writes `Relates to:`; updates `.sdd/index.md` for specs; with `--from-backlog <Key>` (or `<front>/<item>`) creates a spec or bug from a backlog item. It also creates the skeleton of every other `.sdd/` file (`plan.md`, `review.md`, POC record, `pr.md`, `project-context.md`, `implementation.md`, backlog front), with no branch, and never overwrites one | `spec\|bug\|change [<slug>] [--from-backlog <Key>\|<front>/<item>] [--id <ID>] [--title "..."] [--relates-to <IDs>] [--base <branch>] [--branch-name <name>] [--apply] [--json] [--root <dir>]` · `plan\|review\|pr <item>`, `poc <item> <slug>`, `front <front>`, `project-context\|implementation` |
| `backlog` | Always read-only, no fetch. Lists the fronts, or a front's items with ID and state; refuses an invalid front | `[<front>] [--base <branch>] [--json] [--root <dir>]` |
| `list` | Lists specs (and optionally bugs with `--include-bugs`) filtered by `--status`; regenerates `.sdd/index.md` when `--apply` is passed | `[--status <status>] [--include-bugs] [--apply] [--json] [--root <dir>]` |
| `check` | Always read-only. Validates frozen artifact headers, `Status`, `Open items`/`Open decisions` readiness gates, `Blocked`/`Return to`/`## Status history` consistency, `Approved commit` + post-approval contract-body diff against `C1`, stage preconditions, and the format of every `.sdd/` artifact: required headers and sections, leftover template markers, and tasks, criteria, findings, points, decisions, and instructions (the prose is never judged). Format findings block a spec, plan, or bug that is not approved yet, and a change record; on approved items and rounds they are warnings. With a front file (`.sdd/backlog/<front>.md`) or a documentation file (`docs/specs/`, `docs/decisions/`), no `--stage`, validates its structure, not its prose | `<target> [--stage spec\|plan\|bug\|code\|review] [--json] [--root <dir>]` |
| `state` | Validates and previews/applies frozen `Status` transitions (`proposed` ↔ `decision pending` → `approved`, `open` → `approved`, `blocked`, `resume`, `cancelled`) and updates `.sdd/index.md` for specs. On `approved --apply`, verifies readiness gates and executes the `C1 → C2` local commit protocol automatically | `<target> <status> [--reason "..."] [--return-to <stage>] [--apply] [--json] [--root <dir>]` |
| `round` | Reports the branch situation of a delivered item for a new round (whether the item is on `origin/<base>`, the branch holding its latest round, the next round number, the new branch), fetching `origin` references only; with `--branch` executes your choice (never rebases or force-pushes) and writes the `Pending round: N` marker in `review.md` (`continue` merges and needs a clean tree; `new` does not) | `<target> [--branch continue\|new] [--base <branch>] [--branch-name <name>] [--apply] [--json] [--root <dir>]` |
| `archive` | Tags the commit that holds a front or item and removes it in one local commit, never pushed; refuses uncommitted changes in it, an existing tag, and, without `--undelivered`, anything not delivered; a Git refusal changes nothing | `<backlog\|spec\|bug\|change> <id\|slug> [--undelivered] [--base <branch>] [--apply] [--json] [--root <dir>]` |
| `evidence` | Collects `Approved commit`, `Base commit`, delivery commits, and changed file paths from Git and previews/updates `## References` (including `- **Changed files:**`) in `execution.md`, preserving prior commits, `## Checks` rows, and all 5 frozen sections | `<target> [--base <sha>] [--apply] [--json] [--root <dir>]` |

- **Universal `--apply` safety:** All mutating commands (`new`, `list`, `state`, `evidence`, `round`, `archive`) perform a read-only dry-run by default — no file writes, branch creation, or local commits occur unless `--apply` is explicitly passed (`check` and `backlog` are always read-only).
- **Structured `--json` output:** All eight commands support concise text output by default and `--json` (with `"schema_version": 1`) plus deterministic exit codes (`0` on success, non-zero on validation, precondition, or safety failure). Extensions can rely on the [`--json` contract](docs/specs/cli-contract.md): envelope, errors, compatibility rule, and the fields of `list`, `check`, and `backlog`.
- **Safety boundaries:** Enforces strict project-root path and symlink containment, never overwrites existing user artifacts, never deletes files, branches, or tags (the only exception is `archive`, which keeps what it removes under a tag), refuses `new` on existing branches, keeps the user's uncommitted changes untouched and out of its commits, and runs Git exclusively via fixed argument lists with no shell interpolation.

**Editing any `.sdd/` file by hand is strongly discouraged:** the commands create each one with the tool and check it.

## Rules in short

- **Explicit approval and `C1 → C2` local approval commits:** Spec → optional Plan → Code (or Bug → Code) require explicit in-session user approval. The agent must never self-approve (`Status: approved` cannot be inferred from silence, a technical choice, a clarification, or a downstream command request; `spec.md` also requires no `Open items` and `bug.md` requires `Open decisions: None`). On approval, `sdd state <target> approved --apply` commits the artifact locally in its pre-approval state as `C1` (reusing `C1` if already cleanly committed), updates `Status: approved` and `Approved commit: <C1-short-sha>`, and commits **only** that file locally as `C2` (`C1` also carries a backlog item's `ID` line) (never pushed, never sweeping unrelated changes), leaving zero approved artifacts outside Git.
- **Post-approval contract-edit invalidation:** Before downstream stages run, `sdd check` verifies `Status: approved`, `Approved commit`, and `git diff <C1-short-sha> -- <artifact>` to ensure the approved contract body has not changed. Any contract-body edit reverts `Status` to its pre-approval value (`proposed` / `decision pending` / `open`), clears `Approved commit`, and blocks downstream stages until explicit re-approval. Edits only in `execution.md` never invalidate approval.
- **Lossless pause/resume (`blocked`) and `cancelled`:** `sdd state` manages pausing an artifact with `Status: blocked`, recording `Blocked: <reason> · Return to: <stage>` (`spec | plan | bug | code | review`) in the header and appending a permanent entry to optional `## Status history`. Downstream stages refuse to proceed while `blocked`; `sdd state <target> resume --apply` removes the active `Blocked` line, restores `Status` (preserving `approved` and `Approved commit` if unchanged), and continues from the return stage without erasing `## Status history`. `Status: cancelled` preserves the reason in `## Status history` and blocks downstream stages (`plan`, `code`, `review`).
- **Frozen artifact contract, `.sdd/index.md`, & fixed English structural markers:** Canonical `.sdd/` paths (including tool-generated `.sdd/index.md` with `ID`, `Title`, `Status`, `Front`, `Link` — read only in `backlog`, `spec`, and `bug` triage, never in `code` or `review`), headers, `Status` values (`spec.md`: `proposed | decision pending | approved | blocked | cancelled`; `plan.md` and `bug.md`: `open | approved | blocked | cancelled`; `review.md`: `open | corrections pending | complete` plus `Result: pass | changes_requested | blocked`, `Self-review: yes | no | unknown`, and `R-NN` `Severity: critical | major | minor`; `pocs/`: `proposed | authorized | declined | concluded`), and transitions are frozen in `skills/sdd-lite/guidelines/workflow.md` (no standalone `CONTRACT.md`). All section headings, header keys, `Status` values, and structural markers (`Status`, `Approved commit`, `Blocked`, `Return to`, `Result`, `Self-review`, `Verdict`, `Severity`, `AC-XX`, `Risk triggers`, `Open items`, `Status history`, `Relates to`, `Pending round`, `T<ID>-XX`, `B<ID>-XX`, `I-NN`, `R-NN`, `P-NN`, `D-NN`, etc.) stay fixed in English for machine readability; only prose uses the project's configured artifact language.
- **Immutable inputs:** Each stage preserves approved upstream contracts. Code records status only in `execution.md`; Review checks those claims independently and records findings in `review.md`.
- **Context advice:** a new chat or cleared context is recommended, never required; context does not create a gate.
- **Evidence over claims:** only checks actually run count (`pass | fail | not run` in `execution.md`; an unrun check is never recorded as `pass`), and `review` independently verifies the delivery and runs the full suite and aggregate gates.
- **Never blocks you:** rule exceptions are explained and recorded when you insist, except the `init` gate, which is not waivable.
- **Safe by default:** no push, deploy or destructive operation without your request. The only local commits are Code's task commits (`commit=no` disables them) and `C1 → C2` approval commits for `spec.md`, `plan.md`, and `bug.md`; neither ever pushes or sweeps unrelated changes. Subagents start only when `agent=<name>` is explicitly passed.

## What lands in your project

```
.sdd/
├─ project-context.md      what the project is (stack, structure, commands, limits)
├─ implementation.md       how code is written here (observed / decided / assumption)
├─ changes/                instruction records (<ID>[-slug]/execution.md + review.md); no spec, plan, or approval
├─ index.md                tool-generated spec index (ID, Title, Status, Front, Link); read only in backlog/spec/bug triage, never in code/review
├─ backlog/<front>.md      optional; one file per front of work, written by `backlog`
├─ specs/NNN-name/         spec.md, optional plan.md, execution.md, review.md, optional pr.md and pocs/
├─ keywords.properties     optional; requirement words for documentation not in English, created by `doc`
└─ bugs/NNN-name/          bug.md, execution.md, review.md
docs/
├─ specs/<capability>.md   optional; current behavior, written by `doc`
└─ decisions/NNNN-*.md     optional; hard-to-reverse decisions (MADR), written by `doc`
```

## Repository layout

```
skills/sdd-lite/
  SKILL.md        router and fixed, static stage → files map
  commands/       one file per command (procedure + stage-exclusive rules)
  guidelines/     shared rules: workflow (including the frozen artifact contract; no standalone CONTRACT.md), quality, branching, poc (conditional for spec at POC level only)
  scripts/        bundled stdlib-only Python CLI (sdd.py: new, list, backlog, check, state, evidence, round, archive)
  templates/      one per artifact
  keywords.properties  English requirement words used by `sdd check` on documentation
docs/index.html   project home (GitHub Pages)
```

`SKILL.md` declares a fixed, static stage → files map so each stage loads only its own command file (procedure and stage-exclusive rules), its applicable shared `guidelines/` file(s) (`workflow`, `quality`, `branching`, and conditional `poc` for `spec` at POC level only — never during routine specs or quick verifications), and its project-knowledge files (`.sdd/project-context.md` for every command; `.sdd/implementation.md` for `spec`, `plan`, `bug`, `code`, `review`, and `doc`).

Project-specific artifacts live in the consuming repository.

## License

SDD Lite is available under the [MIT License](./LICENSE).

## Publishing the docs

GitHub Pages: **Settings → Pages → Deploy from a branch → `main` / `/docs`**.
