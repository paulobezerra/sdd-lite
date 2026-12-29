# SDLC Lite · Archive

On request only. Take a backlog front, spec, bug, or change record out of the working tree without losing its ID, its references, or its content: `archive <backlog|spec|bug|change> <id|slug>` (for `backlog`, the front name). It is not a step or a gate of any flow, and no other command suggests or runs it. Read `.sdlc/project-context.md` (if `sdlc` refuses because a project file is missing, stop and run `$sdlc-lite init`) and [workflow](../guidelines/workflow.md). One request archives only what it names; never archive in bulk.

## Procedure

1. Ask when the type or the ID or front name is missing. Archiving a single item inside a front does not exist: archive its spec or bug, or the whole front.
2. Preview: `python3 <skill-dir>/scripts/sdlc.py archive <type> <id|slug>` (pass `--base <branch>` when the project context declares none).
3. **Not delivered** (the refusal says so): tell the user what is not delivered and ask whether to archive it anyway. Only on their yes, repeat with `--undelivered`. Never pass it otherwise.
4. **Any other refusal:** report it and stop; do not commit, discard, or move the user's files to get past it. For an existing tag, show the rename commands of the message and run them only if the user asks.
5. Apply: repeat the previewed command with `--apply`. It creates the tag `archive/<type>/<id|slug>` and one local commit that removes the folder (and a spec's `.sdlc/index.md` row) or the front file. The user's request authorizes that commit; ask nothing else.
6. Report the tag, the commit, the push command (the tag must be pushed for other clones to see the reserved ID and the references; never push without an explicit request), and the recovery command. Deleting an unpushed tag can lose the files.

## Recovery

There is no restore command: run the printed `git checkout refs/tags/archive/… -- <path>`, then commit when the user asks. For a spec, `sdlc list --apply` puts its index row back. The tag stays; to archive the item again, follow the rename commands of the refusal.
