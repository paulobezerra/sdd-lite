"""SDD Lite autopilot: deliver ready backlog items, one after the other, inside the container.

Usage: deliver.py [--check] ITEM[:DEPENDS_ON,...] ...   (run from the project folder)
Configuration: .autopilot/autopilot.json. Run files: $SDD_RUN (default /workspace/run).
`origin` is a private bare repository in the run folder; nothing here reaches the user's remote.
"""
import dataclasses
from datetime import datetime, timezone
import fcntl
import hashlib
import json
import os
import pathlib
import re
import signal
import subprocess
import sys
import time
import tempfile
import threading
import uuid

def guard_migration_layout():
    """Reject incomplete or unexplained legacy layouts before configuration or I/O."""
    marker = os.path.lexists(".sdd-lite-migration.json")
    legacy = os.path.lexists(".specs")
    current = os.path.lexists(".sdd-lite")
    if marker or (legacy and not current):
        print("Migration required or interrupted; run $sdd-lite init.", file=sys.stderr)
        raise SystemExit(1)
    if legacy and current:
        print("Layout collision: both .specs and .sdd-lite exist; resolve the collision before retrying.", file=sys.stderr)
        raise SystemExit(1)


guard_migration_layout()
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import routing  # noqa: E402  (generic CLI contract, graph and quota)
import waves  # noqa: E402  (plan waves and layered dispatch)

RUN = pathlib.Path(os.environ.get("SDD_RUN", "/workspace/run"))
PRIVATE, LOG = RUN / "private.git", RUN / "logbook.md"
try:
    CFG = routing.load_config_file(".autopilot/autopilot.json")  # validated before any dispatch; legacy keys are rejected
except routing.ConfigError as error:
    print(f"configuration error: {error}", file=sys.stderr)
    raise SystemExit(1)
BASE, GATE = CFG.integration_branch, CFG.gate
API_KEYS = ("ANTHROPIC_API_KEY", "OPENAI_API_KEY", "CODEX_API_KEY", "GEMINI_API_KEY", "GOOGLE_API_KEY")
SCHEMA = {"type": "object", "properties": {"decision": {"enum": ["approve", "revise", "block"]}, "reason": {"type": "string"}, "mechanical": {"type": "boolean"}},
          "required": ["decision", "reason", "mechanical"], "additionalProperties": False}
BOOTSTRAP_ITEM = "021-unify-feature-and-spec"  # the v1 release bootstrap item, imported before selection (S021-07)
BOOTSTRAP_BRANCH = f"feature/{BOOTSTRAP_ITEM}"


class Stop(Exception):
    pass


def release_slug(branch):
    """Return the stable release draft folder name for a valid Git branch."""
    if not isinstance(branch, str) or not branch or subprocess.run(
        ["git", "check-ref-format", "--branch", branch], capture_output=True
    ).returncode or subprocess.run(
        ["git", "check-ref-format", "refs/heads/" + branch], capture_output=True
    ).returncode:
        raise Stop("integration_branch must be a valid Git branch")
    name = branch.removeprefix("release/").lower()
    name = re.sub(r"[^a-z0-9._-]+", "-", name).strip(".-")
    slug = "release-" + name
    if not name or len(slug) > 100:
        raise Stop("integration_branch yields an empty or overlong release draft name")
    return slug


RELEASE_SLUG = release_slug(BASE)


def redact(text):
    secrets = [os.environ[key] for key in API_KEYS if os.environ.get(key)]
    secrets += [value for cli in CFG.clis.values() for value in routing.secret_values(cli, os.environ)]
    for value in sorted(set(secrets), key=len, reverse=True):
        text = text.replace(value, "[hidden]")
    return text


def excerpt(text, tail=False):
    clean = redact(" ".join(str(text).split()))
    return clean[-400:] if tail else clean[:400]


LOG_LOCK = threading.Lock()
SNAPSHOT_LOCK = threading.Lock()
SNAPSHOT_STATE = {
    "run_id": os.environ.get("SDD_RUN_ID") or uuid.uuid4().hex,
    "state": "idle",
    "active_item": None,
    "stage": None,
    "wave": None,
    "tasks": [],
    "cli": None,
    "model": None,
}


