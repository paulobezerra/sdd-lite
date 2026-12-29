# Code execution record — 018-rename-to-sdlc-lite

**ID:** 018-rename-to-sdlc-lite · **Mode:** direct · **Status:** SUCCESS

<!-- Owned by Code (one file per workflow folder; edits here never invalidate upstream approval).
Keep all section headings, header keys, Status values, and structural markers fixed in English; write prose in the project's configured artifact language.
Point to Git commits; never copy diffs or full command outputs, and never record an unrun check as pass.
On subsequent runs (new task, retry, or Review correction), preserve previously listed delivery commits in the References section and previously recorded rows in the Checks section intact (append-only), and update the Acceptance criteria, Spec deviations, and Pending items sections in place to reflect the current state.
When optional subagents (agent=<name>) run, only the session agent updates this file. -->

## Instruction

<!-- Change records and rounds only. One "- **I-NN:**" item per line; an unfilled item fails `sdlc check`. -->

<!-- Round entry on a delivered item, appended at the end of this file under a level-2 heading "Round N — YYYY-MM-DD", then the I-NN items, "**Risk triggers:**", "**Base commit:**", the branch, and notes (rules in guidelines/change.md). -->

- **I-01:** "projeto foi renomeado para sdlc-lite no github, consegue alterar o origin aqui, pegar a ultima versão da main e alterar o nome do projeto em todo lugar que o menciona", then "muda o nome do bagulho todo para sdlc, pasta tudo..." · Expected: every old name, in file names, folders, code, and records, is now sdlc; the old name stays only where it documents the rename · Check: `git grep -i` for the old name returns only CHANGELOG.md and this record, and `git ls-files` has no old name
- **I-02:** "tem que mudar a posição do readme e da pagina publica, pois o projeto não é um concorrente do spec kit nem do openspec, ele é na verdade uma versão mais leve de um sdlc utilizado por uma companhia que necessita de ferramentas para fazer toda govenança do uso de IA gerando artefatos a cada passo do agente" (the user then chose the same goal and values for README, page, and SKILL.md) · Expected: README, page, and SKILL.md present a lightweight SDLC for governing AI use and compare with no other product · Check: `git grep -iE 'spec ?kit|openspec|kiro|market'` in those three files shows only the OpenSpec documentation format of `doc`
- **I-03:** "essa parte de o que fica diferente, deveria estar documentada no changelog ou readme... tem que anotar isso no projeto de alguma forma" · Expected: the project records how to upgrade and what no longer works · Check: README has the upgrade steps and CHANGELOG links to them

**Risk triggers:** public contract change — user chose to proceed

## References

- **Approved commit:** none
- **Base commit:** d910c61
- **Delivery commits:**
  - a0a2ffe: feat(018)!: rename to SDLC Lite and position it as an SDLC for governed AI use
  - 5d0d0ee: docs(018): record execution
  - 61f0aac: docs(018): record how to upgrade from SDD Lite
