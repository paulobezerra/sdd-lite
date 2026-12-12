# feat: add backlog refinement (008)

## Delivered changes

Adds `refine [ID]` for one backlog item or all pending and ready items. The command settles owner decisions and prepares the isolated environment, project gate, subscription CLI probes and model table. The skill, README and documentation site describe the invocation.

## Open issues and decisions before merge

The [review](review.md) is complete. One correction batch fixed bundle ref import, added a credential-file history guard and configured a clone-local identity for Git probes.

## Verification

`python3 .autopilot/check.py` passed (16 files, 9 commands), and `git diff --check origin/main...HEAD` passed. The corrected bundle clone checked out the expected integration commit. Focused Git checks detected a fixture removed from the tip and verified a fresh probe commit. Docker, subscription logins and the link-shortener run are deferred until items 006–009 are delivered. The feature branch was verified locally.
