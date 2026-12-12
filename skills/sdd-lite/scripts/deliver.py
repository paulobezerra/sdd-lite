"""SDD Lite autopilot: deliver ready backlog items, one after the other, inside the container.

Usage: deliver.py [--check] ITEM[:DEPENDS_ON,...] ...   (run from the project folder)
Configuration: .autopilot/autopilot.json. Run files: $SDD_RUN (default /workspace/run).
`origin` is a private bare repository in the run folder; nothing here reaches the user's remote.
"""
import fcntl
import json
import os
import pathlib
import re
import signal
import subprocess
import sys
import time
import uuid

RUN = pathlib.Path(os.environ.get("SDD_RUN", "/workspace/run"))
PRIVATE, LOG = RUN / "private.git", RUN / "logbook.md"
CONFIG = json.loads(pathlib.Path(".autopilot/autopilot.json").read_text())
BASE, GATE, MODELS, RESERVES = (CONFIG[key] for key in ("integration_branch", "gate", "models", "reserves"))
ITEM_LIMIT, CALL_LIMIT = CONFIG.get("item_minutes", 30) * 60, CONFIG.get("call_minutes", 20) * 60
IDLE = 30  # seconds without service data and without a running command: the connection is dead
FLOW = 1000  # bytes per second; measured: a working model sends 3 to 5 KB every second, an idle connection under 500 bytes
SKILL = {"codex": "$sdd-lite", "claude": "/sdd-lite", "agy": "Use the sdd-lite skill: sdd-lite"}
WORKER = {"codex": "worker", "claude": "general-purpose", "agy": "none"}
API_KEYS = ("ANTHROPIC_API_KEY", "OPENAI_API_KEY", "CODEX_API_KEY", "GEMINI_API_KEY", "GOOGLE_API_KEY")
SCHEMA = {"type": "object", "properties": {"decision": {"enum": ["approve", "revise", "block"]}, "reason": {"type": "string"}, "mechanical": {"type": "boolean"}},
          "required": ["decision", "reason", "mechanical"], "additionalProperties": False}
EXHAUSTED = {}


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


def is_ancestor(older, newer):
    return subprocess.run(["git", "merge-base", "--is-ancestor", older, newer], capture_output=True).returncode == 0


# Models and quota

def quota(cli):
    """Lowest remaining percentage among the CLI's five-hour and weekly windows; None if unreadable."""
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
            return None
        command = ["claude", "-p", "/usage"] if cli == "claude" else ["agy", "usage"]
        text = subprocess.run(command, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=90).stdout
        if cli == "claude":
            return 100 - max(int(n) for n in re.findall(r"^Current (?:session|week \(all models\)): (\d+)% used", text, re.M))
        return min(int(n) for n in re.findall(r"^Gemini Models.*?(\d+)%", text, re.M))
    except (OSError, ValueError, KeyError, subprocess.TimeoutExpired):
        return None


def choose(tier, totals, avoid):
    """The role sets the row and the remaining quota sets the CLI; with no quota left, wait for a reset."""
    row = [tuple(entry) for entry in MODELS[tier] if entry[1] not in avoid]
    if not row:
        raise Stop(f"no model in row {tier} besides the author of the artifact")
    while True:
        seen = {}
        for cli, model in row:
            seen[cli] = 0 if EXHAUSTED.get(cli, 0) > time.time() else quota(cli)
            if seen[cli] is not None and seen[cli] > RESERVES[cli]:
                return cli, model, seen[cli]
        if all(left is None for left in seen.values()):
            raise Stop(f"quota unreadable: {', '.join(seen)}")
        log(f"  no quota above the reserve {seen}; checking again in 10 minutes")
        time.sleep(600)
        totals["start"] += 600


# Agent sessions