def _iso_utc(ts):
    return datetime.fromtimestamp(float(ts), tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _quotas_snapshot():
    quotas = {}
    with SCHED:
        readings = dict(READINGS)
    for cli_name in sorted(CFG.clis):
        cli_cfg = CFG.clis[cli_name]
        if cli_cfg.quota is None:
            quotas[cli_name] = {
                "status": "unlimited",
                "remaining_pct": 100,
                "reserve_pct": 0,
                "resets_at": None,
                "sampled_at": None,
            }
            continue
        reading = readings.get(cli_name)
        if reading is None:
            quotas[cli_name] = {
                "status": "unknown",
                "remaining_pct": None,
                "reserve_pct": cli_cfg.quota.reserve,
                "resets_at": None,
                "sampled_at": None,
            }
        else:
            quotas[cli_name] = {
                "status": "ok",
                "remaining_pct": reading.remaining,
                "reserve_pct": cli_cfg.quota.reserve,
                "resets_at": _iso_utc(reading.resets_at) if reading.resets_at is not None else None,
                "sampled_at": _iso_utc(reading.taken_at),
            }
    return quotas


def write_status_snapshot(*, add_task=None, remove_task=None, **updates):
    """Atomically write /workspace/run/status-snapshot.json per the S024-03 schema."""
    with SNAPSHOT_LOCK:
        SNAPSHOT_STATE.update(updates)
        tasks = list(SNAPSHOT_STATE["tasks"])
        if add_task and add_task not in tasks:
            tasks.append(add_task)
        if remove_task and remove_task in tasks:
            tasks.remove(remove_task)
        SNAPSHOT_STATE["tasks"] = tasks
        payload = {
            "version": 1,
            "run_id": SNAPSHOT_STATE["run_id"],
            "state": SNAPSHOT_STATE["state"],
            "updated_at": _iso_utc(time.time()),
            "active_item": SNAPSHOT_STATE["active_item"],
            "stage": SNAPSHOT_STATE["stage"],
            "wave": SNAPSHOT_STATE["wave"],
            "tasks": list(tasks),
            "cli": SNAPSHOT_STATE["cli"],
            "model": SNAPSHOT_STATE["model"],
            "quotas": _quotas_snapshot(),
        }
        RUN.mkdir(parents=True, exist_ok=True)
        fd, tmp_name = tempfile.mkstemp(prefix=".status-snapshot.", dir=str(RUN))
        tmp_path = pathlib.Path(tmp_name)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                json.dump(payload, handle, sort_keys=True)
                handle.write("\n")
                handle.flush()
                os.fsync(handle.fileno())
            os.chmod(tmp_path, 0o600)
            os.replace(tmp_path, RUN / "status-snapshot.json")
        except BaseException:
            tmp_path.unlink(missing_ok=True)
            raise


def log(text):
    line = f"- {time.strftime('%H:%M:%S')} {redact(str(text))}"
    with LOG_LOCK:
        print(line, flush=True)
        with LOG.open("a", encoding="utf-8") as handle:
            handle.write(line + "\n")


def git(*args):
    run = subprocess.run(["git", *args], capture_output=True, text=True)
    if run.returncode:
        detail = excerpt(run.stderr or run.stdout or "")
        raise Stop(f"git {args[0]} failed: {detail}" if detail else f"git {args[0]} failed")
    return run.stdout.strip()


def is_ancestor(older, newer):
    return subprocess.run(["git", "merge-base", "--is-ancestor", older, newer], capture_output=True).returncode == 0


# Scheduling and agent sessions. Every CLI, model, quota and pacing rule comes from the configuration.

SCHED = threading.Lock()  # guards readings, pacing, cooldowns, selection and shared totals
READINGS: dict[str, routing.QuotaReading | None] = {}
COOLDOWN: dict[str, float] = {}
PACER = routing.Pacer(CFG.window_hours)
QUOTA_WORDS = re.compile(r"(usage|rate|session|weekly|hour) limit|quota|reserve \d+% reached|hourly allowance|RESOURCE_EXHAUSTED|\b429\b", re.I)


def item_limit_check(totals):
    limit = routing.timeout_seconds(CFG.item_minutes)
    if limit is not None and time.time() - totals["start"] - totals["waited"] > limit:
        raise Stop("item time limit reached")


def read_cli(name):
    """A fresh quota reading; any failure is an unreadable (None) reading, which fails closed."""
    try:
        return routing.read_quota(CFG.clis[name])
    except Exception as error:  # an unreadable quota blocks selection; it must not crash the run
        log(f"  quota unreadable for {name}: {excerpt(error)}")
        return None


def snapshot():
    """Readings for selection: a cooling-down CLI counts as unreadable; a CLI never read is absent."""
    now = time.time()
    readings = {}
    for name in CFG.clis:
        if COOLDOWN.get(name, 0) > now:
            readings[name] = None
        elif name in READINGS:
            readings[name] = READINGS[name]
    return readings


def choose(level, totals, excluded):
    """Select a node for this complexity; quota reads and pacing waits happen here, as the graph requires."""
    while True:
        with SCHED:
            now = time.time()
            choice = routing.select(CFG, level, snapshot(), PACER, now=now, excluded_models=excluded)
            if choice.needs_reading:
                for name in choice.needs_reading:
                    READINGS[name] = read_cli(name)
                continue
            if choice.node is not None:
                return choice.node
            cooling = any(COOLDOWN.get(name, 0) > now for name in CFG.clis)
            if not choice.waiting and not cooling:
                raise Stop(choice.blocked or "no eligible node")
            reason = "; ".join(choice.reasons) or "cooling down after a quota limit"
        log(f"  waiting for quota or pacing; checking again in {CFG.quota_poll_seconds:g}s: {reason}")
        time.sleep(CFG.quota_poll_seconds)
        with SCHED:
            totals["waited"] += CFG.quota_poll_seconds
        item_limit_check(totals)


def observe(name):
    """Re-read the CLI after a call and charge any drop for pacing; returns the new reading."""
    if CFG.clis[name].quota is None:
        return None
    return update_quota(name, read_cli(name))


def update_quota(name, reading):
    """Publish one quota sample and charge only its new drop, even across concurrent calls."""
    with SCHED:
        previous = READINGS.get(name)
        if reading is None:
            READINGS[name] = None
            return None
        if previous is None or reading.taken_at >= previous.taken_at:
            if previous is not None:
                PACER.observe(name, previous, reading)
            READINGS[name] = reading
        result = READINGS[name]
    write_status_snapshot()
    return result


def describe(reading):
    if reading is None:
        return "unreadable"
    return f"{reading.remaining}%"


def _path(obj, dotted):
    for segment in dotted.split("."):
        if not isinstance(obj, dict) or segment not in obj:
            return None
        obj = obj[segment]
    return obj


def event_pairs(parser, text):
    """(type, detail) for each JSON event line; a missing detail is reported as unavailable, never invented."""
    pairs = []
    if parser.event_type is None:
        return pairs
    for line in text.splitlines():
        try:
            item = json.loads(line)
        except ValueError:
            continue
        kind = _path(item, parser.event_type) if isinstance(item, dict) else None
        if isinstance(kind, str) and kind:
            detail = _path(item, parser.event_detail) if parser.event_detail else None
            pairs.append((kind, detail if isinstance(detail, str) else None))
    return pairs


def run_invocation(inv, cli_name, name, cwd, label, totals):
    """Run one argv without a shell. Returns (failure reason or '', output text).

    Stall detection applies only to CLIs whose parser declares event output: their progress is observable.
    Other CLIs print their reply at the end, so only `call_minutes` bounds them.
    """
    events = RUN / f"call-{uuid.uuid4().hex}.out"
    limit = routing.timeout_seconds(CFG.call_minutes)
    streaming = inv.parser.event_type is not None
    began = last = beat = time.time()
    size, logged, failure = -1, 0, ""
    last_quota_check = began
    with events.open("wb") as sink:
        proc = subprocess.Popen(inv.argv, cwd=cwd, env=inv.env, stdin=subprocess.DEVNULL, stdout=sink,
                                stderr=subprocess.STDOUT, start_new_session=True)

        def kill():
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            proc.wait()

        while True:
            try:
                code = proc.wait(timeout=1)
                failure = "" if code == 0 else f"exit status {code}"
                break
            except subprocess.TimeoutExpired:
                pass
            now = time.time()
            current = events.stat().st_size
            if current != size:
                size, last = current, now
            if streaming:
                pairs = event_pairs(inv.parser, events.read_text(errors="replace"))
                for kind, detail in pairs[logged:]:
                    log(f"  {name} [{label}]: event {kind}: {excerpt(detail) if detail else 'detail unavailable'}")
                logged = len(pairs)
            if limit is not None and now - began > limit:
                kill()
                failure = f"time limit of {CFG.call_minutes} minutes reached"
                break
            try:
                item_limit_check(totals)
            except Stop as error:
                kill()
                failure = str(error)
                break
            if CFG.clis[cli_name].quota is not None and now - last_quota_check >= CFG.quota_poll_seconds:
                last_quota_check = now
                reading = update_quota(cli_name, read_cli(cli_name))
                if reading is None:
                    kill()
                    failure = "quota unreadable during active call"
                    break
                gate = PACER.check(cli_name, CFG.clis[cli_name], reading, now)
                if not gate.allowed:
                    kill()
                    failure = gate.reason
                    break
            if streaming and now - last > CFG.stall_seconds:
                kill()
                failure = f"stalled: no output for {CFG.stall_seconds:g}s"
                break
            if now - beat >= CFG.heartbeat_seconds:
                log(f"{name} [{label}]: running {now - began:.0f}s, {size} bytes of output")
                beat = now
        text = events.read_text(errors="replace")
    events.unlink(missing_ok=True)
    return failure, text


def decode_decision(answer):
    try:
        decision = json.loads(answer[answer.index("{"):answer.rindex("}") + 1])
    except ValueError:
        return None
    if not isinstance(decision, dict) or decision.get("decision") not in ("approve", "revise", "block"):
        return None
    return decision


def call(name, prompt, totals, stage, *, complexity=None, schema=None, avoid=(), session_state=None, cwd=None, tries=1):
    """Run one agent session on a graph node. Failures escalate along configured edges, else retry fresh.

    Returns (answer, model). With `schema`, the answer is the decoded decision object.
    """
    level = complexity if complexity is not None else routing.stage_complexity(CFG, stage)
    excluded, forced, failures = set(avoid), None, 0
    while True:
        item_limit_check(totals)
        if forced is not None:
            node, forced = forced, None
        else:
            node = choose(level, totals, excluded)
        cli = CFG.clis[node.cli]
        before = READINGS.get(node.cli)
        resume = session_state.get("id") if session_state and session_state.get("node") == node.id and cli.resume_command else None
        inv = routing.build_invocation(CFG, node.id, prompt.replace("{skill}", cli.skill_prefix), session=resume, schema=schema, run_dir=RUN)
        label = f"{node.cli} {node.model}"
        log(f"{name} [{label}]: start{' (resumed session)' if resume else ''}, complexity {level}")
        with SCHED:
            totals["calls"] = totals.get("calls", 0) + 1
            if session_state is not None:
                totals.setdefault("authors", set()).add(node.model)
        began = time.time()
        write_status_snapshot(stage=stage, cli=node.cli, model=node.model)
        try:
            failure, output = run_invocation(inv, node.cli, name, cwd, label, totals)
        finally:
            inv.cleanup()
        after = observe(node.cli) if cli.quota is not None else None
        write_status_snapshot(cli=None, model=None)
        log(f"{name} [{label}]: {time.time() - began:.0f}s, quota {describe(before)} -> {describe(after)}")
        answer = ""
        if not failure:
            try:
                parsed = routing.parse_output(inv.parser, output)
                answer = parsed.reply
                if parsed.session_id and session_state is not None:
                    session_state.update(node=node.id, id=parsed.session_id)
            except routing.ParseError as error:
                failure = f"unreadable output: {error}"
        if failure and QUOTA_WORDS.search(f"{failure} {output[-3000:]}"):
            if session_state is not None:
                session_state.clear()
            with SCHED:
                COOLDOWN[node.cli] = time.time() + CFG.cooldown_minutes * 60
            esc = routing.escalate(CFG, node.id, level, snapshot(), PACER, now=time.time(), excluded_models=excluded)
            if esc.node is not None:
                forced = esc.node
                log(f"  {node.cli} unavailable (quota or limit); cooling down {CFG.cooldown_minutes:g} minutes; escalating to {forced.id}")
            else:
                log(f"  {node.cli} unavailable (quota or limit); cooling down {CFG.cooldown_minutes:g} minutes; fresh-session retry ({excerpt(esc.blocked or 'no eligible edge')})")
            continue
        if not failure and not answer.strip():
            failure = "empty answer"
        decision = decode_decision(answer) if schema and not failure else None
        if schema and not failure and decision is None:
            failure = "unreadable decision"
        if not failure:
            return (decision if schema else answer), node.model
        if session_state is not None:
            session_state.clear()
        failures += 1
        if failures >= tries:
            raise Stop(f"{name}: agent call failed: {excerpt(failure)}")
        esc = routing.escalate(CFG, node.id, level, snapshot(), PACER, now=time.time(), excluded_models=excluded)
        if esc.node is not None:
            forced = esc.node
            log(f"  escalating from {node.id} to {esc.node.id}")
        else:
            log(f"  no usable escalation edge from {node.id} ({excerpt(esc.blocked or 'none')}); retrying in a fresh session")



# Delivery

# Legacy work is discovered from committed integration and retained branch trees.
def tree_file(ref, path):
    result = subprocess.run(["git", "show", f"{ref}:{path}"], capture_output=True, text=True)
    return result.stdout if result.returncode == 0 else None


def review_complete(review):
    """A Review is complete when its status says so and no finding remains open."""
    if not re.search(r"\*\*Status:\*\*\s*complete\b", review, re.I):
        return False
    return not re.search(r"(?i)\*\*Status:\*\*\s*(?:open|pending|corrections pending)\b", review.split("## Findings", 1)[-1])


def historical_completion(item, ref, legacy_id):
    """A committed complete review plus an integrated delivery marker proves old work."""
    marker = RUN / f"{item[:3]}.delivered"
    if not marker.is_file():
        return False
    sha = marker.read_text().strip()
    if not re.fullmatch(r"[0-9a-f]{40}", sha) or not is_ancestor(sha, f"refs/heads/{BASE}"):
        return False
    root = ".sdd-lite/specs" if ref == f"refs/heads/{BASE}" else ".specs/features"
    if not review_complete(tree_file(ref, f"{root}/{legacy_id}/review.md") or ""):
        return False
    return ref == f"refs/heads/{BASE}" or is_ancestor(ref, sha)


def replacement_for(item):
    context = tree_file(f"refs/heads/{BASE}", ".sdd-lite/project-context.md") or ""
    rows = []
    section = context.split("## Legacy replacement mappings", 1)[-1].split("\n## ", 1)[0] if "## Legacy replacement mappings" in context else ""
    for line in section.splitlines():
        cells = [cell.strip().strip("`") for cell in line.strip().strip("|").split("|")]
        if len(cells) == 4 and re.fullmatch(r"\d{3}-[A-Za-z0-9._-]+", cells[0]):
            rows.append(cells)
    if len({row[0] for row in rows}) != len(rows) or len({row[1] for row in rows}) != len(rows):
        raise Stop("conflicting legacy replacement mappings")
    mapping = next((row for row in rows if row[0] == item), None)
    refs = git("for-each-ref", "--format=%(refname:short)", "refs/heads/feature/").splitlines()
    matches = []
    for ref in refs:
        listing = git("ls-tree", "-r", "--name-only", ref, "--", ".specs/features/").splitlines()
        candidates = [path for path in listing if re.fullmatch(r"\.specs/features/[^/]+/feature\.md", path)]
        found = False
        for path in candidates:
            legacy_id = path.split("/")[2]
            content = tree_file(ref, path) or ""
            if legacy_id == item or re.search(r"(?m)^\*\*Original backlog ID:\*\*\s*`?" + re.escape(item) + r"`?\s*$", content):
                matches.append((ref, legacy_id, content)); found = True
        if ref == f"feature/{item}" and not found:
            raise Stop(f"retained legacy branch {ref} has no readable intake")
    integration = f"refs/heads/{BASE}"
    for path in git("ls-tree", "-r", "--name-only", integration, "--", ".sdd-lite/specs/").splitlines():
        if not re.fullmatch(r"\.sdd-lite/specs/[^/]+/feature\.md", path):
            continue
        legacy_id = path.split("/")[2]
        content = tree_file(integration, path) or ""
        if legacy_id == item or re.search(r"(?m)^\*\*Original backlog ID:\*\*\s*`?" + re.escape(item) + r"`?\s*$", content):
            matches.append((integration, legacy_id, content))
    if len({(legacy_id, content) for _, legacy_id, content in matches}) > 1:
        raise Stop("ambiguous legacy work: " + ", ".join(ref for ref, _, _ in matches))
    if matches and not mapping:
        if not all(historical_completion(item, ref, legacy_id) for ref, legacy_id, _ in matches):
            raise Stop(f"{item}: unfinished legacy work requires a registered replacement and Refine")
    if not mapping:
        return item, None
    if not matches:
        raise Stop(f"{item}: replacement mapping has no matching legacy intake")
    original, replacement, seed, readiness = mapping
    if not re.fullmatch(r"\d{3}-[A-Za-z0-9._-]+", replacement) or not re.fullmatch(r"[0-9a-f]{40}", seed) or readiness != "ready":
        raise Stop(f"{item}: invalid or unready legacy replacement mapping")
    return replacement, seed


def state_path(item, suffix):
    replacement, seed = replacement_for(item)
    key = f"v2-{item}--{replacement}" if seed else item[:3]
    return RUN / f"{key}.{suffix}"


def verify_seed(item, replacement, seed):
    branch = f"spec/{replacement}"
    if git("rev-parse", "--verify", f"refs/heads/{branch}") != seed:
        raise Stop(f"{item}: replacement head differs from pinned seed")
    parents = git("rev-list", "--parents", "-n", "1", seed).split()
    if len(parents) != 2 or not is_ancestor(parents[1], f"refs/heads/{BASE}"):
        raise Stop(f"{item}: invalid replacement seed parent")
    if tree_file(parents[1], ".sdd-lite/project-context.md") is None or subprocess.run(["git", "cat-file", "-e", f"{parents[1]}:.specs"], capture_output=True).returncode == 0 or tree_file(parents[1], ".sdd-lite-migration.json") is not None:
        raise Stop(f"{item}: seed parent is not a migrated integration commit")
    path = f".sdd-lite/specs/{replacement}/spec.md"
    if git("diff-tree", "--no-commit-id", "--name-status", "-r", seed).splitlines() != [f"A\t{path}"]:
        raise Stop(f"{item}: seed must contain only its proposed spec")
    content = tree_file(seed, path) or ""
    if not re.search(r"\*\*Status:\*\*\s*proposed\b", content) or not re.search(r"(?m)^\*\*Original backlog ID:\*\*\s*`?" + re.escape(item) + r"`?\s*$", content):
        raise Stop(f"{item}: replacement seed lacks proposed status or original backlink")
    if git("status", "--porcelain"):
        raise Stop(f"{item}: replacement seed requires a clean checkout")


def status(path):
    found = re.search(r"\*\*Status:\*\* *([^·\n]+)", path.read_text()) if path.exists() else None
    return found[1].strip() if found else "missing"


def tasks_of(folder):
    return sorted(set(re.findall(r"(?m)^- \*\*(T\d{3}-\d+)\b", (folder / "plan.md").read_text())))


def pending_tasks(folder):
    """Plan tasks whose latest execution entry is not SUCCESS."""
    execution = folder / "execution.md"
    entries = re.split(r"(?m)^#+ (?=T\d{3}-\d+)", execution.read_text())[1:] if execution.exists() else []
    latest = {re.match(r"T\d{3}-\d+", entry)[0]: entry for entry in entries}
    return [task for task in tasks_of(folder) if not re.search(r"(?m)^- \*\*Status:\*\* *`?SUCCESS`? *$", latest.get(task, ""))]


def verify_tasks(folder, approval):
    execution = folder / "execution.md"
    if not execution.exists() or not tasks_of(folder):
        raise Stop("missing Code evidence")
    entries = re.split(r"(?m)^#+ (?=T\d{3}-\d+)", execution.read_text())[1:]
    latest = {re.match(r"T\d{3}-\d+", entry)[0]: entry for entry in entries}
    if git("show", f"HEAD:{execution}") != execution.read_text().strip():
        raise Stop("Code evidence is uncommitted")
    for task in tasks_of(folder):
        entry = latest.get(task, "")
        match = re.search(r"(?m)^- \*\*Commit:\*\* *`?([0-9a-f]{7,40})`?(?:[ \t]+\([^\n]+\))? *$", entry)
        if not re.search(r"(?m)^- \*\*Status:\*\* *`?SUCCESS`? *$", entry) or not match:
            raise Stop("task lacks successful committed evidence")
        revision = match[1]
        if not is_ancestor(approval, revision) or approval == git("rev-parse", revision) or not is_ancestor(revision, "HEAD"):
            raise Stop("task commit is outside approved history")


def gate(cwd=None):
    try:
        run = subprocess.run(GATE, shell=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=routing.timeout_seconds(CFG.call_minutes), cwd=cwd)
    except subprocess.TimeoutExpired:
        return "the quality gate timed out"
    if not run.returncode:
        return ""
    detail = excerpt(run.stdout or "", tail=True)
    return f"quality gate failed: {detail}" if detail else "quality gate failed"


def commit(message, paths):
    git("add", "--", *map(str, paths))
    if git("diff", "--cached", "--name-only", "--", *map(str, paths)):
        git("commit", "-qm", message, "--only", "--", *map(str, paths))


def plan(item, folder, rules, totals, original=None):
    original = original or item
    number, paths = item[:3], [folder / f"{stage}.md" for stage in ("spec", "plan")]
    authors, draft_session, extra = set(), {}, "The two artifacts already exist; complete and revise them. " if paths[0].exists() else ""
    for attempt in (1, 2, 3):
        _, author = call(f"{number} spec+plan",
                         f"{{skill}} spec {number}, then plan {number}\n\n{rules}"
                         "This is the skill's autopilot run: in this one session follow the two command files in order and write spec.md and plan.md. "
                         "One approver judges both together afterwards, so go on to the next command leaving spec.md Status as proposed and plan.md Status as open or proposed, and never approve your own artifacts. " + extra,
                         totals, "plan" if attempt == 1 else "retry", session_state=draft_session, tries=CFG.plan_attempts)
        authors.add(author)
        authors.update(totals.get("authors", set()))
        missing = [str(path) for path in paths if not path.exists()]
        if missing:
            raise Stop(f"not created: {', '.join(missing)}")
        written = {path: path.read_text() for path in paths}
        if any(status(path).lower() == "approved" for path in paths):
            raise Stop("author must not self-approve spec or plan")
        judged_head, judged_branch = git("rev-parse", "HEAD"), git("branch", "--show-current")
        try:
            answer, _ = call(f"{number} approver",
                         f"You are the independent approver. Read spec.md and plan.md in {folder}, original item {original} of the project backlog, replacement {item}, .sdd-lite/project-context.md, .sdd-lite/implementation.md and the files the plan touches. Do not edit anything. "
                         "Approve if both are complete and consistent with each other and with the decided backlog. Choose revise only for concrete defects that would cause a wrong delivery, including a backlog decision left out, work the backlog did not ask for, a task that joins behaviors that can be delivered apart, or a task that leaves a decision to Code, and list them all; never ask for revision because the Spec is detailed; block only if a user decision is indispensable. "
                         "Both are still unapproved (proposed/open) because you approve them together; this is not a defect. "
                         "Reject an over-engineered plan: more tasks, layers or waves than the item needs, or a wave that is not genuinely parallel (its tasks must have disjoint write paths and no dependency on each other); list each such defect for revision. "
                         "Set mechanical to true only if the whole plan is repetitive work that needs no judgment, such as renames or boilerplate.",
                         totals, "approver", schema=SCHEMA, avoid=authors)
        finally:
            for path, text in written.items():
                path.write_text(text)
        if git("rev-parse", "HEAD") != judged_head or git("branch", "--show-current") != judged_branch:
            raise Stop("approver changed branch or commits")
        reason = " ".join(answer["reason"].split())
        log(f"  approver: {answer['decision']} ({excerpt(reason)})" if reason else f"  approver: {answer['decision']}")
        if answer["decision"] == "approve":
            break
        if answer["decision"] == "block" or attempt == 3:
            raise Stop("spec and plan not approved")
        extra = "The two artifacts already exist; revise them as the approver asked: " + reason
    if answer["mechanical"]:
        state_path(original, "mechanical").touch()
    for path, text in written.items():
        text, count = re.subn(r"(\*\*Status:\*\* *)[^·\n]*?( *(?:·|\n|$))", r"\1approved\2", text, count=1)
        if not count:
            text = re.sub(r"^(# [^\n]*\n)", r"\1\n**Status:** approved\n", text, count=1) if text.startswith("# ") else f"**Status:** approved\n\n{text}"
        path.write_text(text)
    if not git("branch", "--show-current").startswith(f"spec/{number}"):
        raise Stop("the spec branch was not created")
    commit(f"docs({number}): approve spec and plan", paths)
    state_path(original, "approval").write_text(git("rev-parse", "HEAD"))
    state_path(original, "owner").write_text(json.dumps({"branch": git("branch", "--show-current"), "head": git("rev-parse", "HEAD")}))


def verify_approved_snapshot(folder, approval):
    for stage in ("spec", "plan"):
        path = folder / f"{stage}.md"
        if git("show", f"{approval}:{path}") != path.read_text().strip():
            raise Stop("approved snapshot changed")


class WaveLog:
    """Wave and task evidence reaches the logbook as it is produced."""

    def append(self, line):
        log(f"  {line}")


def wgit(path, *args):
    run = subprocess.run(["git", "-C", str(path), *args], capture_output=True, text=True)
    if run.returncode:
        raise Stop(f"git {args[0]} failed in {path}: {excerpt(run.stderr or run.stdout or '')}")
    return run.stdout.strip()


def ensure_union_merge():
    """Parallel workers each append to their item's execution.md; a union merge keeps every appended entry."""
    attributes = pathlib.Path(git("rev-parse", "--git-path", "info/attributes"))
    attributes.parent.mkdir(parents=True, exist_ok=True)
    rule = ".sdd-lite/specs/*/execution.md merge=union"
    current = attributes.read_text() if attributes.exists() else ""
    if rule not in current.splitlines():
        attributes.write_text(current + ("" if not current or current.endswith("\n") else "\n") + rule + "\n")


def code_waves(number, folder, rules, totals, approval):
    """Dispatch the unfinished tasks of the approved Plan in layered waves, one worktree per worker attempt.

    Verified worker commits are merged serially in plan order; a failed integration preserves the
    attempt's workspace and leaves the other tasks' integrated work in place.
    """
    try:
        plan = waves.load_plan(folder / "plan.md")
    except waves.WaveError as error:
        raise Stop(f"plan waves are invalid: {error}")
    todo = set(pending_tasks(folder))
    tasks = {task_id: dataclasses.replace(task, dependencies=tuple(dep for dep in task.dependencies if dep in todo))
             for task_id, task in plan.tasks.items() if task_id in todo}
    layered = tuple(tuple(task_id for task_id in wave if task_id in todo) for wave in plan.waves)
    subset = waves.Plan(tasks=tasks, waves=tuple(wave for wave in layered if wave))
    execution = str(folder / "execution.md")
    branches = {}
    root = RUN / "workspaces" / f"{number}-{uuid.uuid4().hex[:8]}"
    root.mkdir(parents=True)
    ensure_union_merge()

    def worker(assignment):
        task, path = assignment.task, assignment.workspace
        wave_num = next((idx + 1 for idx, wave in enumerate(subset.waves) if task.id in wave), None)
        write_status_snapshot(stage="code", wave=wave_num, add_task=task.id)
        try:
            # The prior wave has already integrated before this worker is dispatched.
            head = git("rev-parse", "HEAD")
            branch = f"sdd-task/{number}-{task.id}-{uuid.uuid4().hex[:8]}"
            git("worktree", "add", "-q", "-b", branch, str(path), head)
            branches[str(path)] = branch
            prompt = (f"{{skill}} code {task.id} agent=none\n\n{rules}"
                      f"You are one worker of a wave: implement only {task.id} in this worktree, record its execution entry, "
                      "commit the work and the entry, then stop.")
            call(f"{number} {task.id}", prompt, totals, "code", complexity=assignment.complexity, cwd=str(path))
            if wgit(path, "status", "--porcelain"):
                return waves.WorkerResult(ok=False, error="uncommitted changes left in the worker workspace")
            commit = wgit(path, "rev-parse", "HEAD")
            if commit == head:
                return waves.WorkerResult(ok=False, error="worker made no commit")
            if not is_ancestor(head, commit):
                return waves.WorkerResult(ok=False, error="worker commit is not based on its wave HEAD")
            evidence = subprocess.run(["git", "show", f"{commit}:{execution}"], capture_output=True, text=True)
            if evidence.returncode:
                return waves.WorkerResult(ok=False, error="worker commit has no task evidence")
            entries = re.split(r"(?m)^#+ (?=T\d+-\d+)", evidence.stdout)
            task_entries = [entry for entry in entries if re.search(r"(?m)^T\d+-\d+ —", entry)
                            and re.search(r"(?m)^T" + re.escape(task.id[1:]) + r" —", entry)]
            if not task_entries:
                return waves.WorkerResult(ok=False, error="task lacks committed SUCCESS evidence for its commit")
            task_entry = task_entries[-1]
            if not re.search(r"(?m)^- \*\*Status:\*\* *`?SUCCESS`? *$", task_entry):
                return waves.WorkerResult(ok=False, error="latest task evidence is not SUCCESS")
            commit_match = re.search(r"(?m)^- \*\*Commit:\*\* *`?([0-9a-f]{7,40})`?(?:[ \t]+\([^\n]+\))? *$", task_entry)
            if not commit_match:
                return waves.WorkerResult(ok=False, error="task lacks committed SUCCESS evidence for its commit")
            task_commit = commit_match[1]
            if not is_ancestor(head, task_commit) or not is_ancestor(task_commit, commit):
                return waves.WorkerResult(ok=False, error="task evidence commit is outside the approved worker history")
            checks = re.search(r"(?ms)^- \*\*Checks and results:\*\*(.*?)(?=^- \*\*|\Z)", task_entry)
            check_text = checks[1] if checks else ""
            expected_checks = [check for check in waves.BACKTICKED.findall(task.gate) if " " in check]
            if not checks or not re.search(r"(?i)(?:pass|\bok\b|exit 0)", check_text) or any(
                expected not in check_text for expected in expected_checks
            ):
                return waves.WorkerResult(ok=False, error="task lacks successful gate evidence")
            changed = tuple(line for line in wgit(path, "diff", "--name-only", head, commit).splitlines() if line != execution)
            return waves.WorkerResult(ok=True, commit=commit, changed_paths=changed)
        finally:
            write_status_snapshot(remove_task=task.id)

    def integrate(assignment, result):
        path = str(assignment.workspace)
        branch = branches.pop(path)
        try:
            git("merge", "--no-ff", "--no-edit", "-m", f"merge({assignment.task.id}): integrate worker", branch)
        except Stop:
            subprocess.run(["git", "merge", "--abort"], capture_output=True)
            raise
        git("worktree", "remove", "--force", path)
        git("branch", "-D", branch)

    log(f"{number}: {len(tasks)} task(s) in {len(subset.waves)} wave(s): {'; '.join(', '.join(wave) for wave in subset.waves)}")
    result = waves.run_plan(subset, worker, integrate, CFG.stage_defaults, attempts=CFG.code_attempts,
                            workspace_root=root, evidence=WaveLog())
    log(f"{number}: waves {result.status}" + (f" (stopped at wave {result.stopped_at_wave})" if result.stopped_at_wave else ""))


def bridge_lines():
    """Declarative host bridges of the CLIs that the graph uses: socket, host target, health path."""
    rows = []
    for name in sorted({node.cli for node in CFG.nodes}):
        bridge = CFG.clis[name].host_bridge
        if bridge is not None:
            row = f"{bridge.socket_path}\t{bridge.host_target}\t{bridge.health_path or '-'}"
            if row not in rows:
                rows.append(row)
    return rows


def deliver(item, totals, defer_integrate=False, host_batch=False):
    replacement, seed = replacement_for(item)
    number, folder = replacement[:3], pathlib.Path(".sdd-lite/specs", replacement)
    rules = (f"Original backlog ID: {item}; replacement spec ID: {replacement}. "
             f"You run unattended; nobody can answer questions. Backlog item {item} is ready: the user already approved its decisions and delegated stage approval to a separate approver. "
             "Decide the remaining technical details yourself, choosing the simplest solution, and record them. Deliver only what the item asks. "
             "Local commits are authorized; never push. Keep the `**Status:**` field and its values in English. Do only what is requested here. ")
    branch = git("branch", "--list", f"spec/{number}-*", "--format=%(refname:short)").split("\n")[0]
    owner = state_path(item, "owner")
    if seed and branch != f"spec/{replacement}":
        raise Stop(f"{item}: registered replacement branch is missing or ambiguous")
    if seed and branch and not owner.exists():
        for suffix in ("approval", "mechanical", "ready-to-deliver", "private-ready", "delivered"):
            if state_path(item, suffix).exists():
                raise Stop(f"{item}: replacement has an existing checkpoint")
        verify_seed(item, replacement, seed)
        owner.write_text(json.dumps({"branch": branch, "head": seed}))
    if branch:
        if not owner.exists():
            raise Stop("retained branch is not owned by this run")
        ownership = json.loads(owner.read_text())
        if ownership["branch"] != branch or not is_ancestor(ownership["head"], branch):
            raise Stop("retained branch ownership does not match")
        git("switch", "-q", branch)
        if not is_ancestor(f"origin/{BASE}", "HEAD"):  # other items were delivered while this one was blocked
            try:
                git("merge", "-q", "--no-edit", f"origin/{BASE}")
            except Stop:
                subprocess.run(["git", "merge", "--abort"], capture_output=True)
                raise Stop(f"{branch} conflicts with the delivered items")
    else:
        branch = f"spec/{replacement}"
        git("switch", "-q", "-c", branch, f"origin/{BASE}")
        owner.write_text(json.dumps({"branch": branch, "head": git("rev-parse", "HEAD")}))
    # The approval is this script's own commit; a Status written by an author does not count.
    approval = state_path(item, "approval")
    if not approval.exists():
        plan(replacement, folder, rules, totals, original=item)
    elif not is_ancestor(approval.read_text().strip(), "HEAD"):
        raise Stop("approved snapshot is not an ancestor")
    verify_approved_snapshot(folder, approval.read_text().strip())
    if pending_tasks(folder):
        code_waves(number, folder, rules, totals, approval)
    if not tasks_of(folder):
        raise Stop("plan has no tasks")
    if pending_tasks(folder):
        raise Stop(f"tasks not finished: {', '.join(pending_tasks(folder))}")
    verify_tasks(folder, approval.read_text().strip())
    failure = ""
    for attempt in (1, 2):
        before_review = git("rev-parse", "HEAD")
        before_execution = (folder / "execution.md").read_text()
        review_path = folder / "review.md"
        old_review = review_path.stat().st_mtime_ns if review_path.exists() else None
        call(f"{number} review", f"{{skill}} review {number}\n\n{rules}"
             "Set the review Status yourself, following the skill: complete when no finding or blocking point is open. Cite the audited HEAD commit in review.md after any corrections. "
             f"If the audit leaves findings, run `{{skill}} code corrections {number} agent=none` in this same session and then re-audit. Deliver all the findings as one batch: one worker, one check, one commit and one execution entry that lists them. "
             + failure,
             totals, "retry" if attempt == 2 else "review", tries=CFG.review_attempts)
        if not review_path.exists() or review_path.stat().st_mtime_ns == old_review:
            raise Stop("review did not update its evidence")
        audited_head = git("rev-parse", "HEAD")
        cited = re.findall(r"\b[0-9a-f]{7,40}\b", review_path.read_text())
        if not any(audited_head.startswith(value) for value in cited):
            raise Stop("review does not cite the audited HEAD")
        execution = folder / "execution.md"
        after_execution = execution.read_text()
        if not after_execution.startswith(before_execution):
            raise Stop("correction changed earlier execution evidence")
        added = after_execution[len(before_execution):]
        corrections = re.split(r"(?m)^## (?=.*(?:R-\d+|P-\d+))", added)[1:]
        if len(corrections) > 1 or corrections and not re.search(r"(?m)^- \*\*Status:\*\* *`?SUCCESS`? *$", corrections[0]):
            raise Stop("correction batch lacks one successful entry")
        commits = git("log", "--format=%H", f"{before_review}..HEAD", "--", str(execution)).splitlines()
        if corrections and len(commits) != 1 or not corrections and commits:
            raise Stop("correction batch lacks one committed execution entry")
        review_paths = [review_path] + ([folder / "pr.md"] if (folder / "pr.md").exists() else [])
        commit(f"docs({number}): record review", review_paths)
        if git("status", "--porcelain"):
            raise Stop("review left uncommitted changes")
        state, failure = status(folder / "review.md"), gate()
        if state == "complete" and re.search(r"(?i)\*\*Status:\*\*\s*(?:open|pending|corrections pending)\b", review_path.read_text().split("## Findings", 1)[-1]):
            raise Stop("complete review has open findings")
        verify_approved_snapshot(folder, approval.read_text().strip())
        if git("status", "--porcelain"):
            raise Stop("quality gate changed the worktree")
        log(f"  review {state}; quality gate: {failure or 'OK'}")
        if state == "complete" and not failure:
            break
        if attempt == 2:
            raise Stop("corrections limit reached")
        failure = f"The quality gate run by the script failed and must be fixed: {failure}" if failure else ""
    if defer_integrate:
        head = git("rev-parse", "HEAD")
        branch = git("branch", "--show-current")
        state_path(item, "ready-to-deliver").write_text(json.dumps({"item": item, "branch": branch, "head": head}))
        log(f"{item}: READY_FOR_DELIVERY ({branch} {head[:7]})")
    else:
        private_update(git("rev-parse", "HEAD"))
        state_path(item, "private-ready" if host_batch else "delivered").write_text(git("rev-parse", "HEAD"))


def configured_backlog_path():
    ctx_path = pathlib.Path(".sdd-lite/project-context.md")
    if ctx_path.is_file():
        text = ctx_path.read_text(encoding="utf-8", errors="replace")
        if re.search(r"(?im)^-\s*\*\*Project backlog:\*\*\s*disabled\b", text):
            return None
        match = re.search(r"(?im)^-\s*\*\*Backlog path:\*\*\s*`?([^`\n]+?)`?\s*$", text)
        if match:
            return match.group(1).strip()
    return ".sdd-lite/backlog.md"


def guard_dirty_backlog():
    bpath = configured_backlog_path()
    if bpath and git("status", "--porcelain", "--", bpath):
        raise Stop(f"uncommitted backlog flush in {bpath} must be committed or stashed before continuing")


def checkpoint(item, dry_run=False):
    guard_dirty_backlog()
    replacement, _ = replacement_for(item)
    number, folder = replacement[:3], pathlib.Path(".sdd-lite/specs", replacement)
    owner = state_path(item, "owner")
    if not owner.exists():
        return
    ownership = json.loads(owner.read_text())
    if git("branch", "--show-current") != ownership["branch"] or not is_ancestor(ownership["head"], "HEAD"):
        raise Stop("cannot checkpoint an unowned branch")
    plan_path = folder / "plan.md"
    declared = []
    if plan_path.exists():
        for line in plan_path.read_text().splitlines():
            if "**Write paths:**" in line:
                declared.extend(re.findall(r"`([^`]+)`", line))
    changed = subprocess.run(["git", "status", "--porcelain", "-z", "--untracked-files=all"], capture_output=True, check=True).stdout
    records = changed.decode("utf-8").split("\0")
    paths = []
    for record in records:
        if not record:
            continue
        if len(record) < 4 or record[0] in "RC" or record[1] in "RC":
            raise Stop("rename requires manual checkpoint")
        path = record[3:]
        if re.search(r"(^|/)(\.env(?:\.|$)|.*(?:secret|credential|token|login).*)", path, re.I):
            raise Stop("sensitive path requires manual checkpoint")
        allowed = path.startswith(str(folder) + "/") or any(path == d or (d.endswith("/") and path.startswith(d)) for d in declared)
        if not allowed:
            raise Stop("out-of-scope changes require manual checkpoint")
        paths.append(path)
    if paths and not dry_run:
        commit(f"wip({number}): blocked", paths)
        ownership["head"] = git("rev-parse", "HEAD")
        owner.write_text(json.dumps(ownership))


def private_update(new):
    old = git("--git-dir", str(PRIVATE), "rev-parse", "--verify", f"refs/heads/{BASE}")
    if not is_ancestor(old, new):
        raise Stop("private integration would not fast-forward")
    git("--git-dir", str(PRIVATE), "fetch", "-q", str(pathlib.Path.cwd()), new)
    git("--git-dir", str(PRIVATE), "update-ref", f"refs/heads/{BASE}", new, old)
    git("fetch", "-q", str(PRIVATE), f"refs/heads/{BASE}:refs/remotes/origin/{BASE}")


def prepare(items):
    """Checks before the run, without AI. Returns the problems found."""
    problems = []
    branch, changes = git("branch", "--show-current"), git("status", "--porcelain")
    if changes:
        owned = False
        for item in items:
            marker = state_path(item, "owner")
            if marker.exists():
                info = json.loads(marker.read_text())
                owned = owned or (info["branch"] == branch and is_ancestor(info["head"], "HEAD"))
        if not owned:
            problems.append("the project has uncommitted changes")
        else:
            try:
                checkpoint(next(item for item in items if (state_path(item, "owner")).exists() and json.loads((state_path(item, "owner")).read_text())["branch"] == branch), dry_run=True)
            except Stop:
                problems.append("uncommitted changes are outside the owned item scope")
    if pathlib.Path(git("remote", "get-url", "origin").removeprefix("file://")).resolve() != PRIVATE.resolve():
        problems.append(f"origin does not resolve to {PRIVATE}")
    for cli in sorted({node.cli for node in CFG.nodes}):
        if read_cli(cli) is None:
            problems.append(f"{cli}: quota unreadable; check its login")
    if problems:
        return problems
    if not PRIVATE.exists():
        git("init", "-q", "--bare", "-b", BASE, str(PRIVATE))
    # The base holds the local commits (backlog, setup), the user's remote as last fetched, and the items already delivered here.
    tips = [f"refs/heads/{BASE}"]
    if subprocess.run(["git", "rev-parse", "--verify", f"refs/remotes/origin/{BASE}"], capture_output=True).returncode == 0:
        tips.append(git("rev-parse", f"refs/remotes/origin/{BASE}"))
    if git("--git-dir", str(PRIVATE), "for-each-ref", f"refs/heads/{BASE}"):
        git("fetch", "-q", str(PRIVATE), f"refs/heads/{BASE}")
        tips.append(git("--git-dir", str(PRIVATE), "rev-parse", f"refs/heads/{BASE}"))
    newest = next((tip for tip in tips if all(is_ancestor(other, tip) for other in tips)), None)
    if not newest:
        return [f"{BASE}, origin/{BASE} and {PRIVATE} diverged; merge the delivered branches into {BASE}"]
    if not git("--git-dir", str(PRIVATE), "for-each-ref", f"refs/heads/{BASE}"):
        git("--git-dir", str(PRIVATE), "fetch", "-q", str(pathlib.Path.cwd()), newest)
        git("--git-dir", str(PRIVATE), "update-ref", f"refs/heads/{BASE}", git("rev-parse", newest))
    else:
        private_update(git("rev-parse", newest))
    git("fetch", "-q", str(PRIVATE), f"refs/heads/{BASE}:refs/remotes/origin/{BASE}")
    if not git("status", "--porcelain"):
        original = git("branch", "--show-current") or git("rev-parse", "HEAD")
        git("switch", "-q", "--detach", f"origin/{BASE}")
        try:
            failure = gate()
            if git("status", "--porcelain"):
                failure = "quality gate changed the worktree"
        finally:
            git("switch", "-q", *([original] if not re.fullmatch(r"[0-9a-f]{40}", original) else ["--detach", original]))
    else:
        with tempfile.TemporaryDirectory(prefix="sdd-preflight-") as temporary:
            worktree = pathlib.Path(temporary) / "tree"
            git("worktree", "add", "--detach", "-q", str(worktree), f"origin/{BASE}")
            try:
                dependencies = pathlib.Path.cwd() / "node_modules"
                if dependencies.exists():
                    (worktree / "node_modules").symlink_to(dependencies, target_is_directory=True)
                failure = gate(worktree)
            finally:
                git("worktree", "remove", "--force", str(worktree))
    return [failure] if failure else []


def private_has_base():
    return PRIVATE.exists() and subprocess.run(
        ["git", "--git-dir", str(PRIVATE), "rev-parse", "--verify", f"refs/heads/{BASE}"],
        capture_output=True,
    ).returncode == 0


def is_private_ancestor(older, newer=None):
    ref = newer or f"refs/heads/{BASE}"
    return subprocess.run(
        ["git", "--git-dir", str(PRIVATE), "merge-base", "--is-ancestor", older, ref],
        capture_output=True,
    ).returncode == 0


def delivered(item):
    marker = state_path(item, "delivered")
    if not marker.exists():
        return False
    sha = marker.read_text().strip()
    if not sha:
        return False
    if private_has_base():
        return is_private_ancestor(sha)
    return is_ancestor(sha, f"origin/{BASE}")


def privately_ready(item):
    marker = state_path(item, "private-ready")
    return marker.exists() and bool(marker.read_text().strip()) and private_has_base() and is_private_ancestor(marker.read_text().strip())


def cmd_mark_batch_delivered(args):
    for argument in args:
        item = argument.partition(":")[0]
        if privately_ready(item):
            marker = state_path(item, "private-ready")
            state_path(item, "delivered").write_text(marker.read_text())
            marker.unlink()
        elif not delivered(item):
            raise Stop(f"{item}: missing private readiness")
    return 0


def cmd_is_delivered(args):
    if len(args) != 1:
        print("usage: deliver.py --is-delivered ITEM", file=sys.stderr)
        return 1
    item = args[0].partition(":")[0]
    return 0 if delivered(item) else 1


def cmd_is_privately_ready(args):
    if len(args) != 1:
        print("usage: deliver.py --is-privately-ready ITEM", file=sys.stderr)
        return 1
    item = args[0].partition(":")[0]
    return 0 if privately_ready(item) else 1


def cmd_ready_info(args):
    if len(args) != 1:
        print("usage: deliver.py --ready-info ITEM", file=sys.stderr)
        return 1
    item = args[0].partition(":")[0]
    number = item[:3]
    ready_file = state_path(item, "ready-to-deliver")
    if not ready_file.exists():
        print(f"{item}: missing {ready_file}", file=sys.stderr)
        return 1
    try:
        data = json.loads(ready_file.read_text())
        branch = data["branch"]
        head = data["head"]
        if data.get("item") != item or not isinstance(branch, str) or not branch == f"spec/{replacement_for(item)[0]}" or not isinstance(head, str):
            raise ValueError("invalid ready-to-deliver metadata")
        git("rev-parse", "--verify", f"{head}^{{commit}}")
    except (OSError, ValueError, KeyError, TypeError, Stop) as error:
        print(f"{item}: invalid ready-to-deliver state: {error}", file=sys.stderr)
        return 1
    print(f"{branch} {head}")
    return 0


def cmd_mark_delivered(args):
    if len(args) != 2:
        print("usage: deliver.py --mark-delivered ITEM HEAD", file=sys.stderr)
        return 1
    item = args[0].partition(":")[0]
    number, head = item[:3], args[1]
    try:
        old = git("--git-dir", str(PRIVATE), "rev-parse", "--verify", f"refs/heads/{BASE}")
        head_sha = git("rev-parse", "--verify", f"{head}^{{commit}}")
    except Stop as error:
        print(f"{item}: {error}", file=sys.stderr)
        return 1
    remote = subprocess.run(["git", "rev-parse", "--verify", f"refs/remotes/origin/{BASE}"], capture_output=True, text=True)
    remote_tip = remote.stdout.strip() if remote.returncode == 0 else ""
    target = remote_tip if (remote_tip and remote_tip != old and is_ancestor(old, remote_tip)) else head_sha
    private_update(target)
    state_path(item, "delivered").write_text(target)
    state_path(item, "ready-to-deliver").unlink(missing_ok=True)
    log(f"{item}: MARKED_DELIVERED ({target[:7]})")
    return 0


def delivery_sections(args):
    if not args:
        raise Stop("delivery summary needs at least one item")
    sections = []
    for argument in args:
        item, separator, expected_head = argument.partition("=")
        replacement, _ = replacement_for(item)
        branch = f"spec/{replacement}"
        head = git("rev-parse", "--verify", f"refs/heads/{branch}^{{commit}}")
        if separator and head != git("rev-parse", "--verify", f"{expected_head}^{{commit}}"):
            raise Stop(f"{item}: reviewed head changed before hook")
        if not separator and not (delivered(item) or privately_ready(item)):
            raise Stop(f"{item}: missing reviewed delivery evidence")
        review_path = f".sdd-lite/specs/{replacement}/review.md"
        review = tree_file(head, review_path)
        if not review or not re.search(r"\*\*Status:\*\*\s*complete\b", review, re.I):
            raise Stop(f"{item}: committed complete Review is missing")
        if git("log", "-1", "--format=%H", head, "--", review_path) != head:
            raise Stop(f"{item}: branch advanced after Review")
        summary = f"## {item}\n\nBranch: `{branch}`\nReviewed commit: `{head}`\n\n{review.rstrip()}\n"
        sections.append({"item": item, "review": review, "pr": "# Delivery summary\n\n" + summary})
    return sections


def collect_local_draft_evidence(requested_items):
    entries = []
    seen = set()
    for item in requested_items:
        if item in seen:
            continue
        seen.add(item)
        marker = state_path(item, "delivered")
        if not marker.exists() or not marker.read_text().strip():
            raise Stop(f"{item}: missing local delivery marker for draft")
        marker_sha = marker.read_text().strip()
        if not private_has_base() or not is_private_ancestor(marker_sha):
            raise Stop(f"{item}: delivery marker is not reachable from private {BASE}")
        replacement, _ = replacement_for(item)
        branch = f"spec/{replacement}"
        head = git("rev-parse", "--verify", f"refs/heads/{branch}^{{commit}}")
        if not is_private_ancestor(head):
            raise Stop(f"{item}: reviewed commit {head[:7]} is not reachable from private {BASE}")
        review_path = f".sdd-lite/specs/{replacement}/review.md"
        review = tree_file(head, review_path)
        if not review or not re.search(r"\*\*Status:\*\*\s*complete\b", review, re.I):
            raise Stop(f"{item}: committed complete Review is missing")
        if git("log", "-1", "--format=%H", head, "--", review_path) != head:
            raise Stop(f"{item}: branch advanced after Review")
        entries.append({
            "item": item,
            "replacement": replacement if replacement != item else None,
            "branch": branch,
            "head": head,
            "review_result": "complete",
            "review": review.rstrip(),
            "evidence": f"direct local delivery; private `refs/heads/{BASE}` contains `{head}` (marker `{marker_sha}`)",
        })
    return entries


def render_consolidated_draft(entries, mode_label):
    lines = [
        f"# release: consolidated delivery draft ({BASE})",
        "",
        "## Delivered changes",
        "",
    ]
    for entry in entries:
        lines.append(f"### {entry['item']}")
        lines.append("")
        if entry.get("replacement"):
            lines.append(f"- **Replacement spec:** `{entry['replacement']}`")
        lines.append(f"- **Branch:** `{entry['branch']}`")
        lines.append(f"- **Reviewed commit:** `{entry['head']}`")
        lines.append(f"- **Review result:** {entry['review_result']}")
        lines.append(f"- **Delivery evidence:** {entry['evidence']}")
        lines.append("")
        lines.append(entry["review"])
        lines.append("")
    lines.extend([
        "## Open issues and decisions before merge",
        "",
        "None recorded by this automated draft. A draft conveys neither approval nor publication.",
        "",
        "## Verification",
        "",
        f"- **Mode:** {mode_label}",
        f"- **Integration target:** `{BASE}`",
        f"- **Items included ({len(entries)}):** {', '.join(e['item'] for e in entries)}",
        "",
    ])
    return "\n".join(lines)


def draft_dest_path():
    return pathlib.Path(".sdd-lite/specs", RELEASE_SLUG, "pr.md")


def draft_meta_dir():
    git_path = git("rev-parse", "--git-path", f"sdd-lite-release-draft/{RELEASE_SLUG}")
    return pathlib.Path(git_path)


def _is_untracked_regular_file(path):
    if not os.path.lexists(path) or os.path.islink(path) or not os.path.isfile(path):
        return False
    tracked = subprocess.run(["git", "ls-files", "--error-unmatch", "--", str(path)], capture_output=True)
    if tracked.returncode == 0:
        return False
    porcelain = git("status", "--porcelain", "--", str(path))
    return porcelain.startswith("?? ")


def _write_bytes_atomic(dest, data):
    dest.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=".sdd.", suffix=".tmp", dir=str(dest.parent))
    tmp_path = pathlib.Path(tmp_name)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_path, dest)
    except BaseException:
        tmp_path.unlink(missing_ok=True)
        raise


