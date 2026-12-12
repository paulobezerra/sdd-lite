"""Deliver ready backlog items in order inside the container. origin is a private bare repository."""
import json, os, pathlib, re, signal, subprocess, sys, time

REPO, LOG = "/workspace/sdd-lite", pathlib.Path("/workspace/delivery.md")
ITEMS = [("006-no-leftover-tests", None), ("007-backlog-command", None), ("008-refine-command", "007-backlog-command"), ("009-autopilot-command", "008-refine-command")]
ITEM_LIMIT, CALL_LIMIT = 30 * 60, 20 * 60
# Same tier = equivalent models. Order = preference; move right when a CLI is at its reserve.
TIERS = {
    "top": [("codex", "gpt-6.3-astra"), ("agy", "gemini-4-carbon-medium"), ("claude", "opus")],
    "strong": [("codex", "gpt-6.2-sol"), ("agy", "gemini-4-neon-medium"), ("claude", "sonnet")],
    "medium": [("codex", "gpt-6.1-terra"), ("agy", "gemini-4-hydrogen-medium"), ("claude", "sonnet --effort low")],
    "cheap": [("codex", "gpt-6-luna"), ("claude", "haiku"), ("agy", "gemini-4-hydrogen-low")],
}
RESERVE = {"codex": 10, "agy": 15, "claude": 35}  # percent of quota never used by the loop; Claude is the user's daily CLI
SKILL = {"codex": "$sdd-lite", "claude": "/sdd-lite", "agy": "Use the sdd-lite skill: sdd-lite"}
WORKER = {"codex": "worker", "claude": "general-purpose", "agy": "none"}
EXHAUSTED = {}
NOTES = pathlib.Path("/workspace/notes")
os.chdir(REPO)
for key in ("ANTHROPIC_API_KEY", "OPENAI_API_KEY", "CODEX_API_KEY"):
    os.environ.pop(key, None)
SCHEMA = {"type": "object", "properties": {"decision": {"enum": ["approve", "revise", "block"]}, "reason": {"type": "string"}, "mechanical": {"type": "boolean"}}, "required": ["decision", "reason", "mechanical"], "additionalProperties": False}
ANSWER = pathlib.Path("/tmp/answer.txt")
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


def choose(tier, totals):
    """First model of the tier whose CLI is above its reserve; wait for a quota reset if there is none."""
    while True:
        seen = {}
        for cli, model in TIERS[tier]:
            seen[cli] = quota(cli)
            if seen[cli] > RESERVE[cli]:
                return cli, model, seen[cli]
        log(f"  no quota above the reserve {seen}; checking again in 10 minutes")
        time.sleep(600)
        totals["start"] += 600


def command_for(cli, model, prompt, schema):
    if cli == "codex":
        command = ["codex", "exec", "-m", model, "-c", 'model_reasoning_effort="medium"', "--dangerously-bypass-approvals-and-sandbox", "--json", "-o", str(ANSWER)]
        if schema:
            pathlib.Path("/tmp/schema.json").write_text(json.dumps(schema))
            command += ["--output-schema", "/tmp/schema.json"]
        return command + [prompt]
    if cli == "claude":
        command = ["claude", "-p", prompt, "--model", *model.split(), "--permission-mode", "bypassPermissions", "--output-format", "json"]
        return command + (["--json-schema", json.dumps(schema)] if schema else [])
    if schema:
        prompt += "\n\nReply with only one JSON object that follows this schema: " + json.dumps(schema)
    return ["agy", "-p", prompt, "--model", model, "--dangerously-skip-permissions"]


