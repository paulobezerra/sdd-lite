# SDD Lite · Bug

Diagnose a pinpoint defect into `bug.md`. Read `.sdd/project-context.md`, `.sdd/implementation.md`, [workflow](../guidelines/workflow.md), and the [template](../templates/bug.md).

1. It is pinpoint only when the expected behavior is already clear, the cause is local, and no risk trigger applies (external library swap, data schema change, public contract change, security, irreversible operation). Otherwise recommend `$sdd-lite spec` and stop.
2. Find the root cause with file and line evidence, reading only the suspected area.
3. Create the folder and branch: `python3 <skill-dir>/scripts/sdd.py new bug <slug> --apply`.
4. Fill `bug.md`: problem, reproduction, cause, smallest fix and what must not change, `Open decisions` (when nothing is open, exactly `None`, with nothing after it), and task `B<ID>-01` with its acceptance criterion, a regression test expected to fail before the fix, and the gate.
5. Check once: `python3 <skill-dir>/scripts/sdd.py check <target> --stage bug`. Reply with the cause and that `code` comes next. Do not fix or commit.