def write_draft_atomic(dest, content):
    data = content.encode("utf-8") if isinstance(content, str) else content
    _write_bytes_atomic(dest, data)


def park_owned_draft():
    dest = draft_dest_path()
    meta = draft_meta_dir()
    receipt_path = meta / "receipt.json"
    parking_path = meta / "parking.json"
    parked_path = meta / "parked.md"
    if parking_path.exists() and parked_path.exists():
        if not os.path.lexists(dest):
            return
        # Reconcile if dest was left behind on an interrupted write while parking still existed.
    if not os.path.lexists(dest):
        return
    if not receipt_path.exists():
        return
    try:
        receipt = json.loads(receipt_path.read_text())
    except (OSError, ValueError):
        return
    if receipt.get("branch") != BASE:
        return
    if not _is_untracked_regular_file(dest):
        return
    raw = dest.read_bytes()
    file_hash = hashlib.sha256(raw).hexdigest()
    expected = receipt.get("sha256")
    pending = receipt.get("pending_sha256")
    if file_hash == pending and pending:
        receipt["sha256"] = pending
        receipt["pending_sha256"] = None
        _write_bytes_atomic(receipt_path, json.dumps(receipt).encode("utf-8"))
    elif file_hash != expected:
        return
    _write_bytes_atomic(parked_path, raw)
    parking = {"dest": str(dest), "sha256": file_hash, "branch": receipt["branch"], "run_id": receipt.get("run_id", "")}
    _write_bytes_atomic(parking_path, json.dumps(parking).encode("utf-8"))
    dest.unlink()
    try:
        dest.parent.rmdir()
    except OSError:
        pass


