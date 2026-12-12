# FEATURE — Project-specific production delivery

**ID:** 010-production-delivery · **Status:** approved · **Date:** 2026-12-12

**Branch:** `feature/010-production-delivery`

## Business need

Done means something different in each project—often merged, deployed, and validated in production rather than sitting in an open pull request. Today, SDD Lite's `refine` offers only a fixed choice between `local` branches and one `pr` per run, and `autopilot` always runs the whole loop before stopping at local branches or a single pull request. Teams whose Definition of Done reaches production (or any other project-specific delivery target) still have to merge, deploy, verify, and recover manually between features.

## Desired outcome

In each project, `refine` studies how the project is delivered today and works out its Definition of Done with the user—never picking from a fixed list—recording what done means, the steps that get there, how to prove it, what to do on failure, what access is needed, and what the autopilot may do alone. `autopilot` then takes ready backlog items all the way to that Definition of Done without interaction: running the full loop and delivering once at the end when done is an open pull request or local branches, or merging, delivering, and validating each feature before starting the next one when done is production.

## Boundaries and context

- **Source backlog item:** [010-production-delivery](../../backlog.md#010-production-delivery--ready).
- **Included:**
  - Updating `refine` to study how the project is currently delivered, settle the project's Definition of Done with the user (meaning of done, delivery steps, verification proof, failure handling, required access, and explicit autopilot authorizations such as merging), and save it in `.specs/project-context.md`.
  - Ensuring `refine` verifies that the means of delivery exist and work before any run, and when something is missing, judges its complexity with the user and suggests adding it as the first backlog item when needed.
  - Updating `autopilot` to follow the project's recorded Definition of Done without interaction, pacing execution accordingly: end-of-run delivery (e.g., local branches or one pull request for the whole run) versus per-feature delivery (each feature merged, delivered, and validated before the next one starts).
  - Enforcing strict safety boundaries: agents never see production credentials, the autopilot performs only what the user authorized in that project's Definition of Done, and if a feature cannot be proved done, the next feature never starts on top of it.
  - Simulating delivery across at least two projects that deliver in different ways—one of them without GitHub Actions or any hosting platform—using the exact same skill text for both.
  - Auditing commits `1976b9b` and `a92aa1d` (merged with PR #12 without a Review, introducing the `Autopilot delivery` text that this feature extends) during the Review stage of this feature.
- **Out of scope:**
  - Hardcoding or assuming any specific hosting provider, CI/CD tool, deployment method, or validation tool (GitHub Actions, Vercel, and similar services may appear only as examples).
  - Running the first real production delivery against the link shortener project (scheduled after this feature is delivered).
  - Adding new SDD Lite commands, parallel workflows, or modifying manual workflows (which continue to work without Docker).
- **Product constraints:**
  - The Definition of Done is always worked out with the user per project, never chosen from a fixed list.
  - Agents inside the isolated container must never have access to production credentials.
  - Existing projects using `Autopilot delivery: local` or `pr` must remain compatible.
  - SDD Lite stays lightweight and project-agnostic; project-specific delivery knowledge lives in the consuming project's `.specs/project-context.md` and `.autopilot/`.

## Success signals

- A user running `refine` on any project is guided through its existing delivery setup and settles a complete, project-specific Definition of Done without being forced into a fixed list of platforms or tools.
- If a project lacks working delivery or verification means, `refine` catches it before any run and helps the user decide whether to build it first as a backlog item.
- Running `autopilot` with an end-of-run Definition of Done (such as local branches or an open pull request) runs the full ready backlog loop and performs delivery once at the end.
- Running `autopilot` with a per-feature Definition of Done (such as production) merges, delivers, and proves each feature done before starting the next feature, without exposing production credentials to agents and without executing unauthorized actions.
- When a feature fails delivery or cannot be proved done, the recorded failure policy runs and the next feature does not start on top of the unproved feature.
- Simulated deliveries in at least two distinct projects—including one with no GitHub Actions and no hosting platform—succeed using the same skill text.
- Review of this feature also audits commits `1976b9b` and `a92aa1d` and resolves any findings.
