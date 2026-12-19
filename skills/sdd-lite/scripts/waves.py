"""Validated wave execution primitives for the autopilot runner (spec 022, T022-02).

Parses an approved Plan's tasks and `## Execution waves`, validates them before
any dispatch, and runs each wave's tasks concurrently in isolated per-attempt
workspaces. Workers and integration are injected callables: this module starts
no agent and runs no git command. Integration and evidence writes happen one at
a time, in plan order, so no worker overwrites another's changes. Failed work is
never deleted; its workspace is kept as evidence. Standard library only.
"""
from __future__ import annotations

import re
import threading
from collections.abc import Callable, Mapping, Sequence
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path

STAGE_KEYS = ("spec", "plan", "review", "approver", "code", "retry")
COMPLEXITY_LEVELS = range(1, 5)
TASK_ID = re.compile(r"T\d+-\d+")
TASK_HEADER = re.compile(r"^- \*\*(T\d+-\d+)\s+—\s+(.+?)\*\*\s*$")
FIELD = re.compile(r"^\s+- \*\*([^*:]+):\*\*\s*(.*?)\s*$")
WAVE_LINE = re.compile(r"^- \*\*Wave (\d+):\*\*\s*(.*?)\s*$")
BACKTICKED = re.compile(r"`([^`]+)`")

PENDING, VERIFIED, INTEGRATED, FAILED, BLOCKED = "pending", "verified", "integrated", "failed", "blocked"


class WaveError(Exception):
    """Invalid Plan or stage configuration; raised before any dispatch."""


class DispatchError(WaveError):
    """A dispatch precondition is unmet (for example an unintegrated dependency)."""


@dataclass(frozen=True)
class Task:
    id: str
    title: str
    write_paths: tuple[str, ...]
    dependencies: tuple[str, ...] = ()
    complexity: int | None = None
    gate: str = ""


@dataclass(frozen=True)
class Plan:
    tasks: Mapping[str, Task]
    waves: tuple[tuple[str, ...], ...]


@dataclass(frozen=True)
class Assignment:
    task: Task
    attempt: int
    complexity: int
    workspace: Path


@dataclass(frozen=True)
class WorkerResult:
    ok: bool
    commit: str | None = None
    changed_paths: tuple[str, ...] = ()
    error: str = ""


@dataclass
class TaskOutcome:
    task_id: str
    status: str = PENDING
    attempts: int = 0
    errors: list[str] = field(default_factory=list)
    assignment: Assignment | None = None
    result: WorkerResult | None = None


@dataclass
class PlanRun:
    status: str  # "complete" or "blocked"
    outcomes: dict[str, TaskOutcome]
    stopped_at_wave: int | None = None


Worker = Callable[[Assignment], WorkerResult]
Integrator = Callable[[Assignment, WorkerResult], None]


def normalize_path(raw: str) -> str:
    text = raw.strip().replace("\\", "/")
    if not text or text.startswith("/") or re.match(r"^[A-Za-z]:", text):
        raise WaveError(f"path must be relative: {raw!r}")
    parts = []
    for part in text.split("/"):
        if part in ("", "."):
            continue
        if part == "..":
            raise WaveError(f"path escapes the repository: {raw!r}")
        parts.append(part)
    if not parts:
        raise WaveError(f"path names no file: {raw!r}")
    return "/".join(parts)


def _within(path: str, prefix: str) -> bool:
    return path == prefix or path.startswith(prefix + "/")


def _overlaps(a: str, b: str) -> bool:
    return _within(a, b) or _within(b, a)