def restore_parked_draft():
    dest = draft_dest_path()
    meta = draft_meta_dir()
    parking_path = meta / "parking.json"
    parked_path = meta / "parked.md"
    if not parking_path.exists() or not parked_path.exists():
        return
    if os.path.lexists(dest):
        raise Stop(f"cannot restore parked draft; destination already exists: {dest}")
    _write_bytes_atomic(dest, parked_path.read_bytes())
    parking_path.unlink(missing_ok=True)
    parked_path.unlink(missing_ok=True)


def write_owned_draft(content, run_id=None):
    dest = draft_dest_path()
    meta = draft_meta_dir()
    receipt_path = meta / "receipt.json"
    parking_path = meta / "parking.json"
    parked_path = meta / "parked.md"
    if os.path.lexists(dest):
        raise Stop(f"release draft destination already exists: {dest}")
    new_bytes = content.encode("utf-8") if isinstance(content, str) else content
    new_hash = hashlib.sha256(new_bytes).hexdigest()
    run_id = run_id or uuid.uuid4().hex
    prior_sha = ""
    if receipt_path.exists():
        try:
            prior_sha = json.loads(receipt_path.read_text()).get("sha256", "")
        except (OSError, ValueError):
            prior_sha = ""
    meta.mkdir(parents=True, exist_ok=True)
    pending_receipt = {"branch": BASE, "run_id": run_id, "sha256": prior_sha, "pending_sha256": new_hash}
    _write_bytes_atomic(receipt_path, json.dumps(pending_receipt).encode("utf-8"))
    _write_bytes_atomic(dest, new_bytes)
    final_receipt = {"branch": BASE, "run_id": run_id, "sha256": new_hash, "pending_sha256": None}
    _write_bytes_atomic(receipt_path, json.dumps(final_receipt).encode("utf-8"))
    parking_path.unlink(missing_ok=True)
    parked_path.unlink(missing_ok=True)
    return dest


