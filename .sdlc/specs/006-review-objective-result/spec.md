# SPEC — Objective `review` result

**ID:** 006-review-objective-result · **Status:** approved · **Approved commit:** 5c9a318 · **Date:** 2026-12-22
**Branch:** `feature/006-review-objective-result`

## Origin

[Item 006 — `review` com resultado objetivo](../../../sdlc-lite-backlog-de-melhorias.md) from `sdlc-lite-backlog-de-melhorias.md`.

## Need

Item 005 removed per-task review inside `code`, making `review` the sole quality gate for every feature and bug delivery. However, the current `review` stage (`skills/sdlc-lite/commands/review.md` and `skills/sdlc-lite/templates/review.md`) has five gaps that weaken effectiveness and clarity:

1. **No objective top-level verdict:** `review.md` only exposes workflow `Status: open | corrections pending | complete`. A reader cannot distinguish at the top whether a pending review needs code fixes (`changes_requested`) or is blocked by an upstream contract/environment issue (`blocked`), and must scan both `## Findings` (`R-NN`) and `## Decision audit` (`P-NN`) to understand the verdict.
2. **No finding severity:** `R-NN` findings carry no severity level, making it harder to prioritize defects or distinguish critical/major regressions from minor notes.
3. **No explicit out-of-scope diff check:** `review` checks acceptance criteria and conventions, but does not explicitly audit the actual Git diff against the approved scope and declared write paths to catch planted or accidental out-of-scope changes.
4. **No self-review disclosure:** when the same agent implements (`code`) and reviews (`review`), `review.md` does not disclose that the audit was a self-review.
5. **Ambiguous closure on `complete`:** `Status: complete` does not explicitly state that a passing review (`Result: pass`) completes only the audit and never closes or accepts the delivery — final acceptance belongs to the user.

Desired outcome: `review` produces an objective, machine-readable top-level `Result` (`pass | changes_requested | blocked`) consolidating both `R-NN` findings (with severity) and `P-NN` decision/upstream points, verifies the approved `spec.md` (via `Approved commit`) against the actual Git diff and `execution.md` (including out-of-scope change detection), discloses self-review when the same agent implemented and reviewed, and makes clear that `pass` awaits final user acceptance.

## Scope

