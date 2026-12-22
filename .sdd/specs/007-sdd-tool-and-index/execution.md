# Code execution record — 007-sdd-tool-and-index

**ID:** 007-sdd-tool-and-index · **Mode:** direct · **Status:** PENDING

## References

- **Approved commit:** a6441e0 (`plan.md`; `spec.md`: 7870029)
- **Base commit:** 37365a4
- **Delivery commits:**
  - T007-01: none (PENDING)
  - T007-02: none (PENDING)
  - T007-03: none (PENDING)
  - T007-04: none (PENDING)
  - T007-05: none (PENDING)

## Checks

| Task | Command | Result | Exit code | Failure summary |
| --- | --- | --- | --- | --- |
| T007-01 | `python3 -m unittest discover -s tests -v` | pass | 0 | |
| T007-01 | `python3 tools/skill-security-gate.py` | fail | 1 | SkillSpector 2.14.0 reported 2 unapproved MEDIUM findings: `LP3` (`SKILL.md:1`, undeclared permissions) and `AST4` (`scripts/sdd.py:97`, `subprocess` call) |

## Acceptance criteria

- **Covered:** None
- **Pending:** AC-01, AC-02, AC-03, AC-04, AC-05, AC-06, AC-07, AC-08

## Spec deviations

- None

## Pending items

- **T007-01 (upstream deficiency — route to `spec`):** `python3 tools/skill-security-gate.py` (SkillSpector `2.14.0`, `--no-llm`) fails with 2 unapproved MEDIUM findings when `skills/sdd-lite/scripts/sdd.py` is present: (1) `AST4` on `scripts/sdd.py:97` because SkillSpector flags any Python `subprocess` call, which Option A requires to run `git` (`subprocess.run(["git", ...], shell=False)`); and (2) `LP3` on `SKILL.md:1` because SkillSpector requires declared permissions once executable code exists in the skill. Resolving this requires an explicit user/upstream decision: either approve SkillSpector exceptions in `.sdd/project-context.md` (and optionally declare permissions in `skills/sdd-lite/SKILL.md` for `LP3`), or switch `spec.md` from Option A to Option B (CLI outside `skills/sdd-lite/`). Partial `T007-01` implementation (`skills/sdd-lite/scripts/sdd.py` and `tests/test_sdd.py`, 5/5 unit tests passing) remains uncommitted in the working tree because `.githooks/pre-commit` enforces `tools/skill-security-gate.py` on staged `skills/sdd-lite/` files and hooks must not be bypassed.
- **T007-02:** Blocked by T007-01 (PENDING): resolve the SkillSpector `2.14.0` upstream deficiency for `skills/sdd-lite/scripts/sdd.py` and `SKILL.md`.
- **T007-03:** Blocked by T007-02 (PENDING): depends on T007-02 completion.
- **T007-04:** Blocked by T007-03 (PENDING): depends on T007-03 completion.
- **T007-05:** Blocked by T007-03 (PENDING): depends on T007-03 completion.
