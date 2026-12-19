"""Deterministic tests for the validated wave execution primitives (spec 022, T022-02).

Uses only fake workers (in-process callables), temporary directories and
barriers; no git, credentials or agent calls. Run: python3 .autopilot/test_waves.py
"""
import importlib.util
import pathlib
import sys
import tempfile
import threading
import time
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
MODULE_PATH = ROOT / "skills" / "sdd-lite" / "scripts" / "waves.py"

_spec = importlib.util.spec_from_file_location("waves", MODULE_PATH)
waves = importlib.util.module_from_spec(_spec)
sys.modules["waves"] = waves  # dataclasses need the module registered
_spec.loader.exec_module(waves)

STAGES = {"spec": 2, "plan": 3, "review": 3, "approver": 4, "code": 2, "retry": 3}


def task_block(task_id, paths, deps="None", complexity=None):
    lines = [
        f"- **{task_id} — Task {task_id}.**",
        "  - **Requirements:** S022-02.",
        "  - **Write paths:** " + ", ".join(f"`{p}`" for p in paths) + ".",
        f"  - **Dependencies:** {deps}.",
    ]
    if complexity is not None:
        lines.append(f"  - **Complexity:** {complexity}")
    lines.append("  - **Gate:** `python3 .autopilot/test_waves.py`.")
    return "\n".join(lines)


def make_plan(blocks, wave_lines):
    waves_text = "\n".join(f"- **Wave {i}:** {w}." for i, w in enumerate(wave_lines, 1))
    return (
        "# PLAN — Sample\n\n## Tasks\n\n" + "\n\n".join(blocks)
        + "\n\n## Execution waves\n\n" + waves_text + "\n\n## Risks\n\nNone.\n"
    )


class FakeWorker:
    """Records calls; behaviour maps a task ID to a callable(assignment) -> result."""

    def __init__(self, behaviour=None):
        self.behaviour = behaviour or {}
        self.calls = []
        self.lock = threading.Lock()

    def __call__(self, assignment):
        with self.lock:
            self.calls.append((assignment.task.id, assignment.attempt, assignment.complexity))
        behaviour = self.behaviour.get(assignment.task.id)
        if behaviour is not None:
            return behaviour(assignment)
        return waves.WorkerResult(
            ok=True, commit=f"c-{assignment.task.id}", changed_paths=assignment.task.write_paths
        )


class Recorder:
    def __init__(self, fail=()):
        self.integrated = []
        self.fail = set(fail)
        self.lock = threading.Lock()

    def __call__(self, assignment, result):
        with self.lock:
            if assignment.task.id in self.fail:
                raise RuntimeError("merge conflict")
            self.integrated.append(assignment.task.id)


def failing(message="tests red"):
    return lambda a: waves.WorkerResult(ok=False, error=message)


