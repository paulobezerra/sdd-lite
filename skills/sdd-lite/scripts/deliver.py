"""Deliver ready backlog items in order inside the container. origin is a private bare repository."""
import fcntl, fnmatch, json, os, pathlib, re, shutil, signal, subprocess, sys, tempfile, time

os.umask(0o077)
RUN = pathlib.Path("/workspace/run")
CONFIG_PATH = pathlib.Path(sys.argv[1]).resolve()
CONFIG = json.loads(CONFIG_PATH.read_text())
REPO = pathlib.Path(CONFIG["project"]).resolve()
BASE = CONFIG["integration_branch"]
BASE_REF = f"refs/heads/{BASE}"
TRACKING_REF = f"refs/remotes/origin/{BASE}"
PRIVATE = pathlib.Path(CONFIG["private_remote"]).resolve()
BACKLOG = CONFIG["backlog"]
LOG = pathlib.Path(CONFIG["log"]).resolve()
NOTES = pathlib.Path(CONFIG["state_dir"]).resolve()
ITEMS = [(i["id"], i.get("depends_on", [])) for i in CONFIG["items"]]
ITEM_LIMIT = CONFIG.get("item_limit", 1800)
CALL_LIMIT = CONFIG.get("call_limit", 1200)
TIERS = CONFIG["models"]
RESERVE = CONFIG["reserves"]
SKILL = {"codex": "$sdd-lite", "claude": "/sdd-lite", "agy": "Use the sdd-lite skill: sdd-lite"}
WORKER = CONFIG["workers"]
EXHAUSTED = {}
IDLE = 30
for key in ("ANTHROPIC_API_KEY", "OPENAI_API_KEY", "CODEX_API_KEY", "GEMINI_API_KEY", "GOOGLE_API_KEY"):
    os.environ.pop(key, None)
SCHEMA = {"type": "object", "properties": {"decision": {"enum": ["approve", "revise", "block"]}, "reason": {"type": "string"}, "mechanical": {"type": "boolean"}}, "required": ["decision", "reason", "mechanical"], "additionalProperties": False}
ANSWER = NOTES / "answer.txt"
START = time.time()


class Stop(Exception):
    pass


def log(text):
    line = f"- {time.strftime('%H:%M:%S')} {text}"
    print(line, flush=True)
    with LOG.open("a", encoding="utf-8") as handle:
        handle.write(line + "\n")


def git(*args):
    run = subprocess.run(["git", *args], capture_output=True, text=True)
    if run.returncode:
        raise Stop(f"git {' '.join(args)}: {run.stderr.strip()[:300]}")
    return run.stdout.strip()


def fetch_integration():
    git("fetch", "-q", "--no-tags", "--refmap=", "origin", f"+{BASE_REF}:{TRACKING_REF}")
    return git("rev-parse", TRACKING_REF)


def quota(cli):
    """Lowest remaining percentage among the CLI's five-hour and weekly windows; 0 if unreadable."""
    if EXHAUSTED.get(cli, 0) > time.time():
        return 0
    try:
        if cli == "codex":
            files = sorted(pathlib.Path.home().glob(".codex/sessions/**/*.jsonl"), key=lambda f: f.stat().st_mtime, reverse=True)
            for path in files[:10]:
                for line in reversed(path.read_text().splitlines()):
                    if '"rate_limits"' in line:
                        limits = json.loads(line)["payload"].get("rate_limits") or {}
                        windows = [w for w in (limits.get("primary"), limits.get("secondary")) if w]
                        if windows:
                            return min(100 if w["resets_at"] < time.time() else 100 - w["used_percent"] for w in windows)
            return 0
        command = ["claude", "-p", "/usage"] if cli == "claude" else ["agy", "usage"]
        text = subprocess.run(command, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=90).stdout
        if cli == "claude":
            return 100 - max(int(n) for n in re.findall(r"^Current (?:session|week \(all models\)): (\d+)% used", text, re.M))
        return min(int(n) for n in re.findall(r"^Gemini Models.*?(\d+)%", text, re.M))
    except (OSError, ValueError, KeyError, subprocess.TimeoutExpired):
        return 0


