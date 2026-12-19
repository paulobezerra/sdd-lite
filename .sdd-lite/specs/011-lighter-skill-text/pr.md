# docs: deduplicate and tighten SDD Lite skill instructions (011-lighter-skill-text)

## Delivered changes

Deduplicated and tightened 17 Markdown instruction files under `skills/sdd-lite/` (`SKILL.md`, all 10 `commands/*.md`, all 5 `guidelines/*.md`, and `templates/spec.md`) so each stage loads only the instructions it needs without changing workflow behavior, approvals, stage gates, or safety protections:

- **Single source of truth:** Removed command-owned procedures (`Optional project preferences`, `Code execution records`, `Code and subagents`, and verbose branch/PR restatements) from `guidelines/workflow.md` (`-65.4%`), consolidated intra-file repetition in `commands/code.md` (`-40.6%`), and eliminated word-for-word duplication between `commands/spec.md` / `guidelines/specification.md` and `commands/review.md` / `guidelines/review.md`.
- **Leaner stage loads:** Removed `guidelines/quality.md` from `commands/plan.md`'s upfront mandatory read list (retaining a targeted link for task Gate checks), tightened `commands/{feature,init,backlog,bug,refine,autopilot}.md`, `guidelines/{quality,poc}.md`, `SKILL.md`, and `templates/spec.md`.
- **Measured byte reductions (vs. `origin/main` `fc483a6`):**
  - Full skill (`27` Markdown files): `148,416` → `91,450` B (`-38.4%`)
  - `workflow.md + code.md`: `36,822` → `17,432` B (`-52.7%`)
  - `code` stage load: `51,024` → `27,147` B (`-46.8%`)
  - `feature + spec + plan` stage load: `64,194` → `30,589` B (`-52.3%`)
  - `review` stage load: `45,723` → `23,779` B (`-48.0%`)
- **Preserved boundaries:** `skills/sdd-lite/scripts/deliver.py`, `.autopilot/check.py`, `README.md`, `docs/index.html`, `agents/openai.yaml`, and the other 10 templates are untouched.

## Open issues and decisions before merge

None within the audit's limits. See [review.md](review.md) (`**Status:** complete`, audited at `HEAD` `d342d12`) for full evidence and the independent rule-by-rule verification across all 10 invariant groups.

- **Verification limits:** Branch `feature/011-lighter-skill-text` is local-only (not pushed to `origin`). No CI, linter, or formatter exists for this repository. The post-delivery link-shortener end-to-end validation is out of scope for this item.

This draft is preparation text only and conveys neither approval nor publication.

## Verification

- **Current audit runs (2026-12-12, `HEAD` `d342d12`, local Linux container):**
  - `python3 .autopilot/check.py` → **PASSED** (`OK: 17 files, 10 commands`, exit 0).
  - Byte-count comparison (`git show origin/main:<file>` vs. working tree) → **PASSED** (all 17 modified files strictly smaller; `-56,966` B total).
  - `deliver.py` marker check (`**Status:**`, `- **Status:** SUCCESS`, `## Findings`) across templates → **PASSED** (all markers intact).
  - Independent rule-by-rule audit of `git diff origin/main -- skills/sdd-lite/` against all 10 invariant groups in `S011-07` → **PASSED** (0 open `R-NN` findings, 0 `P-NN` decision-audit divergences).
- **Not run / unverified:** Remote push/CI (no CI configured; branch unpushed), consumer host install (`npx skills add ...`), and the separate post-delivery link-shortener validation run.
