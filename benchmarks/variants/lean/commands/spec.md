# SDD Lite · Spec

Turn a request into a short, verifiable `spec.md`. Read `.sdd/project-context.md`, `.sdd/implementation.md`, [workflow](../guidelines/workflow.md), and the [template](../templates/spec.md).

1. A small, local defect with no product decision goes to `$sdd-lite bug`: say so and stop.
2. Create the folder and branch: `python3 <skill-dir>/scripts/sdd.py new spec <slug> --apply`. An existing spec is continued instead.
3. Inspect only the files the change touches.
4. Write `spec.md`: `Origin`, `Need`, `Scope`, `Acceptance criteria` (`AC-01`…, observable, covering success, failure, and preserved behavior), `Impacts and verifications` (with the `**Risk triggers:**` line: none, or which of external library swap, data schema change, public contract change, security, irreversible operation), and `## Tasks` (`T<ID>-XX` with `Criteria`, `Write paths`, `Acceptance`, `Test`, `Gate`). Always list the tasks here, in order; no plan is needed. Keep every requirement the user stated, such as the technology to use. Omit sections with nothing to say.
5. A product question you cannot settle goes in `## Open items`, and you ask it. Alternatives are compared only when a risk trigger applies or the user asks. When only an experiment can answer, read [poc](../guidelines/poc.md) and ask before running it.
6. Check once: `python3 <skill-dir>/scripts/sdd.py check <target> --stage spec`. Reply with the link, the decisions you took for the user, and that `code` comes next. Do not commit.