def choose(tier, totals, excluded=()):
    """First model of the tier whose CLI is above its reserve; wait for a quota reset if there is none."""
    if not any((cli, model) not in excluded and model not in excluded for cli, model in TIERS[tier]):
        raise Stop(f"no independent model available for {tier}")
    while True:
        seen = {}
        for cli, model in TIERS[tier]:
            if (cli, model) in excluded or model in excluded:
                continue
            seen[cli] = quota(cli)
            if seen[cli] > RESERVE[cli]:
                return cli, model, seen[cli]
        log(f"  no quota above the reserve {seen}; checking again in 10 minutes")
        time.sleep(600)
        totals["start"] += 600


def process_tree(root):
    parents, names = {}, {}
    for folder in pathlib.Path("/proc").glob("[0-9]*"):
        try:
            pid = int(folder.name)
            parents[pid] = int((folder / "stat").read_text().rsplit(")", 1)[1].split()[1])
            names[pid] = (folder / "cmdline").read_bytes().split(b"\0")
        except (OSError, IndexError, ValueError):
            continue
    descendants = {}
    for pid, name in names.items():
        current = pid
        while current in parents and current != root:
            current = parents[current]
        if current == root:
            descendants[pid] = name
    return descendants


def is_agent(name):
    if not name or not name[0]:
        return False
    executable = pathlib.PurePosixPath(os.fsdecode(name[0])).name.lower()
    script = pathlib.PurePosixPath(os.fsdecode(name[1])).name.lower() if len(name) > 1 else ""
    return executable.startswith(("codex", "claude", "agy")) or (executable in ("node", "nodejs") and script.startswith(("codex", "claude", "agy")))


def received(root):
    """Bytes read by the CLI process tree, excluding its child commands."""
    counts = {}
    for pid, name in process_tree(root).items():
        if pid != root and not is_agent(name):
            continue
        try:
            fields = dict(line.split(":", 1) for line in pathlib.Path(f"/proc/{pid}/io").read_text().splitlines())
            counts[pid] = int(fields["rchar"])
        except (OSError, ValueError, KeyError):
            continue
    return counts


def running_command(root):
    """True while a non-CLI descendant is running a command."""
    return any(pid != root and name and name[0] and not is_agent(name) for pid, name in process_tree(root).items())


def session_of(output_file):
    found = re.search(r'"(?:thread_id|session_id|conversation_id)"\s*:\s*"([^"\\]+)"', output_file.read_text())
    return found[1] if found else None


def terminal_of(cli, output):
    """Return the last terminal event for this connection, or None."""
    terminal = None
    for line in output.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if not isinstance(event, dict):
            continue
        kind = event.get("type", event.get("event"))
        if cli == "codex" and kind in ("turn.completed", "turn.failed"):
            terminal = kind
        elif cli != "codex" and kind in ("result", "turn.completed", "turn.failed", "completed"):
            terminal = "turn.failed" if kind == "turn.failed" or event.get("is_error") else "turn.completed"
    return terminal


def command_for(cli, model, prompt, schema):
    if cli == "codex":
        permission = ["--sandbox", "read-only"] if schema else ["--dangerously-bypass-approvals-and-sandbox"]
        command = ["codex", "exec", "-m", model, "-c", 'model_reasoning_effort="medium"', *permission, "--json", "-o", str(ANSWER)]
        if schema:
            schema_file = NOTES / "schema.json"
            schema_file.write_text(json.dumps(schema))
            command += ["--output-schema", str(schema_file)]
        return command + [prompt]
    if cli == "claude":
        permissions = ["--tools", "Read,Glob,Grep"] if schema else ["--permission-mode", "bypassPermissions"]
        command = ["claude", "-p", prompt, "--model", *model.split(), *permissions, "--output-format", "stream-json", "--verbose"]
        return command + (["--json-schema", json.dumps(schema)] if schema else [])
    if schema:
        prompt += "\n\nReply with only one JSON object that follows this schema: " + json.dumps(schema)
    return ["agy", "-p", prompt, "--model", model, "--dangerously-skip-permissions", "--output-format", "stream-json"]


def resume_command(cli, model, command, session, schema, continuation="Your connection dropped. Continue from where you stopped; do not repeat finished work."):
    if cli == "codex":
        options = command[2:-1]
        if "--sandbox" in options:
            pos = options.index("--sandbox")
            options[pos:pos + 2] = ["-c", 'sandbox_mode="read-only"']
        return ["codex", "exec", "resume", *options, session, continuation]
    if cli == "claude":
        permissions = ["--tools", "Read,Glob,Grep"] if schema else ["--permission-mode", "bypassPermissions"]
        return ["claude", "-p", continuation, "--resume", session, "--model", *model.split(), *permissions, "--output-format", "stream-json", "--verbose"]
    return ["agy", "-p", continuation, "--resume", session, "--model", model, "--dangerously-skip-permissions", "--output-format", "stream-json"]