def command_for(cli, model, prompt, schema, session, resume):
    if cli == "codex":
        command = ["codex", "exec", *(["resume"] if resume else []), "-m", model, "-c", 'model_reasoning_effort="medium"',
                   "--dangerously-bypass-approvals-and-sandbox", "--json", "-o", str(RUN / "answer.txt")]
        if schema:
            (RUN / "schema.json").write_text(json.dumps(schema))
            command += ["--output-schema", str(RUN / "schema.json")]
        return command + ([session] if resume else []) + [prompt]
    # A model may carry its effort: "sonnet --effort low".
    if cli == "claude":
        command = ["claude", "-p", prompt, "--model", *model.split(), "--permission-mode", "bypassPermissions", "--output-format", "json",
                   "--resume" if resume else "--session-id", session]
    else:
        command = ["agy", *(["--continue"] if resume else []), "-p", prompt, "--model", *model.split(), "--dangerously-skip-permissions", "--output-format", "json"]
    return command + (["--json-schema", json.dumps(schema)] if schema else [])


def received():
    """Bytes the container has received. Only one agent runs at a time, so they are its own."""
    rows = pathlib.Path("/proc/net/dev").read_text().splitlines()[2:]
    return sum(int(row.split(":")[1].split()[0]) for row in rows if row.split(":")[0].strip() != "lo")


def running_command(root):
    """True while the agent has a command (test, build, git) running, read from the process tree."""
    parents, names = {}, {}
    for folder in pathlib.Path("/proc").glob("[0-9]*"):
        try:
            parents[int(folder.name)] = int((folder / "stat").read_text().rsplit(")", 1)[1].split()[1])
            names[int(folder.name)] = (folder / "cmdline").read_bytes().split(b"\0")
        except (OSError, IndexError, ValueError):
            continue
    for pid, name in names.items():
        if not name[0] or re.search(rb"codex|claude|agy", b" ".join(name[:2])):
            continue
        while pid in parents and pid != root:
            pid = parents[pid]
        if pid == root:
            return True
    return False


def run_agent(name, cli, model, prompt, schema, limit):
    """Run one session to its end. A dead connection reopens the same session, which keeps its context and work."""
    events, session, reopened = RUN / "events.txt", str(uuid.uuid4()), 0
    (RUN / "answer.txt").write_text("")
    environment = {key: value for key, value in os.environ.items() if key not in API_KEYS}
    with events.open("w") as sink:
        def start(resume):
            text = "Your connection dropped. Continue from where you stopped; do not repeat finished work." if resume else prompt
            return subprocess.Popen(command_for(cli, model, text, schema, session, resume), stdout=sink, stderr=subprocess.STDOUT,
                                    stdin=subprocess.DEVNULL, start_new_session=True, env=environment)

        def stop():
            os.killpg(run.pid, signal.SIGKILL)
            run.wait()

        run, began, before, alive = start(False), time.time(), received(), time.time()
        while run.poll() is None:
            time.sleep(1)
            now = received()
            if now - before >= FLOW or running_command(run.pid):
                alive = time.time()
            before = now
            if time.time() - began > limit:
                stop()
                raise Stop(f"{name}: time limit reached")
            if time.time() - alive > IDLE:
                if cli == "codex":
                    thread = re.search(r'"thread_id":\s*"([0-9a-f-]+)"', events.read_text())
                    session = thread[1] if thread else None
                stop()
                reopened += 1
                if reopened > 5:
                    return "", "connection lost"
                log(f"{name} [{cli} {model}]: no data and no command for {IDLE}s; session reopened ({reopened})")
                run, before, alive = start(bool(session)), received(), time.time()
    output = events.read_text()
    if cli == "codex":  # finished means the final event arrived, not that the process is gone
        ends = re.findall(r'"type":\s*"(turn\.completed|turn\.failed)"', output)
        return (RUN / "answer.txt").read_text(), "" if ends and ends[-1] == "turn.completed" else output
    try:
        result = json.loads(output[output.rindex("\n{") if "\n{" in output else output.index("{"):])
    except ValueError:
        return "", output or "no output"
    answer = result.get("structured_output") or result.get("result") or result.get("response") or ""
    return answer if isinstance(answer, str) else json.dumps(answer), output if run.returncode or result.get("is_error") else ""


