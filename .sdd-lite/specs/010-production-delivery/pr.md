# feat: project-specific production delivery (010-production-delivery)

## Delivered changes

- **`refine` (`skills/sdd-lite/commands/refine.md`):** Replaces the binary `Autopilot delivery` (`local`/`pr`) prompt with a project-specific `## Definition of Done` discovery flow (studying how the project is delivered today, never choosing from a fixed list or assuming hosting/CI/CD tools), recording `Done means`, `Pace` (`end-of-run` vs `per-feature`), `Steps`, `Proof`, `On failure`, host-only `Access`, and `Autopilot may do alone`. Checks that delivery and proof means exist and work before marking items `ready`, mounts `.autopilot/delivery.sh` read-only in `.autopilot/compose.yml`, and preserves backward compatibility with legacy `Autopilot delivery: local`/`pr`.
- **Container delivery helpers (`skills/sdd-lite/scripts/deliver.py`):** Adds `--defer-integrate`, `--is-delivered`, `--ready-info`, `--mark-delivered`, and `--delivered-list` (with direct `PRIVATE` ancestry checks and oldest-to-newest ancestry sorting) while preserving existing invocations.
- **Host delivery runner (`skills/sdd-lite/scripts/host-deliver.sh`):** Adds a POSIX `sh` host runner that validates `.autopilot/delivery.sh`, verifies its hash before and after every container call regardless of exit code, enforces `:ro` mounting, keeps host logs/locks outside the git tree, and executes `end-of-run` or `per-feature` delivery with host-only credentials, running `on_failure` and halting immediately if a feature cannot be proved done.
- **Autopilot and public docs (`skills/sdd-lite/commands/autopilot.md`, `skills/sdd-lite/SKILL.md`, `README.md`, `docs/index.html`):** Aligns command instructions, skill index, README, and documentation page with project-specific Definition of Done, delivery pacing, and host-only credentials.
- **Simulation and security suite (`.autopilot/test_delivery.py`):** Adds 6 stdlib simulation tests covering non-hosted `per-feature` delivery, failure rollback & stop, hosted HTTP/squash `per-feature` delivery, `end-of-run` batch/partial-batch/ancestry ordering, credential isolation, and tamper detection.

## Open issues and decisions before merge

- **Open findings:** None (`R-01` resolved and re-audited in [review.md](review.md); Review status is `complete` at `HEAD` `ace02b0`).
- **Verification limits:** Live Docker Compose `:ro` bind-mount enforcement was not run inside the container because Docker is unavailable there; container isolation was verified via local simulation in `.autopilot/test_delivery.py` and static/POSIX check verification. Remote publication was not verified.
- This draft conveys neither approval nor publication.

## Verification

Current checks run on 2026-12-12 at `HEAD` `ace02b0`:
- `python3 .autopilot/check.py`: passed (`OK: 17 files, 10 commands`).
- `sh -n skills/sdd-lite/scripts/host-deliver.sh`: passed.
- 6-case Compose `:ro` mount verification (rejecting commented-out `:ro`, `:rw`, `:ro2`; accepting active `:ro` forms): passed (`ALL_COMPOSE_RO_CASES_PASSED`).
- `python3 .autopilot/test_delivery.py -v`: passed (`Ran 6 tests in 52.855s — OK`, local simulation without Docker).
- PR #12 commits `1976b9b` and `a92aa1d`: audited in [review.md](review.md); no remaining defects found.

Inherited checks from initial audit at `3ccc467` (unchanged files):
- `test -x skills/sdd-lite/scripts/host-deliver.sh`: passed.
- `python3 -m py_compile skills/sdd-lite/scripts/deliver.py .autopilot/test_delivery.py`: passed.

Unverified:
- Live Docker Compose mount enforcement and remote push (environment limits).