def call(name, prompt, totals, schema=None, tier="cheap", excluded=(), keep_session=False):
    session_file = NOTES / (re.sub(r"[^a-zA-Z0-9-]+", "-", name) + ".session.json")
    while True:
        if schema:
            excluded = set(excluded) | {tuple(row) for row in TIERS[tier] if row[0] == "agy"}
        saved = json.loads(session_file.read_text()) if session_file.exists() else None
        if saved:
            cli, model = saved["cli"], saved["model"]
            if saved.get("completed") and tier == "top":
                candidates = [m for c, m in TIERS["top"] if c == cli and m not in excluded and (c, m) not in excluded]
                if not candidates:
                    raise Stop(f"{name}: no Top model for saved session CLI")
                model = candidates[0]
            if not saved.get("session"):
                raise Stop(f"{name}: incomplete call has no session ID; cannot safely reopen")
            left_quota = quota(cli)
            if left_quota <= RESERVE[cli]:
                raise Stop(f"{name}: saved session quota unavailable; resume later")
        else:
            cli, model, left_quota = choose(tier, totals, excluded)
        totals.setdefault("models", set()).add((cli, model))
        if name.endswith("feature+spec+plan"):
            authors = totals.setdefault("authors", set())
            authors.add(model)
            totals["authors_file"].write_text(json.dumps(sorted(authors)))
        left = ITEM_LIMIT - (time.time() - totals["start"])
        if left < 60:
            raise Stop("item time limit reached")
        ANSWER.write_text("")
        start = time.time()
        resolved_prompt = prompt.replace("{skill}", SKILL[cli]).replace("{worker}", WORKER[cli]).replace("{medium}", dict(TIERS["medium"]).get(cli, model))
        command = command_for(cli, model, resolved_prompt, schema)
        events, resumed = NOTES / "agent.out", 0
        if saved:
            followup = resolved_prompt if saved.get("completed") else "Your connection dropped. Continue from where you stopped; do not repeat finished work."
            command = resume_command(cli, model, command, saved["session"], schema, followup)
        session_file.write_text(json.dumps({"cli": cli, "model": model, "session": saved.get("session") if saved else None, "completed": False}))
        event_offset = 0
        with events.open("w") as sink:
            run = subprocess.Popen(command, stdout=sink, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, start_new_session=True)
            seen, last = received(run.pid), time.time()
            while run.poll() is None:
                time.sleep(1)
                now = received(run.pid)
                active_session = session_of(events)
                event_text = events.read_bytes()[event_offset:].decode("utf-8", errors="replace")
                if terminal_of(cli, event_text) is not None:
                    try:
                        run.wait(timeout=2)
                    except subprocess.TimeoutExpired:
                        os.killpg(run.pid, signal.SIGTERM)
                        run.wait()
                    break
                if active_session:
                    session_file.write_text(json.dumps({"cli": cli, "model": model, "session": active_session, "completed": False}))
                if any(count > seen.get(pid, 0) for pid, count in now.items()) or running_command(run.pid):
                    seen, last = now, time.time()
                if time.time() - start > min(CALL_LIMIT, left):
                    os.killpg(run.pid, signal.SIGKILL)
                    run.wait()
                    raise Stop(f"{name}: timed out")
                session = session_of(events) if time.time() - last > IDLE else None
                if session and resumed < 5:
                    # The connection is dead. Reopen the same session: its context and work are kept, only the unanswered request is sent again.
                    resumed += 1
                    log(f"{name} [{cli} {model}]: no data and no command for {IDLE}s; same session reopened ({resumed})")
                    os.killpg(run.pid, signal.SIGKILL)
                    run.wait()
                    event_offset = events.stat().st_size
                    fresh_command = command_for(cli, model, prompt.replace("{skill}", SKILL[cli]).replace("{worker}", WORKER[cli]).replace("{medium}", dict(TIERS["medium"]).get(cli, model)), schema)
                    resume = resume_command(cli, model, fresh_command, session, schema)
                    run = subprocess.Popen(resume, stdout=sink, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, start_new_session=True)
                    seen, last = received(run.pid), time.time()
        output = events.read_bytes()[event_offset:].decode("utf-8", errors="replace")
        active_session = session_of(events)
        if active_session:
            session_file.write_text(json.dumps({"cli": cli, "model": model, "session": active_session, "completed": False}))
        seconds = round(time.time() - start)
        answer, value = ANSWER.read_text() if cli == "codex" else output, None
        failed = terminal_of(cli, output) != "turn.completed"
        if cli == "claude":
            try:
                results = [json.loads(line) for line in output.splitlines() if line.startswith("{")]
                result = next(row for row in reversed(results) if row.get("type") == "result")
                answer, value = str(result.get("result") or ""), result.get("structured_output")
            except (ValueError, StopIteration):
                failed = True
        log(f"{name} [{cli} {model}]: {seconds}s, quota {left_quota}% -> {quota(cli)}%")
        totals["seconds"] = totals.get("seconds", 0) + seconds
        totals["calls"] = totals.get("calls", 0) + 1
        if (failed or not answer.strip()) and re.search(r"(usage|rate|session|weekly|5-hour|five-hour) limit|quota|RESOURCE_EXHAUSTED|\b429\b", output[-3000:], re.I):
            log(f"  {cli} ran out of quota; moving to an equivalent model")
            EXHAUSTED[cli] = time.time() + 1800
            if active_session:
                raise Stop(f"{name}: saved session is quota-limited; resume after reset")
            session_file.unlink(missing_ok=True)
            continue
        if failed or not answer.strip():
            raise Stop(f"{name}: incomplete or failed (exit {run.returncode}); saved session: {bool(active_session)}")
        if keep_session:
            if not active_session and not (saved and saved.get("session")):
                raise Stop(f"{name}: completed without a reusable session ID")
            session_file.write_text(json.dumps({"cli": cli, "model": model, "session": active_session or saved["session"], "completed": True}))
        elif session_file.exists():
            session_file.unlink()
        if not schema:
            log("  session completed")
            return None
        if value is None:
            try:
                value = json.loads(answer[answer.index("{"):answer.rindex("}") + 1])
            except ValueError:
                raise Stop(f"{name}: unreadable answer")
        if value.get("decision") not in ("approve", "revise", "block"):
            raise Stop(f"{name}: no decision")
        return value