def finalize_local_draft(requested_items):
    entries = collect_local_draft_evidence(requested_items)
    content = render_consolidated_draft(entries, "direct local")
    dest = write_owned_draft(content)
    log(f"RELEASE_DRAFT {dest}")


def _verified_review_at_head(item, expected_branch=None, expected_head=None):
    replacement, _ = replacement_for(item)
    branch = f"spec/{replacement}"
    if expected_branch and branch != expected_branch:
        raise Stop(f"{item}: branch mismatch ({branch} != {expected_branch})")
    head = git("rev-parse", "--verify", f"refs/heads/{branch}^{{commit}}")
    if expected_head and head != expected_head:
        raise Stop(f"{item}: reviewed head mismatch ({head[:7]} != {expected_head[:7]})")
    review_path = f".sdd-lite/specs/{replacement}/review.md"
    review = tree_file(head, review_path)
    if not review or not re.search(r"\*\*Status:\*\*\s*complete\b", review, re.I):
        raise Stop(f"{item}: committed complete Review is missing")
    if git("log", "-1", "--format=%H", head, "--", review_path) != head:
        raise Stop(f"{item}: branch advanced after Review")
    return replacement, branch, head, review.rstrip()


def _parse_verifier_evidence(evidence_path, item=None, branch=None, head=None):
    if not evidence_path:
        return None, None
    path = pathlib.Path(evidence_path)
    if not path.exists():
        return None, None
    raw = path.read_text().strip()
    if not raw:
        return None, None
    data = json.loads(raw)
    if item and data.get("item") and data["item"] != item:
        raise Stop(f"{item}: verifier evidence item mismatch")
    if branch and data.get("branch") and data["branch"] != branch:
        raise Stop(f"{item}: verifier evidence branch mismatch")
    if head and data.get("head") and data["head"] != head:
        raise Stop(f"{item}: verifier evidence head mismatch")
    v_ref = data.get("ref")
    v_sha = data.get("sha")
    if not v_ref or not v_sha or not re.fullmatch(r"[0-9a-f]{40}", str(v_sha)):
        raise Stop(f"{item or 'batch'}: invalid verifier evidence ref/sha")
    return str(v_ref), str(v_sha)


