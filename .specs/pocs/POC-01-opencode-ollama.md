# POC-01 — OpenCode + Ollama offline inside isolated container

- **Date:** 2026-12-18
- **Backlog item:** `022-generic-cli-and-routing-graph`
- **Question:** Can `opencode` (`opencode-ai@1.19.6`) running inside the isolated Docker container talk to the host's Ollama (`ornith-1.5:9b`) over the Unix-socket `socat` bridge, discover `sdd-lite`, create/edit a file, run `git commit`, and emit structured JSON events without hanging?
- **Bounds:** Disposable clone `/workspace/run/poc-opencode` on branch `poc-opencode-test`, timeout 90–180s, local Ollama only ($0 cost), no push, cleanup after verification.
- **Result:**
  - **Attempt 1 (FAILED — timeout at 180s):** With `limit: {context: 16384, output: 8192}`, the initial ~11.3k-token prompt triggered OpenCode's automatic compaction agent (`agent=compaction`, `compaction_continue: true`) in an infinite loop.
  - **Attempt 2 (PASSED — 21.3s):** With `limit: {context: 65536, output: 8192}` and `"compaction": {"auto": false}` inside `OPENCODE_CONFIG_CONTENT`, `opencode run --pure --format json --model ollama/ornith-1.5:9b` created `poc-probe.txt` (`opencode-poc-ok`), committed it (`dcd6fc97` → `ec553382`, author `SDD Lite <sdd-lite@example.invalid>`), discovered `sdd-lite`, and exited 0 with clean JSON events (`step_start`, `tool_use`, `text`, `step_finish`).
- **Decision:** **GO.** Use `opencode` + host Ollama (`ornith-1.5:9b`) as the zero-cost offline node. Include optional `env` in the generic CLI declarative contract (`022`), enforce `context >= 65536` + `compaction.auto = false` for OpenCode/Ollama, and start/stop the host-side `socat` bridge (`.autopilot/.ollama/host.sock` → `127.0.0.1:11434`) automatically around container runs.