def status(path):
    found = re.search(r"\*\*Status:\*\* *([^·\n]+)", path.read_text()) if path.exists() else None
    return found[1].strip() if found else "missing"


def code_evidence(folder, tasks):
    execution = folder / "execution.md"
    if not execution.exists():
        return False
    entries = re.split(r"(?m)^## (?=T\d{3}-\d+)", execution.read_text())
    latest = {}
    for entry in entries[1:]:
        match = re.match(r"(T\d{3}-\d+)", entry)
        if match:
            latest[match.group(1)] = entry
    for task in tasks:
        entry = latest.get(task, "")
        commit = re.search(r"\*\*Commit:\*\*\s*`?([0-9a-f]{7,40})", entry)
        if not re.search(r"\*\*Status:\*\*\s*SUCCESS\b", entry) or not commit:
            return False
        if subprocess.run(["git", "merge-base", "--is-ancestor", commit.group(1), "HEAD"]).returncode:
            return False
    return True


def open_findings(path):
    if not path.exists():
        return []
    findings = []
    for line in path.read_text().splitlines():
        match = re.search(r"\*\*([RP]-\d+)\b.*?\*\*Status:\*\*\s*open\b", line, re.I)
        if match and (match.group(1).startswith("R-") or re.search(r"\*\*Classification:\*\*\s*blocking\b", line, re.I)):
            findings.append(match.group(1))
    return findings


def review_complete(path):
    return status(path) == "complete" and not open_findings(path)