def record_host_proof(mode, items_spec, branch, head, deliver_hook, verify_hook, evidence_path=None):
    meta = draft_meta_dir() / "items"
    meta.mkdir(parents=True, exist_ok=True)
    item_list = [arg.partition(":")[0] for arg in items_spec if arg]
    v_ref, v_sha = _parse_verifier_evidence(
        evidence_path,
        item=item_list[0] if len(item_list) == 1 else None,
        branch=branch if len(item_list) == 1 else None,
        head=head if len(item_list) == 1 else None,
    )
    for item in item_list:
        replacement, item_branch, item_head, _ = _verified_review_at_head(
            item,
            expected_branch=branch if len(item_list) == 1 else None,
            expected_head=head if len(item_list) == 1 else None,
        )
        record = {
            "item": item,
            "replacement": replacement if replacement != item else None,
            "branch": item_branch,
            "head": item_head,
            "mode": mode,
            "deliver_hook": deliver_hook,
            "verify_hook": verify_hook or None,
            "batch_items": item_list,
            "batch_last_branch": branch,
            "batch_last_head": head,
            "verified_ref": v_ref,
            "verified_sha": v_sha,
        }
        _write_bytes_atomic(meta / f"{item}.json", json.dumps(record).encode("utf-8"))


def finalize_host_draft(mode, requested_items):
    meta = draft_meta_dir() / "items"
    entries = []
    seen = set()
    for arg in requested_items:
        item = arg.partition(":")[0]
        if item in seen:
            continue
        seen.add(item)
        if not delivered(item):
            raise Stop(f"{item}: missing host delivery marker")
        proof_file = meta / f"{item}.json"
        if not proof_file.exists():
            raise Stop(f"{item}: missing verified host hook proof")
        proof = json.loads(proof_file.read_text())
        replacement, branch, head, review = _verified_review_at_head(
            item,
            expected_branch=proof.get("branch"),
            expected_head=proof.get("head"),
        )
        hooks = f"`{proof['deliver_hook']}` succeeded"
        if proof.get("verify_hook"):
            hooks += f"; `{proof['verify_hook']}` succeeded"
        else:
            hooks += "; no separate verifier configured"
        if proof.get("verified_ref") and proof.get("verified_sha"):
            hooks += f"; verified `{proof['verified_ref']}` at `{proof['verified_sha']}`"
        entries.append({
            "item": item,
            "replacement": replacement if replacement != item else None,
            "branch": branch,
            "head": head,
            "review_result": "complete",
            "review": review,
            "evidence": f"host {mode}; {hooks}",
        })
    content = render_consolidated_draft(entries, f"host {mode}")
    dest = write_owned_draft(content)
    log(f"RELEASE_DRAFT {dest}")


