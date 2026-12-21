# Task branch creation

Shared by Feature and Bug. Creating a task branch is preparation, not a functional task; use the same branch through the rest of the flow.

At the start of Feature or Bug, after choosing the ID and before writing `feature.md` or `bug.md`:

1. **Check workspace state:** Inspect the current branch and workspace state before switching branches so you do not mix another task's changes.
2. **Reuse an existing task branch:** If the matching task branch already exists (`feature/NNN-name` for Feature, `fix/NNN-name` for Bug), reuse it instead of creating a new one.
3. **Verify the declared integration branch:** Identify the origin integration branch declared in `.sdd/project-context.md`. If it is missing, stop before branch creation and ask the user which origin branch to use; do not infer it from the current checkout.
4. **Refresh `origin` before branching:** Refresh the declared remote-tracking ref from `origin` (for example, fetch the declared branch) and create the new local branch (`feature/NNN-name` or `fix/NNN-name`) from the resulting current `origin/<branch>` tip. If the remote cannot be reached, do not create the branch from a potentially stale local ref; report the issue and wait for direction.
5. **Record the branch:** Record the effective branch in `feature.md` or `bug.md`, respectively.