def correction_recorded(folder, ids):
    execution = folder / "execution.md"
    if not execution.exists():
        return False
    entries = re.split(r"(?m)^## ", execution.read_text())
    for entry in reversed(entries):
        if not all(re.search(r"\b" + re.escape(finding) + r"\b", entry) for finding in ids):
            continue
        if not re.search(r"\*\*Status:\*\*\s*SUCCESS\b", entry) or not re.search(r"\*\*Kind:\*\*\s*Review correction", entry, re.I):
            continue
        match = re.search(r"\*\*Commit:\*\*\s*`?([0-9a-f]{7,40})", entry)
        if match and subprocess.run(["git", "merge-base", "--is-ancestor", match.group(1), "HEAD"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0:
            return True
    return False


def gate():
    commands = [CONFIG["gate"]]
    for command in commands:
        try:
            run = subprocess.run(command, capture_output=True, text=True, timeout=CALL_LIMIT)
        except (OSError, subprocess.TimeoutExpired):
            return "configured gate unavailable or timed out"
        if run.returncode:
            return f"configured gate failed (exit {run.returncode})"
    return ""


def checkpoint(item):
    """Commit only declared task paths and this item's evidence; leave unsafe changes untouched."""
    folder = pathlib.Path(".specs/features", item)
    plan = folder / "plan.md"
    declared = []
    if plan.exists():
        for line in plan.read_text().splitlines():
            if "**Write paths:**" in line:
                declared.extend(re.findall(r"`([^`]+)`", line))
    backlog = pathlib.Path(BACKLOG).resolve().relative_to(pathlib.Path(REPO).resolve()).as_posix()
    declared += [folder.as_posix(), backlog]
    raw = subprocess.run(["git", "status", "--porcelain=v1", "-z", "--untracked-files=all"], capture_output=True, check=True).stdout
    records = raw.split(b"\0")
    safe, unsafe = [], []
    for record in records:
        if not record:
            continue
        status_code, path = os.fsdecode(record[:2]), os.fsdecode(record[3:])
        if "R" in status_code or "C" in status_code:
            raise Stop("WIP contains a rename or copy; preserve the worktree for inspection")
        parts = pathlib.PurePosixPath(path).parts
        sensitive = any(part.lower().startswith(".env") or part.lower() in ("credentials", "secrets", "logs") or re.search(r"(?i)(?:token|secret|credential|\.pem$|\.key$|\.p12$|\.log$)", part) for part in parts)
        scoped = any(path == target or path.startswith(target.rstrip("/") + "/") or fnmatch.fnmatchcase(path, target) for target in declared)
        if sensitive or not scoped or pathlib.Path(path).is_symlink():
            unsafe.append(path)
        else:
            safe.append(path)
    if unsafe:
        raise Stop("uncommitted paths outside checkpoint scope or sensitive; worktree retained: " + ", ".join(unsafe))
    if safe:
        git("add", "-A", "--", *safe)
        if git("diff", "--cached", "--name-only"):
            git("commit", "-qm", f"wip({item[:3]}): blocked")


def deliver(item, totals):
    number = item[:3]
    branch = f"feature/{item}"
    folder = pathlib.Path(".specs/features", item)
    rules = (f"You run unattended; nobody can answer questions. Backlog item {number} is ready and the owner delegated stage approval to an independent approver. "
             "Follow the approved backlog and project context, record implementation decisions, do not reveal credentials, and use only the isolated private origin. "
             "Local commits are authorized. Keep the local integration branch in place. Never publish to a user remote. ")
    propose = rules + "Never approve your own artifact: leave its Status non-approved. "
    audit = rules + "Set the review Status yourself, following the skill: complete when no finding or blocking point is open. "
    if git("branch", "--list", branch):
        git("switch", "-q", branch)
    paths = [folder / f"{stage}.md" for stage in ("feature", "spec", "plan")]
    if any(status(path) != "approved" for path in paths):
        fetch_integration()
        note = NOTES / f"{number}.txt"
        extra = note.read_text() if note.exists() else ""
        for attempt in (1, 2, 3):
            call(f"{number} feature+spec+plan",
                 f"{{skill}} feature {number}, then spec {number}, then plan {number}\n\n{propose}"
                 "The user explicitly asked for these three commands in this one session: follow the skill's three command files in order and write feature.md, spec.md and plan.md. "
                 "The approval gates between them are waived for this run, because one approver reviews the three together afterwards: continue to the next command with every Status left as proposed. " + extra,
                 totals, tier="top" if attempt == 3 else CONFIG.get("author_tier", "strong"), keep_session=True)
            for path in paths:
                if not path.exists():
                    raise Stop(f"{path} was not created")
            versions = [git("hash-object", str(path)) for path in paths]
            answer = call(f"{number} approver",
                          f"You are the independent read-only approver. Do not run commands that write files or alter Git state. Read feature.md, spec.md and plan.md in {folder}, {BACKLOG} (its Goal and item {number}), .specs/project-context.md, .specs/implementation.md and the skill files the plan touches. Do not edit anything. "
                          "Approve if the three are complete and consistent with each other and with the decided backlog. Choose revise only for concrete defects that would cause a wrong delivery, including a backlog decision left out or process the backlog did not ask for, and list them all; block only if a user decision is indispensable. "
                          "The three are proposed because you approve them together. "
                          "Set mechanical to true only if the whole plan is repetitive or mechanical work that needs no judgment, such as renames or boilerplate.",
                          totals, SCHEMA, "top", excluded=totals["authors"].copy())
            reason = " ".join(answer["reason"].split())
            log(f"  approver verdict: {answer['decision']}; mechanical: {answer['mechanical']}")
            if answer["decision"] == "approve":
                if versions != [git("hash-object", str(path)) for path in paths]:
                    raise Stop("reviewed artifacts changed during approval")
                (NOTES / f"{number}.approval.json").write_text(json.dumps({"versions": versions, "mechanical": answer["mechanical"]}))
                if answer.get("mechanical"):
                    (NOTES / f"{number}.mechanical").touch()
                break
            if answer["decision"] != "revise" or attempt == 3:
                raise Stop("feature, spec and plan not approved")
            extra = "The three artifacts already exist; revise them as the approver asked: " + reason
        for path in paths:
            text, count = re.subn(r"(\*\*Status:\*\* *)[^·\n]*?( *(?:·|\n))", r"\1approved\2", path.read_text(), count=1)
            if count != 1:
                raise Stop(f"{path} has no Status")
            path.write_text(text)
        approval_file = NOTES / f"{number}.approval.json"
        approval = json.loads(approval_file.read_text())
        approval["approved_versions"] = [git("hash-object", str(path)) for path in paths]
        approval_file.write_text(json.dumps(approval))
        if git("branch", "--show-current") != branch:
            raise Stop(f"expected branch {branch}")
        staged = git("diff", "--cached", "--name-only").splitlines()
        allowed = {str(path) for path in paths}
        if any(path not in allowed for path in staged):
            raise Stop("unexpected staged paths before approval commit")
        git("add", "--", *[str(path) for path in paths])
        git("commit", "-qm", f"docs({number}): approve feature, spec and plan")
    approval_file = NOTES / f"{number}.approval.json"
    if not approval_file.exists() or json.loads(approval_file.read_text()).get("approved_versions") != [git("hash-object", str(path)) for path in paths]:
        raise Stop("approved artifacts do not match independent approval record")
    if git("branch", "--show-current") != branch:
        raise Stop(f"expected branch {branch}")
    tasks = set(re.findall(r"(?m)^(?:[-*] |#{2,6} )(?:\*\*|`)?(T\d{3}-\d{2})\b", paths[2].read_text()))
    if not tasks:
        raise Stop("approved plan has no tasks")
    integration_tip = fetch_integration()
    if git("merge-base", "HEAD", integration_tip) != integration_tip:
        before = git("rev-parse", "HEAD")
        merge = subprocess.run(["git", "merge", "--no-edit", integration_tip], capture_output=True, text=True)
        if merge.returncode:
            conflicts = git("diff", "--name-only", "--diff-filter=U")
            git("merge", "--abort")
            raise Stop(f"merge conflict: feature {before}, integration {integration_tip}, paths {conflicts}")
        log(f"  reconciled integration {integration_tip} with {before} -> {git('rev-parse', 'HEAD')}")
        # The combined tree must be audited afresh.
        (NOTES / f"{number}.recheck").touch()
    if not code_evidence(folder, tasks):
        agent = "none" if len(tasks) == 1 else "{worker}"
        call(f"{number} code", f"{{skill}} code all {number} agent={agent}\n\n{rules}This is an autopilot Code session. Finish every task before ending.", totals,
             tier="cheap" if (NOTES / f"{number}.mechanical").exists() else "medium")
    rounds = NOTES / f"{number}.rounds.json"
    progress = json.loads(rounds.read_text()) if rounds.exists() else {"used": 0, "inflight": []}
    if not progress["inflight"]:
        audit_tip = git("rev-parse", "HEAD")
        call(f"{number} review", f"{{skill}} review {number}\n\n{audit} "
             f"Audit the current combined tree at {audit_tip} afresh, including Code acceptance evidence against it; name that commit in review.md. "
             "Report all findings together; do not perform corrections yet.", totals, tier="strong", keep_session=True)
    while True:
        findings = progress["inflight"] or open_findings(folder / "review.md")
        if not findings:
            break
        if not progress["inflight"]:
            if progress["used"] >= 2:
                raise Stop("correction cap reached with open findings: " + ", ".join(findings))
            progress["used"] += 1
            progress["inflight"] = findings
            rounds.write_text(json.dumps(progress))
        if correction_recorded(folder, findings):
            call(f"{number} review", f"{{skill}} review {number}\n\n{audit} "
                 "The previous correction batch was committed. Re-audit the current tree, name its code commit in review.md, and do not start a correction.",
                 totals, tier="strong", keep_session=True)
            progress["inflight"] = []
            rounds.write_text(json.dumps(progress))
            continue
        call(f"{number} review", f"{{skill}} code corrections {number} agent={{worker}}\n\n{audit} "
             f"Correct exactly this round as one batch: {', '.join(findings)}. Use one worker, one check, one commit and one execution entry listing every finding, then re-audit in this session and name the current code commit in review.md. "
             "Use {medium} for the worker if selectable unless redesign requires a stronger worker. Do not start another correction round.",
             totals, tier="top" if progress["used"] == 2 else "strong", keep_session=True)
        if not correction_recorded(folder, findings):
            raise Stop("correction batch lacks a successful committed execution entry")
        progress["inflight"] = []
        rounds.write_text(json.dumps(progress))
    if json.loads(approval_file.read_text()).get("approved_versions") != [git("hash-object", str(path)) for path in paths]:
        raise Stop("approved artifacts changed after independent approval")
    state, failure = status(folder / "review.md"), gate()
    if not code_evidence(folder, tasks):
        failure = "missing Code acceptance evidence"
    if not review_complete(folder / "review.md"):
        failure = "review incomplete or has an open finding or blocking point"
    elif git("rev-parse", "--short=7", "HEAD") not in (folder / "review.md").read_text():
        failure = "review does not identify the current combined commit"
    log(f"  review {state}; gate run by the script: {failure or 'OK'}")
    if failure:
        raise Stop(f"verification incomplete: {failure}")
    if git("branch", "--show-current") != branch:
        raise Stop(f"expected branch {branch}")
    evidence = [str(folder / name) for name in ("review.md", "execution.md", "pr.md") if (folder / name).exists()]
    staged = git("diff", "--cached", "--name-only").splitlines()
    if any(path not in evidence for path in staged):
        raise Stop("unexpected staged paths before review commit")
    if evidence:
        git("add", "--", *evidence)
    if git("diff", "--cached", "--name-only"):
        git("commit", "-qm", f"docs({number}): record review")
    if git("status", "--porcelain"):
        raise Stop("uncommitted files: " + git("status", "--porcelain")[:300])
    if fetch_integration() != integration_tip:
        raise Stop("integration advanced during verification; resume to reconcile and recheck")
    new_tip = git("rev-parse", branch)
    git("-c", "remote.origin.mirror=false", "-c", "push.followTags=false",
        "push", "origin", f"refs/heads/{branch}:{BASE_REF}")
    (NOTES / f"{item}.delivered").write_text(new_tip)
    if CONFIG.get("delivery") == "pr":
        draft = folder / "pr.md"
        log(f"  PR handoff: branch {branch}, integration {BASE}, commit {new_tip}, {'draft ' + str(draft) if draft.exists() else 'summary ' + str(folder / 'review.md')}")


def preflight():
    if CONFIG.get("delivery", "local") not in ("local", "pr"):
        raise Stop("delivery must be local or pr")
    if not pathlib.Path(BACKLOG).is_file() or not pathlib.Path(BACKLOG).resolve().is_relative_to(pathlib.Path(REPO).resolve()):
        raise Stop("backlog must be an in-project file")
    backlog_text = pathlib.Path(BACKLOG).read_text()
    entries = re.findall(r"(?m)^###\s+([0-9]{3}-[a-z0-9-]+)\s*[·—-]\s*`([^`]+)`\s*$", backlog_text)
    ids = [item for item, _ in ITEMS]
    if any(BASE == f"feature/{item}" for item in ids):
        raise Stop("integration branch must differ from the run's feature branches")
    available = [item for item, state in entries if state == "ready" or (state == "feature created" and (NOTES / f"{item[:3]}.authors.json").exists())]
    if ids != [item for item in available if item in ids]:
        raise Stop("items must be ready or resumable and follow backlog order")
    if not ids:
        raise Stop("no ready items configured")
    if len(set(ids)) != len(ids):
        raise Stop("duplicate item IDs")
    order = {name: index for index, (name, _) in enumerate(entries)}
    states = dict(entries)
    for index, (item, dependencies) in enumerate(ITEMS):
        if not re.fullmatch(r"[0-9]{3}-[a-z0-9-]+", item):
            raise Stop(f"invalid item: {item}")
        if any(dep not in order or order[dep] >= order[item] or (dep not in ids[:index] and states[dep] != "delivered") for dep in dependencies):
            raise Stop(f"invalid or unfinished earlier dependency: {item}")
    if not CONFIG.get("gate") or not all(isinstance(x, str) for x in CONFIG["gate"]):
        raise Stop("gate must be an argument list")
    for tier in ("top", "strong", "medium", "cheap"):
        if not TIERS.get(tier):
            raise Stop(f"missing model row {tier}")
        for cli, model in TIERS[tier]:
            if cli not in SKILL or cli not in WORKER or cli not in RESERVE or not shutil.which(cli):
                raise Stop(f"missing CLI, worker or reserve for {cli}")
            if cli == "agy" and "claude" in model.lower():
                raise Stop("Claude through Antigravity is excluded")
    if not any(top[0] in ("codex", "claude") and top[1] not in {row[1] for row in TIERS["strong"]} for top in TIERS["top"]):
        raise Stop("no independent approver model")
    if pathlib.Path(git("rev-parse", "--show-toplevel")) != REPO:
        raise Stop("project path must be the mounted repository root")
    if any(git("remote", "get-url", "--all", *flags, "origin") != str(PRIVATE) for flags in ((), ("--push",))):
        raise Stop("origin must resolve to the private repository for both fetch and push")
    current = git("branch", "--show-current")
    dirty = git("status", "--porcelain")
    resumed = next((item for item in ids if current == f"feature/{item}" and (NOTES / f"{item[:3]}.authors.json").exists()), None)
    if dirty and (not resumed or (NOTES / f"{resumed}.delivered").exists()):
        raise Stop("uncommitted changes outside a feature branch being resumed by this run")
    if not PRIVATE.exists():
        with tempfile.TemporaryDirectory(dir=PRIVATE.parent) as seed:
            bare = pathlib.Path(seed) / "private.git"
            git("init", "--bare", f"--initial-branch={BASE}", str(bare))
            git("--git-dir", str(bare), "fetch", "--no-tags", str(REPO), f"{BASE_REF}:{BASE_REF}")
            bare.rename(PRIVATE)
    if git("--git-dir", str(PRIVATE), "rev-parse", "--is-bare-repository") != "true":
        raise Stop("private origin must be bare")
    fetch_integration()
    if dirty:
        checkpoint(resumed)


def main():
    preflight()
    log("STARTED")
    blocked = []
    for item, needs in ITEMS:
        if (NOTES / f"{item}.delivered").exists() and subprocess.run(["git", "merge-base", "--is-ancestor", (NOTES / f"{item}.delivered").read_text().strip(), TRACKING_REF]).returncode == 0:
            log(f"{item}: already delivered")
            continue
        if any(need in blocked for need in needs):
            log(f"{item}: skipped, depends on {needs}")
            blocked.append(item)
            continue
        authors_file = NOTES / f"{item[:3]}.authors.json"
        authors = set(json.loads(authors_file.read_text())) if authors_file.exists() else set()
        totals = {"start": time.time(), "authors": authors, "authors_file": authors_file}
        log(f"{item}: start")
        try:
            deliver(item, totals)
            result = "DELIVERED"
        except Stop as stop:
            blocked.append(item)
            result = f"BLOCKED, {stop}"
            if git("status", "--porcelain"):
                if git("branch", "--show-current") != f"feature/{item}":
                    raise Stop("uncommitted work outside the current item's feature branch") from stop
                checkpoint(item)
        totals.pop("start")
        totals.pop("models", None)
        totals.pop("authors", None)
        totals.pop("authors_file", None)
        log(f"{item}: {result} {totals}")
    log(f"FINISHED in {(time.time() - START) / 60:.1f} min, blocked: {blocked or 'none'}; integration: {BASE}; delivery: {CONFIG.get('delivery', 'local')}")


if REPO.is_relative_to(RUN) or RUN.is_relative_to(REPO) or any(RUN not in path.parents for path in (CONFIG_PATH, PRIVATE, LOG, NOTES)):
    sys.exit("configuration, private origin and run files must be on the run volume outside the project")
try:
    with (RUN / "sdd-autopilot.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        NOTES.mkdir(parents=True, exist_ok=True)
        os.chdir(REPO)
        main()
except Exception as error:  # the logbook must always say how the run ended
    log(f"FINISHED with an error: {error!r}")
    sys.exit(1)