def cmd_delivery_summary(args):
    sections = delivery_sections(args)
    print("# Delivery summary\n\n" + "\n".join(section["pr"].removeprefix("# Delivery summary\n\n") for section in sections))
    return 0


def cmd_projection_data(args):
    print(json.dumps(delivery_sections(args)))
    return 0


def cmd_delivered_list(args):
    import functools
    entries = []
    for idx, arg in enumerate(args):
        item = arg.partition(":")[0]
        if not delivered(item) and not privately_ready(item):
            continue
        number = replacement_for(item)[0][:3]
        sha = state_path(item, "delivered" if delivered(item) else "private-ready").read_text().strip()
        branches = [b for b in git("branch", "--list", f"spec/{number}-*", "--format=%(refname:short)").splitlines() if b]
        branch = branches[0] if branches else f"spec/{replacement_for(item)[0]}"
        entries.append((idx, item, branch, sha))

    def compare(a, b):
        if a[3] != b[3] and private_has_base():
            if is_private_ancestor(a[3], b[3]):
                return -1
            if is_private_ancestor(b[3], a[3]):
                return 1
        return -1 if a[0] < b[0] else (1 if a[0] > b[0] else 0)

    entries.sort(key=functools.cmp_to_key(compare))
    for _, item, branch, _ in entries:
        print(f"{item} {branch}")
    return 0


# Release bootstrap: v1 delivered 021 and paused before v2 selection (S021-07).

def bootstrap_checkpoint_present():
    return (RUN / f"{BOOTSTRAP_ITEM[:3]}.delivered").exists() or bootstrap_record().exists()


def bootstrap_record():
    return RUN / f"{BOOTSTRAP_ITEM[:3]}.bootstrap"


def committed_migration(ref):
    """The committed Init migration has the new layout and neither the legacy root nor the marker."""
    if tree_file(ref, ".sdd-lite/project-context.md") is None or tree_file(ref, ".sdd-lite-migration.json") is not None:
        return False
    return not git("ls-tree", "-r", "--name-only", ref, "--", ".specs").strip()