def call(name, prompt, totals, schema=None, tier="cheap"):
    while True:
        cli, model, left_quota = choose(tier, totals)
        left = ITEM_LIMIT - (time.time() - totals["start"])
        if left < 60:
            raise Stop("item time limit reached")
        ANSWER.write_text("")
        start = time.time()
        run = subprocess.Popen(command_for(cli, model, prompt.replace("{skill}", SKILL[cli]).replace("{worker}", WORKER[cli]).replace("{medium}", dict(TIERS["medium"])[cli]), schema),
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, stdin=subprocess.DEVNULL, start_new_session=True)
        try:
            output, _ = run.communicate(timeout=min(CALL_LIMIT, left))
        except subprocess.TimeoutExpired:
            os.killpg(run.pid, signal.SIGKILL)
            run.wait()
            raise Stop(f"{name}: timed out")
        seconds = round(time.time() - start)
        answer, value, failed = ANSWER.read_text() if cli == "codex" else output, None, run.returncode != 0
        if cli == "claude":
            try:
                result = json.loads(output)
                answer, value, failed = str(result.get("result")), result.get("structured_output"), failed or result.get("is_error")
            except ValueError:
                failed = True
        log(f"{name} [{cli} {model}]: {seconds}s, quota {left_quota}% -> {quota(cli)}%")
        totals["seconds"] = totals.get("seconds", 0) + seconds
        totals["calls"] = totals.get("calls", 0) + 1
        if (failed or not answer.strip()) and re.search(r"(usage|rate|session|weekly|5-hour|five-hour) limit|quota|RESOURCE_EXHAUSTED|\b429\b", output[-3000:], re.I):
            log(f"  {cli} ran out of quota; moving to an equivalent model")
            EXHAUSTED[cli] = time.time() + 1800
            continue
        if failed or not answer.strip():
            raise Stop(f"{name}: exit {run.returncode}: {output[-400:]}")
        if not schema:
            log("  said: " + " ".join(answer.split())[:300])
            return None
        if value is None:
            try:
                value = json.loads(answer[answer.index("{"):answer.rindex("}") + 1])
            except ValueError:
                raise Stop(f"{name}: unreadable answer: {answer[-200:]}")
        if value.get("decision") not in ("approve", "revise", "block"):
            raise Stop(f"{name}: no decision: {answer[-200:]}")
        return value


def status(path):
    found = re.search(r"\*\*Status:\*\* *([^·\n]+)", path.read_text()) if path.exists() else None
    return found[1].strip() if found else "missing"


def gate():
    commands = [["python3", ".autopilot/check.py"]]
    tests = git("ls-files", "--cached", "--others", "--exclude-standard", "*test_*.py").splitlines()
    commands += [["python3", "-m", "unittest", "discover", "-q", "-s", folder] for folder in sorted({os.path.dirname(t) or "." for t in tests})]
    for command in commands:
        run = subprocess.run(command, capture_output=True, text=True, timeout=600)
        if run.returncode:
            return f"{' '.join(command)} failed: {(run.stdout + run.stderr)[-600:]}"
    return ""