- **Changed files:**
  - `.githooks/pre-commit`
  - `.sdd/bugs/001-security-audit-findings/bug.md`
  - `.sdd/bugs/002-skill-security-gate/bug.md`
  - `.sdd/implementation.md`
  - `.sdd/specs/001-migrate-sdd-and-remove-legacy/plan.md`
  - `.sdd/specs/002-stage-scoped-rules/plan.md`
  - `.sdd/specs/002-stage-scoped-rules/review.md`
  - `.sdd/specs/003-single-proportional-spec/plan.md`
  - `.sdd/specs/004-states-and-approval/review.md`
  - `.sdd/specs/005-direct-code-minimal-record/review.md`
  - `.sdd/specs/006-review-objective-result/review.md`
  - `.sdd/specs/007-sdd-tool-and-index/plan.md`
  - `.sdd/specs/007-sdd-tool-and-index/pocs/POC-01-install-alert-check.md`
  - `.sdd/specs/007-sdd-tool-and-index/spec.md`
  - `.sdd/specs/009-direct-instruction-risk-gates/spec.md`
  - `.sdd/specs/010-backlog-by-front/plan.md`
  - `.sdd/specs/010-backlog-by-front/spec.md`
  - `.sdlc/backlog/improvements.md`
  - `.sdlc/bugs/001-security-audit-findings/bug.md`
  - `.sdlc/bugs/001-security-audit-findings/execution.md`
  - `.sdlc/bugs/001-security-audit-findings/review.md`
  - `.sdlc/bugs/002-skill-security-gate/bug.md`
  - `.sdlc/bugs/002-skill-security-gate/execution.md`
  - `.sdlc/bugs/002-skill-security-gate/review.md`
  - `.sdlc/changes/018-rename-to-sdlc-lite/execution.md`
  - `.sdlc/implementation.md`
  - `.sdlc/index.md`
  - `.sdlc/project-context.md`
  - `.sdlc/specs/001-migrate-sdlc-and-remove-legacy/execution.md`
  - `.sdlc/specs/001-migrate-sdlc-and-remove-legacy/feature.md`
  - `.sdlc/specs/001-migrate-sdlc-and-remove-legacy/plan.md`
  - `.sdlc/specs/001-migrate-sdlc-and-remove-legacy/review.md`
  - `.sdlc/specs/001-migrate-sdlc-and-remove-legacy/spec.md`
  - `.sdlc/specs/002-stage-scoped-rules/execution.md`
  - `.sdlc/specs/002-stage-scoped-rules/feature.md`
  - `.sdlc/specs/002-stage-scoped-rules/plan.md`
  - `.sdlc/specs/002-stage-scoped-rules/review.md`
  - `.sdlc/specs/002-stage-scoped-rules/spec.md`
  - `.sdlc/specs/003-single-proportional-spec/execution.md`
  - `.sdlc/specs/003-single-proportional-spec/feature.md`
  - `.sdlc/specs/003-single-proportional-spec/plan.md`
  - `.sdlc/specs/003-single-proportional-spec/review.md`
  - `.sdlc/specs/003-single-proportional-spec/spec.md`
  - `.sdlc/specs/004-states-and-approval/execution.md`
  - `.sdlc/specs/004-states-and-approval/plan.md`
  - `.sdlc/specs/004-states-and-approval/review.md`
  - `.sdlc/specs/004-states-and-approval/spec.md`
  - `.sdlc/specs/005-direct-code-minimal-record/execution.md`
  - `.sdlc/specs/005-direct-code-minimal-record/review.md`
  - `.sdlc/specs/005-direct-code-minimal-record/spec.md`
  - `.sdlc/specs/006-review-objective-result/execution.md`
  - `.sdlc/specs/006-review-objective-result/review.md`
  - `.sdlc/specs/006-review-objective-result/spec.md`
  - `.sdlc/specs/007-sdlc-tool-and-index/execution.md`
  - `.sdlc/specs/007-sdlc-tool-and-index/plan.md`
  - `.sdlc/specs/007-sdlc-tool-and-index/pocs/POC-01-install-alert-check.md`
  - `.sdlc/specs/007-sdlc-tool-and-index/review.md`
  - `.sdlc/specs/007-sdlc-tool-and-index/spec.md`
  - `.sdlc/specs/008-stateless-project-context/execution.md`
  - `.sdlc/specs/008-stateless-project-context/review.md`
  - `.sdlc/specs/008-stateless-project-context/spec.md`
  - `.sdlc/specs/009-direct-instruction-risk-gates/execution.md`
  - `.sdlc/specs/009-direct-instruction-risk-gates/plan.md`
  - `.sdlc/specs/009-direct-instruction-risk-gates/review.md`
  - `.sdlc/specs/009-direct-instruction-risk-gates/spec.md`
  - `.sdlc/specs/010-backlog-by-front/execution.md`
  - `.sdlc/specs/010-backlog-by-front/plan.md`
  - `.sdlc/specs/010-backlog-by-front/review.md`
  - `.sdlc/specs/010-backlog-by-front/spec.md`
  - `.sdlc/specs/011-doc-command/execution.md`
  - `.sdlc/specs/011-doc-command/review.md`
  - `.sdlc/specs/011-doc-command/spec.md`
  - `.sdlc/specs/012-no-surplus-tests-rule/execution.md`
  - `.sdlc/specs/012-no-surplus-tests-rule/review.md`
  - `.sdlc/specs/012-no-surplus-tests-rule/spec.md`
  - `.sdlc/specs/013-extension-contract/execution.md`
  - `.sdlc/specs/013-extension-contract/review.md`
  - `.sdlc/specs/013-extension-contract/spec.md`
  - `.sdlc/specs/015-archive-command/execution.md`
  - `.sdlc/specs/015-archive-command/review.md`
  - `.sdlc/specs/015-archive-command/spec.md`
  - `.sdlc/specs/016-mechanical-sdlc-files/execution.md`
  - `.sdlc/specs/016-mechanical-sdlc-files/review.md`
  - `.sdlc/specs/016-mechanical-sdlc-files/spec.md`
  - `.sdlc/specs/017-when-to-use-plan/execution.md`
  - `.sdlc/specs/017-when-to-use-plan/review.md`
  - `.sdlc/specs/017-when-to-use-plan/spec.md`
  - `CHANGELOG.md`
  - `README.md`
  - `docs/decisions/0001-bundle-the-cli-inside-the-skill.md`
  - `docs/decisions/0002-approve-with-two-local-commits.md`
  - `docs/decisions/0006-record-instruction-changes-in-their-own-folder.md`
  - `docs/decisions/0007-write-the-item-id-back-to-the-backlog.md`
  - `docs/decisions/0008-validate-documentation-in-sdd-check.md`
  - `docs/decisions/0008-validate-documentation-in-sdlc-check.md`
  - `docs/index.html`
  - `docs/specs/approval-and-states.md`
  - `docs/specs/backlog.md`
  - `docs/specs/bug-flow.md`
  - `docs/specs/change-mode.md`
  - `docs/specs/cli-contract.md`
  - `docs/specs/command-dispatch.md`
  - `docs/specs/documentation-site.md`
  - `docs/specs/item-creation.md`
  - `docs/specs/living-documentation.md`
  - `docs/specs/planning.md`
  - `docs/specs/project-init.md`
  - `docs/specs/review.md`
  - `docs/specs/skill-security-gate.md`
  - `docs/specs/specification.md`
  - `docs/specs/task-execution.md`
  - `docs/specs/v1-migration.md`
  - `skills/sdd-lite/agents/openai.yaml`
  - `skills/sdd-lite/commands/bug.md`
  - `skills/sdd-lite/commands/plan.md`
  - `skills/sdd-lite/commands/spec.md`
  - `skills/sdd-lite/guidelines/branching.md`
  - `skills/sdd-lite/guidelines/workflow.md`
  - `skills/sdd-lite/keywords.properties`
  - `skills/sdlc-lite/SKILL.md`
  - `skills/sdlc-lite/agents/openai.yaml`
  - `skills/sdlc-lite/commands/archive.md`
  - `skills/sdlc-lite/commands/backlog.md`
  - `skills/sdlc-lite/commands/bug.md`
  - `skills/sdlc-lite/commands/code.md`
  - `skills/sdlc-lite/commands/doc.md`
  - `skills/sdlc-lite/commands/init.md`
  - `skills/sdlc-lite/commands/plan.md`
  - `skills/sdlc-lite/commands/review.md`
  - `skills/sdlc-lite/commands/spec.md`
  - `skills/sdlc-lite/guidelines/branching.md`
  - `skills/sdlc-lite/guidelines/change.md`
  - `skills/sdlc-lite/guidelines/poc.md`
  - `skills/sdlc-lite/guidelines/quality.md`
  - `skills/sdlc-lite/guidelines/workflow.md`
  - `skills/sdlc-lite/keywords.properties`
  - `skills/sdlc-lite/scripts/sdlc.py`
  - `skills/sdlc-lite/templates/backlog.md`
  - `skills/sdlc-lite/templates/bug.md`
  - `skills/sdlc-lite/templates/capability.md`
  - `skills/sdlc-lite/templates/decision.md`
  - `skills/sdlc-lite/templates/execution.md`
  - `skills/sdlc-lite/templates/implementation.md`
  - `skills/sdlc-lite/templates/plan.md`
  - `skills/sdlc-lite/templates/poc.md`
  - `skills/sdlc-lite/templates/pr.md`
  - `skills/sdlc-lite/templates/project-context.md`
  - `skills/sdlc-lite/templates/review.md`
  - `skills/sdlc-lite/templates/spec.md`
  - `tests/test_sdlc.py`
  - `tools/README.md`
  - `tools/migrate-v1.py`
  - `tools/skill-security-gate.py`

