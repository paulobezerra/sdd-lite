# Code execution record — 018-rename-to-sdlc-lite

**ID:** 018-rename-to-sdlc-lite · **Mode:** direct · **Status:** PENDING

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

**Risk triggers:** public contract change — user chose to proceed

## References

- **Approved commit:** none
- **Base commit:** d910c61
- **Delivery commits:** None
- **Changed files:** None

## Checks

| Task | Command | Result | Exit code | Failure summary |
| --- | --- | --- | --- | --- |

## Acceptance criteria

- **Covered:** None
- **Pending:** None

## Spec deviations

- None
<!-- Or concrete deviations from the approved contract, including implementation-level decisions:
- D-NN — <decision>. Basis: <requirement/task>. Reason: <why>. Alternatives: <considered, or none>. -->

## Pending items

- None
<!-- Or remaining open tasks, blockers, or upstream deficiencies naming the target upstream stage (spec or bug), or upstream-routed P-NN items. -->
