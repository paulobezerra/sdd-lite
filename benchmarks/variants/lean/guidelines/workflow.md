# SDD Lite workflow

- Project knowledge is in `.sdd/project-context.md` and `.sdd/implementation.md`, created by `init`. They hold stable facts only, never progress. If `sdd` says they are missing, run `init`.
- Artifacts: `.sdd/specs/NNN-name/spec.md` or `.sdd/bugs/NNN-name/bug.md`, then `execution.md` in the same folder. `sdd` creates them; keep their headings, header keys, and `Status` values in English and write prose in the project's language.
- `code` changes implementation files and `execution.md`, never `spec.md` or `bug.md` text. When the code must differ from them, record why in `## Spec deviations`.
- Commit locally only. Never push, deploy, send messages, run destructive operations, or write secrets or real `.env` values into the repository. Verify and report before adding a dependency.
- When the user explicitly asks for something that breaks a rule, say the risk in one line and do it. Never invent a check or a passed test.