def call(name, prompt, totals, tier, schema=None, avoid=()):
    """Run a session with the row's model and return its answer and the model used."""
    while True:
        cli, model, before = choose(tier, totals, avoid)
        left = ITEM_LIMIT - (time.time() - totals["start"])
        if left < 60:
            raise Stop("item time limit reached")
        medium = dict(map(tuple, MODELS["medium"])).get(cli, model)
        text = prompt.replace("{skill}", SKILL[cli]).replace("{worker}", WORKER[cli]).replace("{medium}", medium)
        began = time.time()
        answer, failure = run_agent(name, cli, model, text, schema, min(CALL_LIMIT, left))
        log(f"{name} [{cli} {model}]: {time.time() - began:.0f}s, quota {before}% -> {quota(cli)}%")
        totals["calls"] = totals.get("calls", 0) + 1
        if failure == "connection lost" or failure and re.search(r"(usage|rate|session|weekly|hour) limit|quota|RESOURCE_EXHAUSTED|\b429\b", failure[-3000:], re.I):
            log(f"  {cli} unavailable; moving to an equivalent model")
            EXHAUSTED[cli] = time.time() + 1800
            continue
        if failure or not answer.strip():
            raise Stop(f"{name}: failed: {failure[-400:]}")
        if not schema:
            log("  said: " + " ".join(answer.split())[:300])
            return answer, model
        try:
            answer = json.loads(answer[answer.index("{"):answer.rindex("}") + 1])
            assert answer["decision"] in ("approve", "revise", "block")
            return answer, model
        except (ValueError, KeyError, AssertionError):
            raise Stop(f"{name}: unreadable decision")


# Delivery

def status(path):
    found = re.search(r"\*\*Status:\*\* *([^·\n]+)", path.read_text()) if path.exists() else None
    return found[1].strip() if found else "missing"


def tasks_of(folder):
    return sorted(set(re.findall(r"\bT\d{3}-\d+\b", (folder / "plan.md").read_text())))


def pending_tasks(folder):
    """Plan tasks whose latest execution entry is not SUCCESS."""
    execution = folder / "execution.md"
    entries = re.split(r"(?m)^#+ (?=T\d{3}-\d+)", execution.read_text())[1:] if execution.exists() else []
    latest = {re.match(r"T\d{3}-\d+", entry)[0]: entry for entry in entries}
    return [task for task in tasks_of(folder) if not re.search(r"\*\*Status:\*\* *`?SUCCESS", latest.get(task, ""))]


def gate():
    try:
        run = subprocess.run(GATE, shell=True, capture_output=True, text=True, timeout=CALL_LIMIT)
    except subprocess.TimeoutExpired:
        return "the quality gate timed out"
    return f"`{GATE}` failed: {(run.stdout + run.stderr)[-600:]}" if run.returncode else ""


def commit(message):
    git("add", "-A")
    if git("diff", "--cached", "--name-only"):
        git("commit", "-qm", message)


