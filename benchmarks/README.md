# Benchmarks

Compares SDD Lite, Spec Kit, and OpenSpec on the same work, with the same cheap models, one container per run.

| Scenario | Starting code | Request |
|---|---|---|
| `new-application` | a Next.js skeleton | link shortener with SQLite |
| `planted-defect` | dashboard of `vercel/next-learn` (MIT), pinned, plus a statements feature of our own with one defect | a customer complaint |
| `improvement` | the same, without the defect | CSV export of the statements |

## Use

1. `./build.sh` builds the image once, from the dependency manifests and the host's `uv` and `agy` binaries.
2. Save each CLI's login under `~/.cache/sdd-lite-bench/{codex,claude,agy}-login`.
3. `python3 preflight.py <scenario>` uses no model; add `--call` for one minimal call per CLI.
4. `python3 run.py <scenario> <label>` runs the nine cells; name cells as `flow:cli` to run some.

Runs, logs, and generated code stay in `~/.cache/sdd-lite-bench/runs/`, outside the repository.

## Rules of a run

- Each command runs in a clean session; only an approval replies inside the session it approves.
- The starting code has no history; hidden tests and the correct version never enter the run container.
- The network reaches only the model's service. `--open-network <cli>` drops that for one CLI, and the result says so.
- A run is cut at 10 minutes. Judging rebuilds the delivery in a clean container with no network.

## Not yet proven

- `--call` and any real run: that each CLI works through the restricted network, and the Antigravity host list.
- `metrics.py` against real logs, in particular whether Antigravity reports cumulative totals.
- Web search inside Antigravity is not switched off by a flag; only the audit would show it.

## Variant, blind review, and probes

- `python3 run.py <scenario> <label> sdd-lite:<cli> ... --variant lean` runs SDD Lite with `variants/lean/` and `variants/lean.patch` on top, without approval and review stages (POC-04).
- `python3 review.py <label>` reviews every delivery of a label with one reviewer, blind to the framework (POC-05).
- `docker/probe.py` with `scenarios/new-application/probes.cjs` applies the same checks to one link shortener delivery, with no network and no model:
  `docker run --rm --network none -v <delivery>:/ws:ro -v "$PWD":/bench:ro sdd-bench:014 python3 -I /bench/docker/probe.py`
