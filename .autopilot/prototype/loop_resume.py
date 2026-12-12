"""Loop probe: deliver the ready backlog items in order, each building on the previous one. Runs inside the container.

origin is /workspace/sample.git, a disposable bare repository inside the container: no real remote is involved.
"""
import json
import os
import pathlib
import re
import subprocess
import sys
import time

os.chdir("/workspace/sample")
os.environ.pop("ANTHROPIC_API_KEY", None)
LOG = pathlib.Path("/workspace/logbook.md")
LIMIT = 40 * 60
START = time.time()
SCHEMA = {"type": "object", "properties": {"decision": {"enum": ["approve", "revise", "block"]}, "reason": {"type": "string"}}, "required": ["decision", "reason"], "additionalProperties": False}
ANSWER = pathlib.Path("/tmp/answer.txt")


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


def call(name, prompt, totals, schema=None):
    left = LIMIT - (time.time() - START)
    if left < 60:
        raise Stop("total time limit reached")
    command = ["codex", "exec", "-m", "gpt-6-luna", "--dangerously-bypass-approvals-and-sandbox", "--json", "-o", str(ANSWER)]
    if schema:
        pathlib.Path("/tmp/schema.json").write_text(json.dumps(schema))
        command += ["--output-schema", "/tmp/schema.json"]
    command.append(prompt)
    ANSWER.write_text("")
    start = time.time()
    try:
        run = subprocess.run(command, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=min(900, left))
        events = [json.loads(line) for line in run.stdout.splitlines() if line.startswith("{")]
        answer = ANSWER.read_text()
        result = {"structured_output": json.loads(answer)} if schema else {}
    except subprocess.TimeoutExpired:
        raise Stop(f"{name}: timed out")
    except ValueError:
        raise Stop(f"{name}: unreadable answer: {run.stdout[-200:]} {run.stderr[-200:]}")
    use = [e.get("usage") or {} for e in events if e.get("type") == "turn.completed"]
    cached = sum(m.get("cached_input_tokens", 0) for m in use)
    new = sum(m.get("input_tokens", 0) for m in use) - cached
    out = sum(m.get("output_tokens", 0) for m in use)
    seconds = time.time() - start
    for key, value in (("seconds", seconds), ("new_in", new), ("cached", cached), ("out", out), ("calls", 1)):
        totals[key] = totals.get(key, 0) + round(value)
    log(f"{name}: {seconds:.0f}s, tokens {new} new / {cached} cached / {out} out")
    if run.returncode or not use:
        raise Stop(f"{name}: exit {run.returncode}: {(run.stdout + run.stderr)[-300:]}")
    if not schema:
        log("  said: " + " ".join(answer.split())[:220])
    return result


def deliver(item, totals, resume=False):
    number = item[:3]
    folder = pathlib.Path(".specs/features", item)
    rules = (f"You run unattended; nobody can answer questions. Backlog item {number} is ready: the user already approved its decisions and delegated stage approval to a separate approver. "
             "Do only this stage. Never push. ")
    propose = rules + "Never approve your own artifact: leave its Status non-approved. "
    audit = rules + "Set the review Status yourself, following the skill: complete when no finding or blocking point is open. "
    for stage in () if resume else ("feature", "spec", "plan"):
        extra = ""
        for attempt in (1, 2, 3):
            call(f"{number} {stage}", f"$sdd-lite {stage} {number}\n\n{propose}{extra}", totals)
            path = folder / f"{stage}.md"
            if not path.exists():
                raise Stop(f"{path} was not created")
            answer = call(f"{number} approver/{stage}",
                          f"You are the independent approver. Read {path}, the earlier artifacts beside it, .specs/backlog.md item {number}, .specs/project-context.md and .specs/implementation.md. Do not edit anything. "
                          "Approve if it is complete and consistent with the decided backlog. Choose revise only for a concrete defect that would cause a wrong delivery, and block only if a user decision is indispensable.",
                          totals, SCHEMA).get("structured_output") or {}
            reason = " ".join(answer.get("reason", "").split())
            log(f"  {answer.get('decision')}: {reason[:300]}")
            if answer.get("decision") == "approve":
                break
            if answer.get("decision") != "revise" or attempt == 3:
                raise Stop(f"{stage} not approved")
            extra = "The approver asked for this revision of the existing artifact: " + reason
        text, count = re.subn(r"(\*\*Status:\*\* *)[^·\n]*?( *(?:·|\n))", r"\1approved\2", path.read_text(), count=1)
        if count != 1:
            raise Stop(f"{path} has no Status")
        path.write_text(text)
        git("add", ".specs")
        git("commit", "-qm", f"docs({number}): approve {stage}")
    branch = git("branch", "--show-current")
    if not branch.startswith(f"feature/{number}"):
        raise Stop(f"unexpected branch {branch}")
    base = git("merge-base", "HEAD", "origin/main") == git("rev-parse", "origin/main")
    log(f"  {branch} starts from the current origin/main: {base}")
    if not resume:
        call(f"{number} code", f"$sdd-lite code all {number} agent=worker\n\n{rules}Finish every task before ending.", totals)
    for attempt in (1, 2, 3):
        call(f"{number} review", f"$sdd-lite review {number}\n\n{audit}", totals)
        status = re.search(r"\*\*Status:\*\* *([^·\n]+)", (folder / "review.md").read_text())
        status = status[1].strip() if status else "missing"
        gate = subprocess.run(["python3", "-m", "unittest", "-q"], capture_output=True, text=True)
        log(f"  review {status}; gate run by the script: exit {gate.returncode}")
        if status == "complete" and gate.returncode == 0:
            break
        if attempt == 3:
            raise Stop("corrections limit")
        call(f"{number} corrections", f"$sdd-lite code corrections {number} agent=worker\n\n{rules}", totals)
    integrate(number, branch)


def integrate(number, branch):
    git("add", ".specs")
    if git("status", "--porcelain", "--untracked-files=no"):
        git("commit", "-qm", f"docs({number}): record review")
    git("switch", "-q", "main")
    git("pull", "-q", "--ff-only", "origin", "main")
    git("merge", "-q", "--no-ff", "-m", f"merge {branch}", branch)
    git("push", "-q", "origin", "main")
    git("fetch", "-q")
    log(f"  integrated {branch} into the run's main")


def main():
    log("RESUMED at the review of 002, with the review instruction fixed")
    blocked = set()
    for item, needs in (("002-summary-budget", None), ("003-only-over-budget", "002-summary-budget")):
        if needs in blocked:
            log(f"{item}: skipped, depends on {needs}")
            blocked.add(item)
            continue
        totals = {}
        log(f"{item}: start")
        try:
            deliver(item, totals, resume=item.startswith("002"))
            log(f"{item}: DELIVERED {totals}")
        except Stop as stop:
            blocked.add(item)
            log(f"{item}: BLOCKED, {stop} {totals}")
    log(f"FINISHED in {(time.time() - START) / 60:.1f} min, blocked: {sorted(blocked) or 'none'}")


try:
    main()
except Exception as error:  # the logbook must always say how the run ended
    log(f"FINISHED with an error: {error}")
    sys.exit(1)