def plan(item, folder, rules, totals):
    number, paths = item[:3], [folder / f"{stage}.md" for stage in ("feature", "spec", "plan")]
    authors, extra = set(), "The three artifacts already exist; complete and revise them. " if paths[0].exists() else ""
    for attempt in (1, 2, 3):
        _, author = call(f"{number} feature+spec+plan",
                         f"{{skill}} feature {number}, then spec {number}, then plan {number}\n\n{rules}"
                         "This is the skill's autopilot run: in this one session follow the three command files in order and write feature.md, spec.md and plan.md. "
                         "One approver judges the three together afterwards, so go on to the next command with every Status left as proposed, and never approve your own artifacts. " + extra,
                         totals, "top" if attempt == 3 else CONFIG.get("author_row", "strong"))
        authors.add(author)
        missing = [str(path) for path in paths if not path.exists()]
        if missing:
            raise Stop(f"not created: {', '.join(missing)}")
        written = {path: path.read_text() for path in paths}
        answer, _ = call(f"{number} approver",
                         f"You are the independent approver. Read feature.md, spec.md and plan.md in {folder}, item {number} of the project backlog, .specs/project-context.md, .specs/implementation.md and the files the plan touches. Do not edit anything. "
                         "Approve if the three are complete and consistent with each other and with the decided backlog. Choose revise only for concrete defects that would cause a wrong delivery, including a backlog decision left out or work the backlog did not ask for, and list them all; block only if a user decision is indispensable. "
                         "The three are still proposed because you approve them together; this is not a defect. "
                         "Set mechanical to true only if the whole plan is repetitive work that needs no judgment, such as renames or boilerplate.",
                         totals, "top", SCHEMA, authors)
        for path, text in written.items():  # the approver judges, it does not write
            path.write_text(text)
        reason = " ".join(answer["reason"].split())
        log(f"  {answer['decision']}: {reason[:600]}")
        if answer["decision"] == "approve":
            break
        if answer["decision"] == "block" or attempt == 3:
            raise Stop("feature, spec and plan not approved")
        extra = "The three artifacts already exist; revise them as the approver asked: " + reason
    if answer["mechanical"]:
        (RUN / f"{number}.mechanical").touch()
    for path, text in written.items():
        text, count = re.subn(r"(\*\*Status:\*\* *)[^·\n]*?( *(?:·|\n))", r"\1approved\2", text, count=1)
        if not count:
            raise Stop(f"{path} has no Status")
        path.write_text(text)
    if not git("branch", "--show-current").startswith(f"feature/{number}"):
        raise Stop("the feature branch was not created")
    commit(f"docs({number}): approve feature, spec and plan")


def deliver(item, totals):
    number, folder = item[:3], pathlib.Path(".specs/features", item)
    rules = (f"You run unattended; nobody can answer questions. Backlog item {number} is ready: the user already approved its decisions and delegated stage approval to a separate approver. "
             "Decide the remaining technical details yourself, choosing the simplest solution, and record them. Deliver only what the item asks. "
             "Local commits are authorized; never push. Keep the `**Status:**` field and its values in English. Do only what is requested here. ")
    branch = git("branch", "--list", f"feature/{number}-*", "--format=%(refname:short)").split("\n")[0]
    if branch:
        git("switch", "-q", branch)
        if not is_ancestor(f"origin/{BASE}", "HEAD"):  # other items were delivered while this one was blocked
            try:
                git("merge", "-q", "--no-edit", f"origin/{BASE}")
            except Stop:
                subprocess.run(["git", "merge", "--abort"], capture_output=True)
                raise Stop(f"{branch} conflicts with the delivered items")
    # The approval is this script's own commit; a Status written by an author does not count.
    if not git("log", "--format=%h", "--fixed-strings", f"--grep=docs({number}): approve feature, spec and plan", f"origin/{BASE}..HEAD"):
        plan(item, folder, rules, totals)
    for attempt in (1, 2):
        if not pending_tasks(folder):
            break
        # One task needs no orchestrator, worker or task review: the independent Review follows.
        direct = len(tasks_of(folder)) == 1
        tier = "strong" if attempt == 2 else "cheap" if (RUN / f"{number}.mechanical").exists() else "medium"
        call(f"{number} code", f"{{skill}} code all {number} agent={'none' if direct else '{worker}'}\n\n{rules}Finish every task before ending."
             + (" The plan has a single task: implement it yourself and skip the separate task review." if direct else ""), totals, tier)
    if pending_tasks(folder):
        raise Stop(f"tasks not finished: {', '.join(pending_tasks(folder))}")
    failure = ""
    for attempt in (1, 2):
        call(f"{number} review", f"{{skill}} review {number}\n\n{rules}"
             "Set the review Status yourself, following the skill: complete when no finding or blocking point is open. "
             f"If the audit leaves findings, run `{{skill}} code corrections {number} agent={{worker}}` in this same session and then re-audit. Deliver all the findings as one batch: one worker, one check, one commit and one execution entry that lists them. "
             "If this CLI lets you choose the model of a subagent, use {medium} for that worker unless a finding needs redesign. " + failure,
             totals, "top" if attempt == 2 else "strong")
        state, failure = status(folder / "review.md"), gate()
        log(f"  review {state}; quality gate: {failure or 'OK'}")
        if state == "complete" and not failure:
            break
        if attempt == 2:
            raise Stop("corrections limit reached")
        failure = f"The quality gate run by the script failed and must be fixed: {failure}" if failure else ""
    commit(f"docs({number}): record review")
    git("push", "-q", "origin", f"HEAD:refs/heads/{BASE}")  # fast-forward only
    git("fetch", "-q", "origin")


