import json, os, pathlib, re, subprocess, sys, time
os.chdir("/workspace/sample"); os.environ.pop("ANTHROPIC_API_KEY", None)
F = ".specs/features/001-monthly-summary"; LIMIT = 45 * 60; T0 = time.time(); totals = {"s": 0, "in": 0, "cache_read": 0, "out": 0, "calls": 0}
RULES = ("You run unattended; nobody can answer questions. Backlog item 001 is ready: the user already approved its decisions and delegated stage approval to a separate approver. "
         "Never approve your own artifact: leave its Status non-approved. Do only this stage. Never push. ")
def sh(c): return subprocess.run(c, shell=True, capture_output=True, text=True)
def call(name, prompt, schema=None, timeout=1200):
    left = LIMIT - (time.time() - T0)
    if left < 30: sys.exit("STOP: total time limit")
    cmd = ["claude", "-p", prompt, "--model", "sonnet", "--permission-mode", "bypassPermissions", "--output-format", "json"]
    if schema: cmd += ["--json-schema", json.dumps(schema)]
    t = time.time()
    try: p = subprocess.run(cmd, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=min(timeout, left))
    except subprocess.TimeoutExpired: sys.exit(f"STOP: {name} timed out")
    try: r = json.loads(p.stdout)
    except ValueError: sys.exit(f"STOP: {name} no JSON: {p.stdout[-300:]} {p.stderr[-300:]}")
    use = r.get("modelUsage") or {}
    s = time.time() - t; i = sum(m.get("inputTokens", 0) + m.get("cacheCreationInputTokens", 0) for m in use.values())
    c = sum(m.get("cacheReadInputTokens", 0) for m in use.values()); o = sum(m.get("outputTokens", 0) for m in use.values())
    for k, v in (("s", s), ("in", i), ("cache_read", c), ("out", o), ("calls", 1)): totals[k] += v
    print(f"[{name}] {s:.0f}s new_in={i} cache_read={c} out={o} turns={r.get('num_turns')} error={r.get('is_error')} denials={len(r.get('permission_denials') or [])}", flush=True)
    if r.get("is_error"): sys.exit(f"STOP: {name}: {str(r.get('result'))[:500]}")
    return r
SCHEMA = {"type": "object", "properties": {"decision": {"enum": ["approve", "revise", "block"]}, "reason": {"type": "string"}}, "required": ["decision", "reason"]}
def stage(name):
    extra = ""
    for attempt in (1, 2):
        call(name, f"/sdd-lite {name} 001\n\n{RULES}{extra}")
        path = pathlib.Path(F, f"{name}.md")
        if not path.exists(): sys.exit(f"STOP: {path} was not created")
        before = sh("git status --porcelain").stdout
        r = call(f"gate:{name}", f"You are the independent approver. Read {path}, the earlier artifacts beside it, .specs/backlog.md item 001, .specs/project-context.md and .specs/implementation.md. Do not edit anything. "
                 "Approve if it is complete and consistent with the decided backlog. Choose revise only for a concrete defect that would cause a wrong delivery, and block only if a user decision is indispensable.", SCHEMA)
        if sh("git status --porcelain").stdout != before: print("  WARNING: approver changed files")
        d = r.get("structured_output") or {}; print(f"  {d.get('decision')}: {d.get('reason', '')[:350]}", flush=True)
        if d.get("decision") == "approve":
            text, n = re.subn(r"(\*\*Status:\*\*\s*)[^·\n]+", lambda m: m[1] + "approved ", path.read_text(), count=1)
            if n != 1: sys.exit("STOP: no Status field")
            path.write_text(text); sh(f"git add .specs && git commit -qm 'docs(001): approve {name}'"); return
        if d.get("decision") != "revise": sys.exit("STOP: blocked")
        extra = " The approver asked for this revision of the existing artifact: " + d["reason"]
    sys.exit("STOP: revision limit")
for n in ("feature", "spec", "plan"): stage(n)
call("code", f"/sdd-lite code all 001 agent=general-purpose\n\n{RULES}Finish every task before ending.")
gate = sh("python3 -m unittest -q"); print("script gate exit", gate.returncode, gate.stderr.strip().splitlines()[-1:])
call("review", f"/sdd-lite review 001\n\n{RULES}")
review = pathlib.Path(F, "review.md").read_text() if pathlib.Path(F, "review.md").exists() else ""
print("review status:", re.findall(r"\*\*Status:\*\*\s*([^·\n]+)", review)[:3])
print("TOTAL", {k: round(v) for k, v in totals.items()}, "minutes", round((time.time() - T0) / 60, 1))