def deliver(item, totals):
    number = item[:3]
    folder = pathlib.Path(".specs/features", item)
    rules = (f"You run unattended; nobody can answer questions. Backlog item {number} is ready: the user already approved its decisions and delegated stage approval to a separate approver. "
             "Decide remaining technical details yourself, choosing the simplest solution and recording it. SDD Lite must stay lite: deliver only what the item asks, in short plain instructions, with no extra process. "
             "This container has no Docker and no user. The user decided that real runs with Docker, logins and a sample project happen after all four items are delivered: record them as a limit, not as a blocking point or finding. "
             "The approach was already proved by running it: reuse the working code and facts in .autopilot/ (Dockerfile, compose.yml, prototype/) and the backlog section 'What was already tried' instead of redesigning or proving them again. Most of the work is writing short Markdown instructions; do not invent test suites. Local commits are authorized. Do only what is requested here. Never push. ")
    propose = rules + "Never approve your own artifact: leave its Status non-approved. "
    audit = rules + "Set the review Status yourself, following the skill: complete when no finding or blocking point is open. "
    branches = git("branch", "--list", f"feature/{number}*", "--format=%(refname:short)").splitlines()
    if branches:
        git("switch", "-q", branches[0])
    paths = [folder / f"{stage}.md" for stage in ("feature", "spec", "plan")]
    if any(status(path) != "approved" for path in paths):
        note = NOTES / f"{number}.txt"
        extra = note.read_text() if note.exists() else ""
        for attempt in (1, 2, 3):
            call(f"{number} feature+spec+plan",
                 f"{{skill}} feature {number}, then spec {number}, then plan {number}\n\n{propose}"
                 "The user explicitly asked for these three commands in this one session: follow the skill's three command files in order and write feature.md, spec.md and plan.md. "
                 "The approval gates between them are waived for this run, because one approver reviews the three together afterwards: continue to the next command with every Status left as proposed. " + extra,
                 totals, tier="top" if attempt == 3 else "strong")
            for path in paths:
                if not path.exists():
                    raise Stop(f"{path} was not created")
            answer = call(f"{number} approver",
                          f"You are the independent approver. Read feature.md, spec.md and plan.md in {folder}, .specs/backlog.md (its Goal and item {number}), .specs/project-context.md, .specs/implementation.md and the skill files the plan touches. Do not edit anything. "
                          "Approve if the three are complete and consistent with each other and with the decided backlog. Choose revise only for concrete defects that would cause a wrong delivery, including a backlog decision left out or process the backlog did not ask for, and list them all; block only if a user decision is indispensable. "
                          "The three are still proposed because you approve them together, and real runs with Docker, logins and a sample project happen after all items are delivered, both by the user's decision; neither is a defect. "
                          "Set mechanical to true only if the whole plan is repetitive or mechanical work that needs no judgment, such as renames or boilerplate.",
                          totals, SCHEMA, "top")
            reason = " ".join(answer["reason"].split())
            log(f"  {answer['decision']}: {reason[:500]}")
            if answer["decision"] == "approve":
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
        branch = git("branch", "--show-current")
        if not branch.startswith(f"feature/{number}"):
            raise Stop(f"unexpected branch {branch}")
        git("add", ".specs")
        git("commit", "-qm", f"docs({number}): approve feature, spec and plan")
    branch = git("branch", "--show-current")
    if not branch.startswith(f"feature/{number}"):
        raise Stop(f"unexpected branch {branch}")
    if git("merge-base", "HEAD", "origin/main") != git("rev-parse", "origin/main"):
        raise Stop(f"{branch} does not start from origin/main")
    if status(folder / "review.md") == "missing":
        call(f"{number} code", f"{{skill}} code all {number} agent={{worker}}\n\n{rules}Finish every task before ending.", totals,
             tier="cheap" if (NOTES / f"{number}.mechanical").exists() else "medium")
    extra = ""
    for attempt in (1, 2):
        call(f"{number} review+corrections",
             f"{{skill}} review {number}\n\n{audit}"
             f"The user explicitly asked to review and correct in this one session: if the audit leaves findings, run `{{skill}} code corrections {number} agent={{worker}}` here and then re-audit, at most two correction rounds. If this CLI lets you choose the model of a subagent, use {{medium}} for the correction workers, unless a finding needs redesign. {extra}",
             totals, tier="top" if attempt == 2 else "strong")
        state, failure = status(folder / "review.md"), gate()
        log(f"  review {state}; gate run by the script: {failure or 'OK'}")
        if state == "complete" and not failure:
            break
        if attempt == 2:
            raise Stop("corrections limit")
        extra = f"The quality gate run by the loop failed and must be fixed: {failure}" if failure else ""
    git("add", ".specs")
    if git("diff", "--cached", "--name-only"):
        git("commit", "-qm", f"docs({number}): record review")
    if git("status", "--porcelain"):
        raise Stop("uncommitted files: " + git("status", "--porcelain")[:300])
    git("switch", "-q", "main")
    git("merge", "-q", "--ff-only", branch)
    git("push", "-q", "origin", "main")
    git("fetch", "-q")


def main():
    log("STARTED")
    blocked = []
    for item, needs in ITEMS:
        if status(pathlib.Path(".specs/features", item, "review.md")) == "complete" and git("branch", "--show-current") == "main":
            log(f"{item}: already delivered")
            continue
        if needs in blocked:
            log(f"{item}: skipped, depends on {needs}")
            blocked.append(item)
            continue
        totals = {"start": time.time()}
        log(f"{item}: start")
        try:
            deliver(item, totals)
            result = "DELIVERED"
        except Stop as stop:
            blocked.append(item)
            result = f"BLOCKED, {stop}"
            if git("status", "--porcelain") and git("branch", "--show-current") != "main":
                git("add", "-A")
                git("commit", "-qm", f"wip({item[:3]}): blocked")
            git("switch", "-q", "main")
        totals.pop("start")
        log(f"{item}: {result} {totals}")
    log(f"FINISHED in {(time.time() - START) / 60:.1f} min, blocked: {blocked or 'none'}")


try:
    main()
except Exception as error:  # the logbook must always say how the run ended
    log(f"FINISHED with an error: {error!r}")
    sys.exit(1)