def parse_plan(text: str) -> Plan:
    """Parse and validate a Plan's tasks and waves; raises WaveError on any defect."""
    raw: dict[str, dict[str, str]] = {}
    titles: dict[str, str] = {}
    wave_rows: list[tuple[int, str]] = []
    current: str | None = None
    in_waves = False
    for line in text.splitlines():
        if line.startswith("## "):
            in_waves = line[3:].strip().lower() == "execution waves"
            current = None
            continue
        if in_waves:
            if not line.lstrip().startswith("- "):
                continue
            match = WAVE_LINE.match(line)
            if not match:
                raise WaveError(f"unrecognized line in Execution waves: {line.strip()!r}")
            wave_rows.append((int(match.group(1)), match.group(2)))
            continue
        match = TASK_HEADER.match(line)
        if match:
            task_id = match.group(1)
            if task_id in raw:
                raise WaveError(f"duplicate task definition {task_id}")
            raw[task_id] = {}
            titles[task_id] = match.group(2)
            current = task_id
            continue
        if line.startswith("- "):
            current = None
            continue
        if current is not None:
            match = FIELD.match(line)
            if match:
                key = match.group(1).strip()
                if key in raw[current]:
                    raise WaveError(f"duplicate field {key!r} in {current}")
                raw[current][key] = match.group(2)

    tasks: dict[str, Task] = {}
    for task_id, fields in raw.items():
        if "Write paths" not in fields:
            raise WaveError(f"{task_id} declares no Write paths")
        paths = tuple(normalize_path(p) for p in BACKTICKED.findall(fields["Write paths"]))
        if not paths:
            raise WaveError(f"{task_id} write paths must be backticked repository paths")
        deps_text = fields.get("Dependencies", "None").strip().rstrip(".")
        deps = tuple(TASK_ID.findall(deps_text))
        if not deps and deps_text.lower() != "none":
            raise WaveError(f"{task_id} dependencies must be task IDs or None")
        complexity = None
        if "Complexity" in fields:
            value = fields["Complexity"].strip().rstrip(".")
            if not re.fullmatch(r"[1-4]", value):
                raise WaveError(f"{task_id} complexity must be 1..4, got {value!r}")
            complexity = int(value)
        tasks[task_id] = Task(task_id, titles[task_id], paths, deps, complexity, fields.get("Gate", ""))

    if not tasks:
        raise WaveError("plan declares no tasks")
    if not wave_rows:
        raise WaveError("plan has no Execution waves section")
    numbers = [number for number, _ in wave_rows]
    if numbers != list(range(1, len(numbers) + 1)):
        raise WaveError(f"wave numbers must run 1..N in order, got {numbers}")
    waves = []
    for number, body in wave_rows:
        leftover = re.sub(r"\band\b|[\s,.]", "", TASK_ID.sub("", body))
        if leftover:
            raise WaveError(f"Wave {number} lists non-task text: {leftover!r}")
        ids = tuple(TASK_ID.findall(body))
        if not ids:
            raise WaveError(f"Wave {number} is empty")
        waves.append(ids)
    plan = Plan(tasks=tasks, waves=tuple(waves))
    validate_plan(plan)
    return plan


def load_plan(path: str | Path) -> Plan:
    return parse_plan(Path(path).read_text(encoding="utf-8"))


def validate_plan(plan: Plan) -> None:
    """Check placement, disjoint writes per wave and dependency order before dispatch."""
    placed: dict[str, int] = {}
    for index, wave in enumerate(plan.waves):
        for task_id in wave:
            if task_id not in plan.tasks:
                raise WaveError(f"Wave {index + 1} lists unknown task {task_id}")
            if task_id in placed:
                raise WaveError(f"{task_id} is listed more than once in the waves")
            placed[task_id] = index
    unscheduled = [task_id for task_id in plan.tasks if task_id not in placed]
    if unscheduled:
        raise WaveError(f"tasks not scheduled in any wave: {', '.join(unscheduled)}")
    for index, wave in enumerate(plan.waves):
        for position, first_id in enumerate(wave):
            for second_id in wave[position + 1:]:
                for first in plan.tasks[first_id].write_paths:
                    for second in plan.tasks[second_id].write_paths:
                        if _overlaps(first, second):
                            raise WaveError(
                                f"Wave {index + 1}: {first_id} ({first}) and "
                                f"{second_id} ({second}) write overlapping paths"
                            )
        for task_id in wave:
            for dep in plan.tasks[task_id].dependencies:
                if dep not in plan.tasks:
                    raise WaveError(f"{task_id} depends on unknown task {dep}")
                if placed[dep] >= index:
                    raise WaveError(f"{task_id} depends on {dep}, which is not in an earlier wave")


def validate_stage_defaults(stage_defaults: Mapping[str, int]) -> None:
    missing = [key for key in STAGE_KEYS if key not in stage_defaults]
    if missing:
        raise WaveError(f"stage_defaults missing: {', '.join(missing)}")
    for key in STAGE_KEYS:
        value = stage_defaults[key]
        if isinstance(value, bool) or not isinstance(value, int) or value not in COMPLEXITY_LEVELS:
            raise WaveError(f"stage_defaults[{key!r}] must be an integer 1..4, got {value!r}")


def task_complexity(task: Task, stage_defaults: Mapping[str, int]) -> int:
    return task.complexity if task.complexity is not None else stage_defaults["code"]


def attempt_complexity(task: Task, attempt: int, stage_defaults: Mapping[str, int]) -> int:
    """First attempt uses the task's complexity; retries escalate to the retry level, never lower."""
    base = task_complexity(task, stage_defaults)
    if attempt == 1:
        return base
    return max(base, stage_defaults["retry"])


def verify_result(task: Task, result: WorkerResult) -> str | None:
    """Return the reason a worker result cannot be integrated, or None when it is verified."""
    if not result.ok:
        return result.error or "worker reported failure"
    if not result.commit:
        return "worker reported success without a task commit"
    for raw in result.changed_paths:
        try:
            path = normalize_path(raw)
        except WaveError as exc:
            return f"invalid changed path: {exc}"
        if not any(_within(path, declared) for declared in task.write_paths):
            return f"changed path outside declared write paths: {path}"
    return None


