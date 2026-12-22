# Task branch creation

Shared by Spec and Bug. Creating a task branch is preparation, not a functional task; use the same branch through the rest of the flow.

At the start of Spec or Bug, before writing `spec.md` or `bug.md`:

1. **Reuse an existing task branch:** When continuing an existing spec or bug whose matching task branch (`feature/NNN-name` for Spec, `fix/NNN-name` for Bug) already exists, reuse that branch instead of creating a new one (do not run `sdd new`).
2. **Preview with `sdd new` (read-only dry-run):** For a new spec or bug, run `python3 <skill-dir>/scripts/sdd.py new <spec|bug> <slug> [--id <NNN>] [--title "<short title>"]` (optionally with `--json`). Without `--apply`, `sdd new` verifies the Git repository and clean working tree, reads the declared integration branch (`origin/<branch>`) from `.sdd/project-context.md`, allocates the next free `NNN` (or validates `--id` against `.sdd/specs/`, `.sdd/bugs/`, and any enabled backlog), and confirms the target folder and branch do not already exist — without writing files or creating branches.
3. **Create branch and scaffold with `--apply`:** Run `python3 <skill-dir>/scripts/sdd.py new <spec|bug> <slug> [--id <NNN>] [--title "<short title>"] --apply`. It fetches the declared `origin/<branch>`, creates `feature/NNN-name` or `fix/NNN-name` from the refreshed `origin/<branch>` tip, scaffolds `spec.md` or `bug.md` with the effective `Branch` recorded, and updates `.sdd/index.md` (for specs).
4. **Stop on refusal:** If `.sdd/project-context.md` does not declare an integration branch, the working tree is dirty, the branch or target path already exists, or `origin` cannot be reached, `sdd new` exits non-zero with zero side effects. Report the exact error and wait for direction; never infer an integration branch from the current checkout or create a branch from a stale local ref.