## Checks

| Task | Command | Result | Exit code | Failure summary |
| --- | --- | --- | --- | --- |
| I-01 | `python3 -m unittest tests/test_sdlc.py` | pass | 0 | |
| I-01 | `git grep -i` and `git ls-files` for the old name | pass | 0 | |
| I-01 | `python3 tools/skill-security-gate.py` | pass | 0 | |
| I-02 | `git grep -iE` for compared products in README, page, and SKILL.md | pass | 0 | |
| I-02 | Visual check of `docs/index.html` in a browser | not run | n/a | |
| I-03 | README upgrade steps, CHANGELOG link, and `skills --help` for `remove` | pass | 0 | |

## Acceptance criteria

- **Covered:** I-01, I-02, I-03
- **Pending:** None

## Spec deviations

- D-01 — Write paths are every tracked file holding the old name, plus the positioning text in README, page, SKILL.md, agent metadata, and CHANGELOG. Basis: I-01, I-02. Reason: the instruction names the whole project. Alternatives: keeping `.sdd/` and `sdd.py`, rejected by the user.
- D-02 — Past records, including approved specs, were renamed too. Basis: I-01. Reason: the user asked for everything. Alternatives: leaving history unchanged.
- D-03 — No fallback reads the old folder or the old path at an `Approved commit`. Basis: I-01. Reason: the project carries no legacy compatibility and has a single user. Alternatives: a fallback in the approval check.

## Pending items

- None