def prepare(items):
    """Checks before the run, without AI. Returns the problems found."""
    problems = []
    branch, changes = git("branch", "--show-current"), git("status", "--porcelain")
    if changes and not any(branch.startswith(f"feature/{item[:3]}-") for item in items):
        problems.append("the project has uncommitted changes")
    if pathlib.Path(git("remote", "get-url", "origin").removeprefix("file://")) != PRIVATE:
        problems.append(f"origin does not resolve to {PRIVATE}")
    for cli in sorted({entry[0] for row in MODELS.values() for entry in row}):
        if quota(cli) is None:
            problems.append(f"{cli}: quota unreadable; check its login")
    if problems:
        return problems
    if not PRIVATE.exists():
        git("init", "-q", "--bare", "-b", BASE, str(PRIVATE))
    # The base holds the local commits (backlog, setup), the user's remote as last fetched, and the items already delivered here.
    tips = [f"refs/heads/{BASE}", git("rev-parse", f"refs/remotes/origin/{BASE}")]
    if git("--git-dir", str(PRIVATE), "for-each-ref", f"refs/heads/{BASE}"):
        git("fetch", "-q", "origin")
        tips.append(git("rev-parse", f"refs/remotes/origin/{BASE}"))
    newest = next((tip for tip in tips if all(is_ancestor(other, tip) for other in tips)), None)
    if not newest:
        return [f"{BASE}, origin/{BASE} and {PRIVATE} diverged; merge the delivered branches into {BASE}"]
    git("push", "-q", "origin", f"{newest}:refs/heads/{BASE}")
    git("fetch", "-q", "origin")
    failure = gate()
    return [failure] if failure else []


def main():
    arguments = [argument for argument in sys.argv[1:] if argument != "--check"]
    items = {name: [need for need in needs.split(",") if need] for name, _, needs in (argument.partition(":") for argument in arguments)}
    if not items:
        raise Stop("no items given")
    problems = prepare(items)
    if problems or "--check" in sys.argv:
        log("CHECK " + ("; ".join(problems) or "OK"))
        return bool(problems)
    began, blocked = time.time(), []
    log(f"STARTED {', '.join(items)}")
    for item, needs in items.items():
        if git("ls-tree", "--name-only", f"origin/{BASE}", f".specs/features/{item}/review.md"):
            log(f"{item}: already delivered")
            continue
        if set(needs) & set(blocked):
            log(f"{item}: skipped, depends on {', '.join(set(needs) & set(blocked))}")
            blocked.append(item)
            continue
        totals = {"start": time.time()}
        log(f"{item}: start")
        try:
            deliver(item, totals)
            result = "DELIVERED"
        except (Stop, OSError, ValueError, subprocess.SubprocessError) as error:
            blocked.append(item)
            result = f"BLOCKED, {error}"
            if git("branch", "--show-current").startswith(f"feature/{item[:3]}-"):
                commit(f"wip({item[:3]}): blocked")
            elif git("status", "--porcelain"):
                raise Stop(f"{result}; it left uncommitted changes outside its feature branch")
        log(f"{item}: {result} ({(time.time() - totals['start']) / 60:.1f} min, {totals.get('calls', 0)} sessions)")
    log(f"FINISHED in {(time.time() - began) / 60:.1f} min, blocked: {', '.join(blocked) or 'none'}")
    return bool(blocked)


if __name__ == "__main__":
    RUN.mkdir(parents=True, exist_ok=True)
    with (RUN / "lock").open("w") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            sys.exit(main())
        except BlockingIOError:
            sys.exit("another run is active")
        except Exception as error:  # the logbook must always say how the run ended
            log(f"FINISHED with an error: {error}")
            sys.exit(1)