- **Included (locked decisions):**
  - **Approved-contract vs. real-diff and `execution.md` comparison:** `review` anchors its audit to the approved version of `spec.md` at `Approved commit: <C1-short-sha>` (and `plan.md` at its `Approved commit` when present, or `bug.md` for a bug), compares it against the actual Git diff (`<Base commit>..HEAD` plus any working-tree changes belonging to the delivery, separating pre-existing changes), and cross-checks `execution.md` (`References`, `Checks`, `Acceptance criteria`, `Spec deviations`, `Pending items`).
  - **Separate `Result` field at the top of `review.md`:** add `Result: pass | changes_requested | blocked` in the header at the top of `review.md` (completing the non-breaking extension reserved to item 006 in `skills/sdlc-lite/guidelines/workflow.md`), while preserving all frozen `review.md` `Status` values from item 004 (`open | corrections pending | complete`).
  - **Consolidated top-level verdict:** `Result` at the top of `review.md` consolidates both problem types — implementation findings (`R-NN`, with severity) and decision/upstream-artifact points (`P-NN`) — so any reader knows the exact verdict at the top without searching across two separate sections.
  - **Findings with severity:** every `R-NN` finding records an explicit `Severity` field alongside evidence, impact, smallest sufficient correction, and acceptance/verification method; `P-NN` continues to record `Classification: blocking | non-blocking` and routing (`code P-NN` vs. upstream `spec | plan | bug`).
  - **Out-of-scope change detection:** `review` explicitly checks the delivery diff against the approved `Scope` (`Included` / `Out of scope`), acceptance criteria (`AC-XX`), and declared task `Write paths` (from `plan.md`, `spec.md`'s `Tasks`, or `bug.md`). Any file modified/added/deleted outside approved scope/write paths (excluding the workflow's own `execution.md` and `C1 → C2` approval commits) or unrelated behavioral change inside an in-scope file is recorded as an `R-NN` finding.
  - **Self-review disclosure (`yes | no | unknown`, never inferred):** `review.md` records `Self-review: yes | no | unknown` at the top: `yes` when `code` and `review` ran in the same session; `no` **only** when the user explicitly states that another agent implemented the work; `unknown` in all other cases, because the `execution.md` schema frozen in item 005 does not record who implemented it. Review must **never infer** `yes` or `no` from artifacts, commit history, or assumptions. Consistent with `workflow.md`'s Context guidance, this is an informational transparency field — never a gate, refusal, warning prompt, or workflow-isolation exception.
  - **`pass` does not close the delivery:** `Result: pass` (with `Status: complete`) means the review audit found no blocking issues; it never closes, merges, publishes, or accepts the delivery. Final acceptance belongs to the user, and `review.md` and Review's delivery message state this explicitly.
  - **Contract and documentation alignment:** update `skills/sdlc-lite/commands/review.md`, `skills/sdlc-lite/templates/review.md`, `skills/sdlc-lite/guidelines/workflow.md` (freeze item 006's `Result: pass | changes_requested | blocked`, `Self-review: yes | no | unknown`, and `R-NN` `Severity: critical | major | minor` markers in the frozen artifact contract table), `skills/sdlc-lite/templates/pr.md` (surface `Result` and non-closing acceptance status when PR drafts are enabled), `skills/sdlc-lite/commands/code.md` (section 8.2: target blocking `critical`/`major` `R-NN` and code-routed blocking `P-NN` in `corrections <target>`, fixing `minor` `R-NN` only when explicitly named by ID), `skills/sdlc-lite/SKILL.md`, `README.md`, and `docs/index.html`.
- **Out of scope:**
  - Automating `review` or `sdlc check`/`sdlc state` via Python CLI (deferred to item 007).
  - Rules against leftover tests in `code`/`review` (deferred to item 011).
  - Changing `spec.md`, `plan.md`, `bug.md`, or `execution.md` frozen schemas or `review.md`'s frozen `Status` values (`open | corrections pending | complete`) from items 004 and 005.
  - Requiring a second agent or blocking self-review.
- **Constraints and baseline:**
  - Must remain project-agnostic and multi-agent compatible (Markdown instructions and Git only; see `.sdlc/implementation.md`).
  - Must keep all section headings, header keys, `Status` values, `Result` values (`pass | changes_requested | blocked`), `Self-review` values, severity labels, and structural markers fixed in English; only prose uses the project's configured artifact language.
  - Must preserve the static stage-to-files map in `skills/sdlc-lite/SKILL.md` (item 002) and Review's write boundaries (Review never edits `spec.md`, `plan.md`, `bug.md`, or `execution.md`, and never commits or pushes).
  - **Alignment with SDLC Lite's four values (explicit tradeoffs):**
    - *Effective (gain):* closes the temporary verification gap opened in item 005 by adding an objective verdict (`Result`), severity on findings, out-of-scope diff verification, self-review transparency, and explicit user-acceptance boundary.
    - *Efficient (gain):* consolidating `R-NN` and `P-NN` into a single top-level `Result` gives both humans and downstream tooling (item 007 `sdlc check` / item 012 extension contract) a deterministic verdict without scanning multiple sections.
    - *Economical (watchpoint):* adding a verbose duplicated verdict section at the top of `review.md` would add tokens and drift risk without improving effectiveness; keeping the top-level verdict compact in the header preserves token economy.
    - *Agile (watchpoint):* forcing a full `code` → `review` correction round for trivial/cosmetic observations would add steps without improving effectiveness (see `## Alternatives` for the severity-gating tradeoff).

## Acceptance criteria

- **AC-01 (Approved contract vs. real diff and `execution.md`):** given an approved `spec.md` (with `Approved commit: <C1-short-sha>`, plus `plan.md` when present, or `bug.md` for a bug), an `execution.md`, and Git commits/working tree, when `review` runs, then it compares the approved contract at `<C1-short-sha>` against the actual Git diff (`<Base commit>..HEAD` plus delivery working-tree changes) and `execution.md`, refusing `cancelled` or `blocked` upstream contracts and flagging missing/invalidated `Approved commit` as `Result: blocked`.
- **AC-02 (Top-level `Result` consolidating `R-NN` and `P-NN`):** given any `review.md` written by `review`, when reading the top of the file, then `Result: pass | changes_requested | blocked` appears in the header alongside the frozen `Status: open | corrections pending | complete` field and consolidates both `R-NN` implementation findings and `P-NN` decision/upstream points so the reader knows the verdict without scanning both sections.
- **AC-03 (Findings with severity and deterministic `Result` mapping):** given findings (`R-NN`) and decision/upstream points (`P-NN`), when `review` records them in `review.md`, then every `R-NN` carries an explicit fixed-English `Severity` value, every `P-NN` carries `Classification: blocking | non-blocking` and routing, and `Result` maps deterministically to `blocked` (upstream contract defect / invalidated approval / blocking unverified gate), `changes_requested` (open blocking implementation finding or code-routed blocking `P-NN`), or `pass` (no blocking issues and all applicable gates verified).
- **AC-04 (Out-of-scope change detection):** given a test delivery with a planted change outside the approved scope / declared write paths, when `review` audits the delivery against the approved `spec.md` (`Approved commit`), `execution.md`, and actual Git diff, then `review` detects and reports the out-of-scope change as an `R-NN` finding and sets `Result: changes_requested` (`Status: corrections pending`).
- **AC-05 (Self-review disclosure without inference or context gating):** given any `review` run, when `review.md` is written, then the top of `review.md` records `Self-review: yes | no | unknown` using exact rules: `yes` when `code` and `review` ran in the same session; `no` only when the user explicitly states that another agent implemented the work; and `unknown` in all other cases (since item 005's frozen `execution.md` does not record who implemented it). Review never infers `yes` or `no`, and recording `Self-review` never gates, warns, asks permission, or creates a context-isolation exception.
- **AC-06 (Clean delivery gives `pass` and awaits user acceptance):** given a clean test delivery that satisfies all `AC-XX`, stays within approved scope, and passes applicable verification gates, when `review` runs, then `review.md` records `Result: pass` and `Status: complete` and explicitly states that `pass` does not close or accept the delivery (final acceptance belongs to the user).
- **AC-07 (Frozen contract preservation & security gate):** given the updated skill files and docs, when inspecting `skills/sdlc-lite/guidelines/workflow.md`, `SKILL.md`, `README.md`, and `docs/index.html`, then all item 004/005 frozen paths, `Status` values (`open | corrections pending | complete` for `review.md`), `C1 → C2` rules, 5-field `execution.md` contract, and static `SKILL.md` map remain intact, item 006's `Result: pass | changes_requested | blocked`, `Self-review: yes | no | unknown` (never inferred), and `R-NN` `Severity: critical | major | minor` contract is frozen in `workflow.md`, and `python3 tools/skill-security-gate.py` passes with zero unapproved findings.

## Impacts and verifications

- **Risk triggers:** public contract change (freezes the `review.md` schema extension reserved in item 004 — `Result: pass | changes_requested | blocked`, `Self-review`, `R-NN` `Severity`, and consolidated `Result`↔`Status`↔`R-NN`/`P-NN` mapping — consumed by users, `code corrections`, `pr.md`, item 007's `sdlc` CLI, and item 012's extension contract).
- **Affected files, consumers, and contracts:**
  - `skills/sdlc-lite/commands/review.md` (approved-commit diff comparison, out-of-scope check, `Result` consolidation rules, `R-NN` severity, self-review disclosure, non-closing `pass` rule).
  - `skills/sdlc-lite/templates/review.md` (top-level `Result`, `Self-review`, `Severity` on `R-NN`, explicit user-acceptance notice on `pass`).
  - `skills/sdlc-lite/guidelines/workflow.md` (freeze item 006's `Result`, `Self-review`, and `Severity` markers in the Frozen artifact contract table and remove item 006 from "Planned non-breaking extensions").
  - `skills/sdlc-lite/templates/pr.md` (align PR draft template to reflect `review.md`'s `Result` and non-closing acceptance boundary).
  - `skills/sdlc-lite/commands/code.md` (section 8.2: `corrections <target>` targets open `critical`/`major` `R-NN` findings and code-routed blocking `P-NN`; `minor` advisory findings are fixed only when explicitly requested by ID).
  - `skills/sdlc-lite/SKILL.md`, `README.md`, `docs/index.html` (align public docs and dispatch summary with objective `Result`, `Self-review: yes | no | unknown`, out-of-scope check, and user final acceptance).
  - Consumers: every project using SDLC Lite, plus upcoming items 007 (`sdlc check` / `sdlc list` / `sdlc state`) and 012 (extension contract).
- **Applicable verification gate:** `python3 tools/skill-security-gate.py` (mandatory SkillSpector `2.14.0` static security gate per `.sdlc/project-context.md` and `.sdlc/implementation.md`), manual consistency/link/diff review across all modified files, plus an isolated temporary-repo end-to-end validation running two test deliveries: (1) a delivery with a planted out-of-scope change (expecting `review` to flag it as a `major`/`critical` `R-NN` with `Result: changes_requested`), and (2) a clean delivery (expecting `review` to produce `Result: pass` with explicit user-acceptance notice and accurate `Self-review: yes | no | unknown`).

## Technical decision

- **Decision (2026-12-22):** **Option A — Compact header verdict + 3-level severity (`critical | major | minor`) where `minor` is non-blocking**, with the explicit adjustment that `Self-review` takes three values: **`yes | no | unknown`** (never inferred):
  - `yes`: `code` and `review` ran in the same session.
  - `no`: **only** when the user explicitly informs that another agent implemented the work.
  - `unknown`: all other cases, because `execution.md` frozen in item 005 does not record who implemented it.
  - Top of `review.md` carries `**Source:** ... · **Date:** YYYY-MM-DD · **Status:** open | corrections pending | complete · **Result:** pass | changes_requested | blocked · **Self-review:** yes | no | unknown` plus a compact one-line `**Verdict:**` rollup consolidating `R-NN` and `P-NN` (and stating `awaiting user acceptance` on `pass`).
  - `Result` mapping: `blocked` (open upstream-routed blocking `P-NN`, invalidated approval, or blocked/unrun mandatory gate; `Status: corrections pending`) > `changes_requested` (open `critical`/`major` `R-NN` — including any out-of-scope change — or code-routed blocking `P-NN`; `Status: corrections pending`) > `pass` (zero open `critical`/`major` `R-NN`, zero open blocking `P-NN`, all mandatory gates verified; `Status: complete`, awaiting final user acceptance).
  - `code corrections <target>` targets open `critical`/`major` `R-NN` and code-routed blocking `P-NN`; `minor` `R-NN` is fixed only when explicitly named by ID.
- **Rationale and accepted tradeoffs:** Preserves token economy and avoids section drift across re-audits (Economical, Efficient), eliminates unnecessary `code` → `review` loops for trivial `minor` observations (Agile), keeps all real defects and out-of-scope changes strictly blocking (`major`/`critical`, Effective), and prevents fabricating reviewer independence by defaulting to `unknown` whenever `code` and `review` did not run in the same session and the user did not explicitly confirm another agent. Accepted tradeoff: one-line alignment in `commands/code.md` (section 8.2) and explicit classification rules so real defects are never downgraded to `minor`.

## Alternatives

All primary product decisions for item 006 are locked. Because item 006 freezes the public `review.md` contract consumed by `code corrections`, `pr.md`, and item 007 (`sdlc` CLI), two materially different, viable designs exist for **severity gating and top-level verdict layout**.

### Option cards

#### Option A — Compact header verdict + 3-level severity (`critical | major | minor`) where `minor` is non-blocking

- **Approach:**
  - Keep the top of `review.md` compact in the header (no duplicated `## Verdict` section):
    - Line 1: `**Source:** ... · **Date:** YYYY-MM-DD · **Status:** open | corrections pending | complete · **Result:** pass | changes_requested | blocked · **Self-review:** yes | no | unknown`
    - Line 2 (one-line consolidated summary): `**Verdict:** <concise rollup of open R-NN by severity, open blocking P-NN, and "awaiting user acceptance" on pass>`
  - `R-NN` severity scale: `critical | major | minor`.
    - `critical`: broken acceptance criterion, security/data-integrity defect, failing mandatory gate, or contract regression.
    - `major`: out-of-scope change, violated `observed`/`decided` convention, missing required test/evidence, or incomplete vertical slice.
    - `minor`: small polish, wording, or non-blocking improvement that does not violate any `AC-XX`, scope boundary, or `observed`/`decided` convention.
  - Consolidated `Result` rule:
    - `blocked` (`Status: corrections pending`): any open upstream-routed blocking `P-NN` (including missing/invalidated `Approved commit` or spec/plan/bug contract defect) OR a blocked/unrun mandatory verification gate that prevents accepting the delivery.
    - `changes_requested` (`Status: corrections pending`): no `blocked` condition, and at least one open `critical` or `major` `R-NN` finding (including any out-of-scope change) OR any open code-routed blocking `P-NN`.
    - `pass` (`Status: complete`): zero open `critical`/`major` `R-NN` findings, zero open blocking `P-NN` points, and all mandatory gates verified (open `minor` `R-NN` or `non-blocking` `P-NN` remain visible as advisory notes without forcing another round).
  - `code corrections <target>` targets open `critical`/`major` `R-NN` and code-routed blocking `P-NN`; a `minor` `R-NN` is fixed only when explicitly named by ID.
- **Affected components:** `skills/sdlc-lite/commands/review.md`, `templates/review.md`, `guidelines/workflow.md`, `templates/pr.md`, `commands/code.md`, `SKILL.md`, `README.md`, `docs/index.html`.
- **Estimated code impact:** low
- **Fit to criteria:** meets AC-01 through AC-07. Aligns strongly with **Agile** and **Economical** (no extra `code` → `review` round for trivial `minor` notes, and no duplicated `## Verdict` section inflating tokens) while preserving **Effective** (all defects, AC failures, convention violations, and out-of-scope changes are at least `major` and block `pass`).
- **Benefits:** lowest token footprint in `review.md`; avoids bureaucratic correction loops for cosmetic nits; clean single-line header keys (`Status`, `Result`, `Self-review`) trivial for item 007's `sdlc` CLI to parse; matches `P-NN`'s existing `blocking | non-blocking` distinction.
- **Costs and risks:** requires one small clarification in `commands/code.md` (section 8.2) so `code corrections` skips non-blocking `minor` `R-NN` by default; relies on the reviewer classifying defects honestly as `major`/`critical` rather than downgrading them to `minor`.
- **Constraints or conditions:** out-of-scope changes, unmet `AC-XX`, failing gates, and `observed`/`decided` convention violations must be explicitly defined as `major` or `critical` (never `minor`).
- **Evidence:** `skills/sdlc-lite/commands/review.md`, `skills/sdlc-lite/commands/code.md` (section 8.2), `skills/sdlc-lite/guidelines/workflow.md` (Frozen artifact contract).

#### Option B — Strict zero-open-`R-NN` `pass` (`high | medium | low` all blocking) + dedicated `## Verdict` top section

- **Approach:**
  - Put `**Result:** pass | changes_requested | blocked` and `**Self-review:** yes | no` in the header, plus a dedicated `## Verdict` section at the top of `review.md` (before `## Baseline and limits`) listing every open `R-NN` and `P-NN` ID with its severity/routing and next action.
  - `R-NN` severity scale: `high | medium | low`, where **every** open `R-NN` (including `low`) forces `Result: changes_requested` and `Status: corrections pending`. Only zero open `R-NN` and zero open blocking `P-NN` yields `Result: pass` (`Status: complete`).
  - `commands/code.md` section 8.2 needs zero changes because every open `R-NN` remains blocking.
- **Affected components:** `skills/sdlc-lite/commands/review.md`, `templates/review.md`, `guidelines/workflow.md`, `templates/pr.md`, `SKILL.md`, `README.md`, `docs/index.html`.
- **Estimated code impact:** low
- **Fit to criteria:** meets AC-01 through AC-07; partial fit on SDLC Lite's **Economical** and **Agile** values because (1) duplicating open `R-NN`/`P-NN` items into a `## Verdict` section adds tokens and creates sync drift across re-audits, and (2) making `low` findings block `pass` forces extra `code` → `review` rounds for trivial nits (or pressures reviewers to omit minor observations altogether).
- **Benefits:** completely unambiguous `pass` rule (`0 open R-NN` and `0 open blocking P-NN`); zero change to `commands/code.md`; gives a detailed rollup table right at the top.
- **Costs and risks:** weighs against **Economical** (duplicated content in `## Verdict` + extra round-trips on `low` findings) and **Agile** (more iterations for minor polish); risk of `## Verdict` drifting out of sync with `## Findings` and `## Decision audit` on re-audits.
- **Constraints or conditions:** None.
- **Evidence:** `skills/sdlc-lite/commands/review.md` (line 24), `skills/sdlc-lite/templates/review.md`.

### Viability matrix

| Criterion | Option A | Option B |
|---|---:|---:|
| Top-level `Result` consolidates `R-NN` and `P-NN` without searching two sections (AC-02) | ✓ | ✓ |
| Minimal token spend & zero section duplication / drift across re-audits (Economical, Efficient) | ✓ | ⚠ |
| Avoids extra `code` → `review` rounds for non-blocking minor notes (Agile) | ✓ | ⚠ |
| Zero ambiguity in `pass` threshold (Effective) | ⚠ | ✓ |
| Machine-parseable header keys for item 007 `sdlc` CLI (Efficient) | ✓ | ✓ |

**Legend:** ✓ meets · ✗ does not meet · ⚠ partial or conditional fit. Option cards explain the evidence behind every ⚠ and ✗. No scores or totals.

**Recommendation:** **Option A** (nonbinding). Keeping `Result` and `Self-review` in the header with a compact one-line `Verdict` rollup eliminates duplicated sections and drift (Economical, Efficient), while treating `critical` and `major` (including all out-of-scope changes, AC failures, convention violations, and failing gates) as blocking and `minor` as non-blocking avoids unnecessary `code` → `review` loops for cosmetic nits (Agile). The accepted tradeoff is a one-line alignment in `commands/code.md` (section 8.2) and explicit classification rules so real defects are never downgraded to `minor`.

**Decision requested:** Resolved on 2026-12-22 — **Option A** chosen with `Self-review: yes | no | unknown` (never inferred); see `## Technical decision`.

## Tasks

- **T006-01 — Implement objective `review` verdict, severity, out-of-scope check, `Self-review`, and frozen contract updates.**
  - **Criteria:** AC-01, AC-02, AC-03, AC-04, AC-05, AC-06, AC-07
  - **Write paths:** `skills/sdlc-lite/commands/review.md`, `skills/sdlc-lite/templates/review.md`, `skills/sdlc-lite/guidelines/workflow.md`, `skills/sdlc-lite/templates/pr.md`, `skills/sdlc-lite/commands/code.md`
  - **Acceptance:** given the updated core skill files, when inspecting `commands/review.md`, `templates/review.md`, `guidelines/workflow.md`, `templates/pr.md`, and `commands/code.md`, then `review.md` includes top-level `Result: pass | changes_requested | blocked`, `Self-review: yes | no | unknown` (`yes` when `code` and `review` ran in the same session, `no` only when explicitly stated by the user that another agent implemented, `unknown` otherwise, never inferred and never a context gate/warning/exception), and a one-line `Verdict` summary alongside frozen `Status: open | corrections pending | complete`; `R-NN` records `Severity: critical | major | minor` (with out-of-scope changes, unmet `AC-XX`, failing gates, and `observed`/`decided` convention violations classified as `major` or `critical`, never `minor`); `Result` consolidates `R-NN` and `P-NN` deterministically (`blocked` > `changes_requested` > `pass`); `review` compares the approved contract at `Approved commit` against the real Git diff and `execution.md` including out-of-scope change detection; `pass` explicitly states it does not close or accept the delivery (final acceptance belongs to the user); `code corrections <target>` targets open `critical`/`major` `R-NN` and code-routed blocking `P-NN` while fixing `minor` `R-NN` only when explicitly named by ID; `pr.md` surfaces `Result` and the non-closing acceptance boundary; and `workflow.md` freezes item 006's `Result`, `Self-review`, and `Severity` markers while preserving all item 004/005 frozen invariants.
  - **Test:** grep and structural check verifying `Result: pass | changes_requested | blocked`, `Self-review: yes | no | unknown`, `Severity: critical | major | minor`, `Verdict`, out-of-scope check, and non-closing `pass` rules across `skills/sdlc-lite/{commands/review.md,templates/review.md,guidelines/workflow.md,templates/pr.md,commands/code.md}`, plus confirming item 006 is promoted from "Planned non-breaking extensions" into the frozen contract table in `workflow.md`.
  - **Gate:** `python3 tools/skill-security-gate.py` plus manual diff and cross-file consistency check.

- **T006-02 — Align `SKILL.md`, `README.md`, and `docs/index.html` with objective `review` result.**
  - **Criteria:** AC-02, AC-05, AC-06, AC-07
  - **Write paths:** `skills/sdlc-lite/SKILL.md`, `README.md`, `docs/index.html`
  - **Acceptance:** given the updated router and public documentation, when inspecting `SKILL.md`, `README.md`, and `docs/index.html`, then `review` accurately describes `Result: pass | changes_requested | blocked`, `Self-review: yes | no | unknown` (never inferred), `R-NN` severity (`critical | major | minor`), out-of-scope diff verification against the approved contract (`Approved commit`) and `execution.md`, and that `pass` awaits final user acceptance, while preserving the static stage-to-files map in `SKILL.md` and all frozen contract statements.
  - **Test:** grep and consistency check verifying `Result`, `changes_requested`, `blocked`, `Self-review`, `Severity`, and out-of-scope verification are consistently documented across `skills/sdlc-lite/SKILL.md`, `README.md`, and `docs/index.html`, with no broken links or stale descriptions.
  - **Gate:** `python3 tools/skill-security-gate.py` plus manual diff and link/consistency check.

- **T006-03 — Validate end-to-end `review` on isolated test deliveries (planted out-of-scope change and clean delivery).**
  - **Criteria:** AC-01, AC-03, AC-04, AC-05, AC-06, AC-07
  - **Write paths:** none in repository (isolated temporary Git repo outside the workspace; evidence recorded in `.sdlc/specs/006-review-objective-result/execution.md`)
  - **Acceptance:** given an isolated temporary Git project with an approved `spec.md` (`C1 → C2` committed) and `execution.md`, when running `review` on (1) a test delivery containing a planted out-of-scope file/change outside approved scope/write paths, then `review.md` flags the out-of-scope change as a `major` (or `critical`) `R-NN` finding and records `Result: changes_requested` and `Status: corrections pending` at the top with accurate `Self-review` (`yes | no | unknown`); and when running `review` on (2) a clean delivery with the out-of-scope change removed and all `AC-XX` and checks passing, then `review.md` records `Result: pass`, `Status: complete`, accurate `Self-review`, and explicitly states that `pass` awaits final user acceptance.
  - **Test:** end-to-end walkthrough in a temporary Git repository outside the workspace verifying both scenarios (`changes_requested` on planted out-of-scope change, then `pass` on clean delivery) against `git diff <Base commit>..HEAD`, `Approved commit`, `execution.md`, and the resulting `review.md`.
  - **Gate:** `python3 tools/skill-security-gate.py` and verification that the repository working tree has no leftover temporary files.