def bootstrap_proof():
    """Validate the v1 checkpoint against the marker, the reviewed branch and the public release; return its record."""
    item, marker = BOOTSTRAP_ITEM, RUN / f"{BOOTSTRAP_ITEM[:3]}.delivered"
    marked = marker.read_text().strip() if marker.is_file() else ""
    if not re.fullmatch(r"[0-9a-f]{40}", marked):
        raise Stop(f"{item}: v1 delivery marker is missing or invalid")
    if not private_has_base() or not is_private_ancestor(marked):
        raise Stop(f"{item}: v1 marked commit is not reachable from private {BASE}")
    reviewed = git("rev-parse", "--verify", f"refs/heads/{BOOTSTRAP_BRANCH}^{{commit}}")
    if not is_ancestor(reviewed, marked):
        raise Stop(f"{item}: reviewed {BOOTSTRAP_BRANCH} head is not in the v1 marked history")
    if not review_complete(tree_file(reviewed, f".specs/features/{item}/review.md") or ""):
        raise Stop(f"{item}: v1 Review on {BOOTSTRAP_BRANCH} is missing or incomplete")
    public = subprocess.run(["git", "rev-parse", "--verify", f"refs/remotes/origin/{BASE}^{{commit}}"], capture_output=True, text=True)
    if public.returncode:
        raise Stop(f"{item}: fetched public {BASE} is missing; the host preflight must fetch origin")
    public = public.stdout.strip()
    if not is_ancestor(marked, public):
        raise Stop(f"{item}: v1 marked commit is not in fetched public {BASE}")
    for ref in (f"refs/heads/{BASE}", f"refs/remotes/origin/{BASE}"):
        if not committed_migration(ref):
            raise Stop(f"{item}: {ref} lacks the committed Init migration")
    return {"item": item, "branch": BOOTSTRAP_BRANCH, "reviewed": reviewed, "marked": marked, "public": public}


def cmd_bootstrap_import(args):
    """Host preflight: the host passes the counts and branch of its v1 logbook lines, the container verifies the rest."""
    if len(args) != 3:
        print("usage: deliver.py --bootstrap-import DELIVERED_LINES PAUSE_LINES BRANCH", file=sys.stderr)
        return 1
    delivered_lines, pause_lines, branch = args
    if not bootstrap_checkpoint_present() and delivered_lines == "0" and pause_lines == "0":
        print("bootstrap: no v1 checkpoint for 021")
        return 0
    try:
        if (delivered_lines, pause_lines, branch) != ("1", "1", BOOTSTRAP_BRANCH):
            raise Stop(f"host logbook needs one DELIVERED_AND_VERIFIED and one BOOTSTRAP_PAUSE line for {BOOTSTRAP_ITEM} on {BOOTSTRAP_BRANCH}")
        proof = bootstrap_proof()
    except Stop as error:
        print(f"bootstrap: {error}", file=sys.stderr)
        return 1
    bootstrap_record().write_text(json.dumps(proof, sort_keys=True))
    log(f"{BOOTSTRAP_ITEM}: BOOTSTRAP_IMPORTED (marked {proof['marked'][:7]}, reviewed {proof['reviewed'][:7]})")
    print(f"bootstrap: imported verified v1 delivery of {BOOTSTRAP_ITEM}")
    return 0


def bootstrap_guard():
    """Before selection, a present v1 checkpoint needs its imported record, which must still match."""
    if not bootstrap_checkpoint_present():
        return
    keys = ("item", "branch", "reviewed", "marked")
    try:
        recorded = json.loads(bootstrap_record().read_text())
    except (OSError, ValueError):
        recorded = {}
    if not recorded:
        raise Stop(f"{BOOTSTRAP_ITEM}: v1 bootstrap checkpoint is not imported; run sh \"$SDD_SKILL/scripts/host-deliver.sh\" --bootstrap-import on the host first")
    current = bootstrap_proof()
    if any(recorded.get(key) != current[key] for key in keys):
        raise Stop(f"{BOOTSTRAP_ITEM}: imported v1 proof changed; rerun the host bootstrap preflight")


def main():
    argv = sys.argv[1:]
    if argv and argv[0] == "--bridge-config":
        for row in bridge_lines():
            print(row)
        return 0
    if argv and argv[0] == "--bootstrap-import":
        return cmd_bootstrap_import(argv[1:])
    if argv and argv[0] == "--projection-data":
        return cmd_projection_data(argv[1:])
    if argv and argv[0] == "--delivery-summary":
        return cmd_delivery_summary(argv[1:])
    if argv and argv[0] == "--mark-batch-delivered":
        return cmd_mark_batch_delivered(argv[1:])
    if argv and argv[0] == "--is-delivered":
        return cmd_is_delivered(argv[1:])
    if argv and argv[0] == "--is-privately-ready":
        return cmd_is_privately_ready(argv[1:])
    if argv and argv[0] == "--ready-info":
        return cmd_ready_info(argv[1:])
    if argv and argv[0] == "--mark-delivered":
        return cmd_mark_delivered(argv[1:])
    if argv and argv[0] == "--delivered-list":
        return cmd_delivered_list(argv[1:])
    if argv and argv[0] == "--draft-park":
        park_owned_draft()
        return 0
    if argv and argv[0] == "--draft-restore":
        restore_parked_draft()
        return 0
    if argv and argv[0] == "--record-host-proof":
        # --record-host-proof <mode> <branch> <head> <deliver_hook> <verify_hook> <evidence_file> <item>...
        mode, branch, head, d_hook, v_hook, ev_file = argv[1:7]
        record_host_proof(mode, argv[7:], branch, head, d_hook, v_hook, ev_file)
        return 0
    if argv and argv[0] == "--finalize-host-draft":
        finalize_host_draft(argv[1], argv[2:])
        return 0
    host_batch = "--host-batch" in argv
    defer_integrate = "--defer-integrate" in argv
    arguments = [argument for argument in argv if argument not in ("--check", "--defer-integrate", "--host-batch")]
    items = {name: [need for need in needs.split(",") if need] for name, _, needs in (argument.partition(":") for argument in arguments)}
    if not items:
        raise Stop("no items given")
    bootstrap_guard()
    for item, needs in items.items():
        replacement, seed = replacement_for(item)
        if seed and not state_path(item, "owner").exists() and not state_path(item, "delivered").exists():
            verify_seed(item, replacement, seed)
        for need in needs:
            replacement_for(need)
    park_owned_draft()
    problems = prepare(items)
    if problems or "--check" in sys.argv:
        if not host_batch and not defer_integrate:
            restore_parked_draft()
        log("CHECK " + ("; ".join(problems) or "OK"))
        return bool(problems)
    try:
        if git("status", "--porcelain"):
            guard_dirty_backlog()
            branch = git("branch", "--show-current")
            owner_item = next(
                (item for item in items if (state_path(item, "owner")).exists() and json.loads((state_path(item, "owner")).read_text())["branch"] == branch),
                None,
            )
            if owner_item is None:
                raise Stop("uncommitted changes on non-owned branch")
            checkpoint(owner_item)
        began, blocked = time.time(), []
        write_status_snapshot(state="active", active_item=None, stage="started", wave=None, tasks=[], cli=None, model=None)
        log(f"STARTED {', '.join(items)}")
        for item, needs in items.items():
            if delivered(item) or (host_batch and privately_ready(item)):
                log(f"{item}: already delivered or privately ready")
                continue
            if set(needs) & set(blocked):
                log(f"{item}: skipped, depends on {', '.join(set(needs) & set(blocked))}")
                blocked.append(item)
                continue
            if any(not delivered(need) and not (host_batch and privately_ready(need)) for need in needs):
                blocked.append(item)
                log(f"{item}: skipped, missing dependency")
                continue
            totals = {"start": time.time(), "waited": 0.0}
            log(f"{item}: start")
            write_status_snapshot(state="active", active_item=item, stage="deliver", wave=None, tasks=[])
            try:
                deliver(item, totals, defer_integrate=defer_integrate, host_batch=host_batch)
                result = "DELIVERED"
            except (Stop, OSError, ValueError, subprocess.SubprocessError) as error:
                blocked.append(item)
                result = f"BLOCKED: {excerpt(error)}"
                if git("branch", "--show-current").startswith(f"spec/{replacement_for(item)[0][:3]}-"):
                    checkpoint(item)
                elif git("status", "--porcelain"):
                    raise Stop(f"{result}; it left uncommitted changes outside its spec branch")
            write_status_snapshot(active_item=None, stage=None, wave=None, tasks=[], cli=None, model=None)
            log(f"{item}: {result} ({(time.time() - totals['start']) / 60:.1f} min, {totals.get('calls', 0)} sessions)")
        if not blocked and not host_batch and not defer_integrate:
            finalize_local_draft(list(items))
        elif not host_batch and not defer_integrate:
            restore_parked_draft()
        log(f"FINISHED in {(time.time() - began) / 60:.1f} min, blocked: {', '.join(blocked) or 'none'}")
        return bool(blocked)
    except BaseException:
        if not host_batch and not defer_integrate:
            try:
                restore_parked_draft()
            except Exception as restore_error:
                log(f"DRAFT_RESTORE_ERROR: {excerpt(restore_error)}")
        raise
    finally:
        write_status_snapshot(state="idle", active_item=None, stage=None, wave=None, tasks=[], cli=None, model=None)


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] in ("--draft-park", "--draft-restore", "--bridge-config"):
        sys.exit(main())
    RUN.mkdir(parents=True, exist_ok=True)
    with (RUN / "lock").open("w") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            sys.exit(main())
        except BlockingIOError:
            sys.exit("another run is active")
        except Exception as error:  # the logbook must always say how the run ended
            log(f"FINISHED with an error: {excerpt(error)}")
            sys.exit(1)