def _run_task(
    task: Task,
    worker: Worker,
    attempts: int,
    stage_defaults: Mapping[str, int],
    workspace_root: Path,
) -> TaskOutcome:
    outcome = TaskOutcome(task.id)
    for attempt in range(1, attempts + 1):
        assignment = Assignment(
            task=task,
            attempt=attempt,
            complexity=attempt_complexity(task, attempt, stage_defaults),
            workspace=workspace_root / f"{task.id}-attempt-{attempt}",
        )
        outcome.attempts = attempt
        try:
            assignment.workspace.mkdir(parents=True, exist_ok=True)
            result = worker(assignment)
            if not isinstance(result, WorkerResult):
                result = WorkerResult(ok=False, error="worker returned no WorkerResult")
        except Exception as exc:  # a crashed worker is a failed attempt, not a crashed run
            result = WorkerResult(ok=False, error=f"worker raised {type(exc).__name__}: {exc}")
        problem = verify_result(task, result)
        if problem is None:
            outcome.status = VERIFIED
            outcome.assignment = assignment
            outcome.result = result
            return outcome
        outcome.errors.append(f"attempt {attempt}: {problem}")
    outcome.status = FAILED
    return outcome


class EvidenceLog:
    """Append-only evidence lines; writes are serialized so entries never interleave."""

    def __init__(self, path: str | Path, redact: Callable[[str], str] | None = None):
        self.path = Path(path)
        self._redact = redact or (lambda text: text)
        self._lock = threading.Lock()

    def append(self, line: str) -> None:
        text = self._redact(line).replace("\n", " ").rstrip() + "\n"
        with self._lock:
            with self.path.open("a", encoding="utf-8") as handle:
                handle.write(text)


def _evidence_line(outcome: TaskOutcome) -> str:
    parts = [f"{outcome.task_id} {outcome.status} attempts={outcome.attempts}"]
    if outcome.status == INTEGRATED and outcome.result is not None:
        parts.append(f"commit={outcome.result.commit}")
    if outcome.errors:
        parts.append("; ".join(outcome.errors))
    return " ".join(parts)


def run_wave(
    tasks: Sequence[Task],
    worker: Worker,
    integrate: Integrator,
    stage_defaults: Mapping[str, int],
    *,
    attempts: int,
    workspace_root: str | Path,
    verified: set[str],
    max_workers: int | None = None,
    evidence: EvidenceLog | None = None,
) -> dict[str, TaskOutcome]:
    """Run one wave concurrently, then integrate verified results serially in plan order.

    `verified` holds the IDs already integrated by earlier waves; any dependency
    missing from it blocks dispatch before a worker starts.
    """
    if attempts < 1:
        raise WaveError("attempts must be at least 1")
    for task in tasks:
        unmet = [dep for dep in task.dependencies if dep not in verified]
        if unmet:
            raise DispatchError(f"{task.id} has unmet dependencies: {', '.join(unmet)}")
    workers = len(tasks) if max_workers is None else max_workers
    if workers < 1:
        raise WaveError("max_workers must be at least 1")
    root = Path(workspace_root)
    with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        futures = {
            task.id: pool.submit(_run_task, task, worker, attempts, stage_defaults, root)
            for task in tasks
        }
        outcomes = {task_id: future.result() for task_id, future in futures.items()}
    for task in tasks:
        outcome = outcomes[task.id]
        if outcome.status == VERIFIED:
            try:
                integrate(outcome.assignment, outcome.result)
                outcome.status = INTEGRATED
            except Exception as exc:
                outcome.status = FAILED
                outcome.errors.append(f"integration failed: {type(exc).__name__}: {exc}")
        if evidence is not None:
            evidence.append(_evidence_line(outcome))
    return outcomes


def run_plan(
    plan: Plan,
    worker: Worker,
    integrate: Integrator,
    stage_defaults: Mapping[str, int],
    *,
    attempts: int,
    workspace_root: str | Path,
    max_workers: int | None = None,
    evidence: EvidenceLog | None = None,
) -> PlanRun:
    """Run waves in order. A later wave starts only if every earlier task integrated."""
    validate_stage_defaults(stage_defaults)
    integrated: set[str] = set()
    outcomes: dict[str, TaskOutcome] = {}
    for index, wave in enumerate(plan.waves):
        tasks = [plan.tasks[task_id] for task_id in wave]
        results = run_wave(
            tasks, worker, integrate, stage_defaults, attempts=attempts,
            workspace_root=workspace_root, verified=integrated,
            max_workers=max_workers, evidence=evidence,
        )
        outcomes.update(results)
        integrated.update(task_id for task_id, o in results.items() if o.status == INTEGRATED)
        if any(o.status != INTEGRATED for o in results.values()):
            for later in plan.waves[index + 1:]:
                for task_id in later:
                    blocked = TaskOutcome(
                        task_id, status=BLOCKED,
                        errors=[f"not started: wave {index + 1} did not complete"],
                    )
                    outcomes[task_id] = blocked
                    if evidence is not None:
                        evidence.append(_evidence_line(blocked))
            return PlanRun("blocked", outcomes, stopped_at_wave=index + 1)
    return PlanRun("complete", outcomes)