class ParseTests(unittest.TestCase):
    def test_parses_tasks_dependencies_complexity_and_waves(self):
        text = make_plan(
            [
                task_block("T022-01", ["a/one.py", "a/test_one.py"], complexity=3),
                task_block("T022-02", ["b/two.py"]),
                task_block("T022-03", ["c/three.py"], deps="T022-01, T022-02"),
            ],
            ["T022-01, T022-02", "T022-03"],
        )
        plan = waves.parse_plan(text)
        self.assertEqual(list(plan.tasks), ["T022-01", "T022-02", "T022-03"])
        self.assertEqual(plan.tasks["T022-01"].write_paths, ("a/one.py", "a/test_one.py"))
        self.assertEqual(plan.tasks["T022-01"].complexity, 3)
        self.assertIsNone(plan.tasks["T022-02"].complexity)
        self.assertEqual(plan.tasks["T022-03"].dependencies, ("T022-01", "T022-02"))
        self.assertEqual(plan.waves, (("T022-01", "T022-02"), ("T022-03",)))

    def test_paths_are_normalized_and_compared_by_component(self):
        self.assertEqual(waves.normalize_path("./a//b.py/"), "a/b.py")
        self.assertFalse(waves._overlaps("scripts", "scripts_extra/x.py"))
        self.assertTrue(waves._overlaps("scripts", "scripts/x.py"))
        self.assertTrue(waves._overlaps("scripts/x.py", "scripts"))

    def test_rejects_escaping_or_absolute_paths(self):
        for bad in ("../outside.py", "/etc/passwd", "C:/x.py", "."):
            with self.subTest(path=bad), self.assertRaises(waves.WaveError):
                waves.normalize_path(bad)
        text = make_plan([task_block("T022-01", ["../outside.py"])], ["T022-01"])
        with self.assertRaises(waves.WaveError):
            waves.parse_plan(text)

    def test_rejects_invalid_complexity(self):
        for bad in ("5", "0", "high"):
            text = make_plan([task_block("T022-01", ["a.py"], complexity=bad)], ["T022-01"])
            with self.subTest(complexity=bad), self.assertRaises(waves.WaveError):
                waves.parse_plan(text)

    def test_rejects_duplicate_task_definitions(self):
        text = make_plan(
            [task_block("T022-01", ["a.py"]), task_block("T022-01", ["b.py"])], ["T022-01"]
        )
        with self.assertRaises(waves.WaveError):
            waves.parse_plan(text)

    def test_rejects_task_without_write_paths(self):
        block = "- **T022-01 — No paths.**\n  - **Dependencies:** None."
        with self.assertRaises(waves.WaveError):
            waves.parse_plan(make_plan([block], ["T022-01"]))

    def test_rejects_missing_waves_section(self):
        text = "# PLAN\n\n## Tasks\n\n" + task_block("T022-01", ["a.py"]) + "\n"
        with self.assertRaises(waves.WaveError):
            waves.parse_plan(text)

    def test_rejects_duplicate_task_in_waves(self):
        text = make_plan(
            [task_block("T022-01", ["a.py"]), task_block("T022-02", ["b.py"])],
            ["T022-01, T022-01", "T022-02"],
        )
        with self.assertRaises(waves.WaveError):
            waves.parse_plan(text)

    def test_rejects_unscheduled_and_unknown_tasks(self):
        unscheduled = make_plan(
            [task_block("T022-01", ["a.py"]), task_block("T022-02", ["b.py"])], ["T022-01"]
        )
        unknown = make_plan([task_block("T022-01", ["a.py"])], ["T022-01, T022-09"])
        for text in (unscheduled, unknown):
            with self.subTest(), self.assertRaises(waves.WaveError):
                waves.parse_plan(text)

    def test_rejects_non_sequential_wave_numbers(self):
        text = make_plan([task_block("T022-01", ["a.py"])], ["T022-01"]).replace(
            "**Wave 1:**", "**Wave 2:**"
        )
        with self.assertRaises(waves.WaveError):
            waves.parse_plan(text)

    def test_rejects_overlapping_write_paths_in_one_wave(self):
        exact = make_plan(
            [task_block("T022-01", ["x/a.py"]), task_block("T022-02", ["x/a.py"])],
            ["T022-01, T022-02"],
        )
        directory = make_plan(
            [task_block("T022-01", ["x"]), task_block("T022-02", ["x/a.py"])],
            ["T022-01, T022-02"],
        )
        for text in (exact, directory):
            with self.subTest(), self.assertRaises(waves.WaveError):
                waves.parse_plan(text)

    def test_same_paths_in_different_waves_are_allowed(self):
        text = make_plan(
            [task_block("T022-01", ["x/a.py"]), task_block("T022-02", ["x/a.py"], deps="T022-01")],
            ["T022-01", "T022-02"],
        )
        self.assertEqual(waves.parse_plan(text).waves, (("T022-01",), ("T022-02",)))

    def test_rejects_dependency_in_same_or_later_wave(self):
        same = make_plan(
            [task_block("T022-01", ["a.py"]), task_block("T022-02", ["b.py"], deps="T022-01")],
            ["T022-01, T022-02"],
        )
        later = make_plan(
            [task_block("T022-01", ["a.py"], deps="T022-02"), task_block("T022-02", ["b.py"])],
            ["T022-01", "T022-02"],
        )
        unknown = make_plan([task_block("T022-01", ["a.py"], deps="T022-07")], ["T022-01"])
        for text in (same, later, unknown):
            with self.subTest(), self.assertRaises(waves.WaveError):
                waves.parse_plan(text)

    def test_stage_defaults_are_validated(self):
        waves.validate_stage_defaults(STAGES)
        missing = {k: v for k, v in STAGES.items() if k != "retry"}
        with self.assertRaises(waves.WaveError):
            waves.validate_stage_defaults(missing)
        with self.assertRaises(waves.WaveError):
            waves.validate_stage_defaults({**STAGES, "code": 5})


class ComplexityTests(unittest.TestCase):
    def test_task_complexity_falls_back_to_code_default(self):
        plain = waves.Task("T1", "t", ("a.py",))
        sized = waves.Task("T2", "t", ("b.py",), complexity=1)
        self.assertEqual(waves.task_complexity(plain, STAGES), STAGES["code"])
        self.assertEqual(waves.task_complexity(sized, STAGES), 1)

    def test_retries_escalate_to_retry_complexity_without_lowering(self):
        sized = waves.Task("T1", "t", ("a.py",), complexity=1)
        big = waves.Task("T2", "t", ("b.py",), complexity=4)
        self.assertEqual(waves.attempt_complexity(sized, 1, STAGES), 1)
        self.assertEqual(waves.attempt_complexity(sized, 2, STAGES), STAGES["retry"])
        self.assertEqual(waves.attempt_complexity(big, 2, STAGES), 4)


class DispatchTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def plan(self, blocks, wave_lines):
        return waves.parse_plan(make_plan(blocks, wave_lines))

    def test_disjoint_tasks_run_concurrently_and_integrate_in_plan_order(self):
        barrier = threading.Barrier(2, timeout=5)

        def slow_first(a):
            barrier.wait()  # both must be in flight at once, or this raises
            time.sleep(0.1)
            return waves.WorkerResult(ok=True, commit="c1", changed_paths=a.task.write_paths)

        def quick_second(a):
            barrier.wait()
            return waves.WorkerResult(ok=True, commit="c2", changed_paths=a.task.write_paths)

        plan = self.plan(
            [task_block("T022-01", ["a.py"]), task_block("T022-02", ["b.py"])],
            ["T022-01, T022-02"],
        )
        recorder = Recorder()
        run = waves.run_plan(
            plan,
            FakeWorker({"T022-01": slow_first, "T022-02": quick_second}),
            recorder,
            STAGES,
            attempts=1,
            workspace_root=self.root,
        )
        self.assertEqual(run.status, "complete")
        self.assertEqual(recorder.integrated, ["T022-01", "T022-02"])
        self.assertEqual(run.outcomes["T022-01"].status, waves.INTEGRATED)

    def test_failed_task_preserves_siblings_and_blocks_later_waves(self):
        plan = self.plan(
            [
                task_block("T022-01", ["a.py"]),
                task_block("T022-02", ["b.py"]),
                task_block("T022-03", ["c.py"], deps="T022-01"),
            ],
            ["T022-01, T022-02", "T022-03"],
        )
        worker = FakeWorker({"T022-02": failing()})
        recorder = Recorder()
        run = waves.run_plan(plan, worker, recorder, STAGES, attempts=2, workspace_root=self.root)
        self.assertEqual(run.status, "blocked")
        self.assertEqual(run.stopped_at_wave, 1)
        self.assertEqual(recorder.integrated, ["T022-01"])
        self.assertEqual(run.outcomes["T022-01"].status, waves.INTEGRATED)
        self.assertEqual(run.outcomes["T022-02"].status, waves.FAILED)
        self.assertEqual(run.outcomes["T022-02"].attempts, 2)
        self.assertEqual(run.outcomes["T022-03"].status, waves.BLOCKED)
        self.assertNotIn("T022-03", [call[0] for call in worker.calls])

    def test_retry_succeeds_on_second_attempt_with_escalated_complexity(self):
        plan = self.plan([task_block("T022-01", ["a.py"], complexity=1)], ["T022-01"])
        attempts_seen = []

        def flaky(a):
            attempts_seen.append(a.attempt)
            if a.attempt == 1:
                return waves.WorkerResult(ok=False, error="gate red")
            return waves.WorkerResult(ok=True, commit="c1", changed_paths=a.task.write_paths)

        worker = FakeWorker({"T022-01": flaky})
        run = waves.run_plan(plan, worker, Recorder(), STAGES, attempts=3, workspace_root=self.root)
        self.assertEqual(run.status, "complete")
        self.assertEqual(run.outcomes["T022-01"].attempts, 2)
        self.assertEqual(worker.calls, [("T022-01", 1, 1), ("T022-01", 2, STAGES["retry"])])
        self.assertEqual(run.outcomes["T022-01"].errors, ["attempt 1: gate red"])

    def test_changed_path_outside_declared_paths_fails_and_keeps_workspace(self):
        plan = self.plan([task_block("T022-01", ["a.py"])], ["T022-01"])
        escape = lambda a: waves.WorkerResult(ok=True, commit="c1", changed_paths=("other.py",))
        run = waves.run_plan(
            plan, FakeWorker({"T022-01": escape}), Recorder(), STAGES, attempts=1,
            workspace_root=self.root,
        )
        outcome = run.outcomes["T022-01"]
        self.assertEqual(outcome.status, waves.FAILED)
        self.assertIn("outside declared write paths", outcome.errors[0])
        self.assertTrue((self.root / "T022-01-attempt-1").is_dir())

    def test_success_without_task_commit_is_not_verified(self):
        plan = self.plan([task_block("T022-01", ["a.py"])], ["T022-01"])
        no_commit = lambda a: waves.WorkerResult(ok=True, changed_paths=("a.py",))
        run = waves.run_plan(
            plan, FakeWorker({"T022-01": no_commit}), Recorder(), STAGES, attempts=1,
            workspace_root=self.root,
        )
        self.assertEqual(run.outcomes["T022-01"].status, waves.FAILED)

    def test_worker_exception_is_recorded_as_failure(self):
        plan = self.plan(
            [task_block("T022-01", ["a.py"]), task_block("T022-02", ["b.py"])],
            ["T022-01, T022-02"],
        )

        def boom(a):
            raise OSError("cli vanished")

        recorder = Recorder()
        run = waves.run_plan(
            plan, FakeWorker({"T022-01": boom}), recorder, STAGES, attempts=1,
            workspace_root=self.root,
        )
        self.assertEqual(run.status, "blocked")
        self.assertIn("worker raised OSError: cli vanished", run.outcomes["T022-01"].errors[0])
        self.assertEqual(recorder.integrated, ["T022-02"])

    def test_failed_integration_keeps_other_tasks_and_logs_evidence(self):
        plan = self.plan(
            [task_block("T022-01", ["a.py"]), task_block("T022-02", ["b.py"])],
            ["T022-01, T022-02"],
        )
        log_path = self.root / "evidence.log"
        run = waves.run_plan(
            plan, FakeWorker(), Recorder(fail={"T022-01"}), STAGES, attempts=1,
            workspace_root=self.root, evidence=waves.EvidenceLog(log_path),
        )
        self.assertEqual(run.outcomes["T022-01"].status, waves.FAILED)
        self.assertEqual(run.outcomes["T022-02"].status, waves.INTEGRATED)
        lines = log_path.read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(lines), 2)
        self.assertTrue(lines[0].startswith("T022-01 failed"))
        self.assertIn("integration failed", lines[0])
        self.assertTrue(lines[1].startswith("T022-02 integrated"))

    def test_unmet_dependency_blocks_dispatch_before_any_worker_runs(self):
        plan = self.plan(
            [task_block("T022-01", ["a.py"]), task_block("T022-02", ["b.py"], deps="T022-01")],
            ["T022-01", "T022-02"],
        )
        worker = FakeWorker()
        dependent = [plan.tasks["T022-02"]]
        with self.assertRaises(waves.DispatchError):
            waves.run_wave(
                dependent, worker, Recorder(), STAGES, attempts=1,
                workspace_root=self.root, verified=set(),
            )
        self.assertEqual(worker.calls, [])

    def test_each_attempt_gets_its_own_workspace(self):
        plan = self.plan(
            [task_block("T022-01", ["a.py"]), task_block("T022-02", ["b.py"])],
            ["T022-01, T022-02"],
        )
        seen = []
        lock = threading.Lock()

        def record_workspace(a):
            with lock:
                seen.append(a.workspace)
            return waves.WorkerResult(
                ok=False, error="again"
            ) if a.attempt == 1 else waves.WorkerResult(
                ok=True, commit="c", changed_paths=a.task.write_paths
            )

        worker = FakeWorker({"T022-01": record_workspace, "T022-02": record_workspace})
        waves.run_plan(plan, worker, Recorder(), STAGES, attempts=2, workspace_root=self.root)
        self.assertEqual(len(seen), len(set(seen)))
        for path in seen:
            self.assertTrue(path.is_dir())

    def test_evidence_lines_are_redacted_and_single_line(self):
        plan = self.plan([task_block("T022-01", ["a.py"])], ["T022-01"])
        log_path = self.root / "evidence.log"
        secret = "sk-test-SECRET"
        bad = lambda a: waves.WorkerResult(ok=False, error=f"token={secret}\nleaked")
        evidence = waves.EvidenceLog(log_path, redact=lambda t: t.replace(secret, "[REDACTED]"))
        waves.run_plan(
            plan, FakeWorker({"T022-01": bad}), Recorder(), STAGES, attempts=1,
            workspace_root=self.root, evidence=evidence,
        )
        text = log_path.read_text(encoding="utf-8")
        self.assertNotIn(secret, text)
        self.assertIn("[REDACTED]", text)
        self.assertEqual(len(text.splitlines()), 1)

    def test_later_wave_starts_only_after_earlier_wave_integrated(self):
        plan = self.plan(
            [task_block("T022-01", ["a.py"]), task_block("T022-02", ["b.py"], deps="T022-01")],
            ["T022-01", "T022-02"],
        )
        order = []
        recorder = Recorder()

        def record_integration(a, r):
            order.append(f"integrate {a.task.id}")

        def ordered_worker(a):
            order.append(f"start {a.task.id}")
            return waves.WorkerResult(ok=True, commit="c", changed_paths=a.task.write_paths)

        run = waves.run_plan(
            plan, FakeWorker({"T022-01": ordered_worker, "T022-02": ordered_worker}),
            record_integration, STAGES, attempts=1, workspace_root=self.root,
        )
        self.assertEqual(run.status, "complete")
        self.assertEqual(
            order, ["start T022-01", "integrate T022-01", "start T022-02", "integrate T022-02"]
        )


if __name__ == "__main__":
    unittest.main()
