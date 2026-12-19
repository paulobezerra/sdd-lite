"""Deterministic tests for the provider-neutral routing primitives (spec 022, T022-01).

Uses only fake CLIs (local Python scripts) and fake clocks; no credentials or
paid calls. Run: python3 .autopilot/test_routing.py
"""
import copy
import importlib.util
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
MODULE_PATH = ROOT / "skills" / "sdd-lite" / "scripts" / "routing.py"

_spec = importlib.util.spec_from_file_location("routing", MODULE_PATH)
routing = importlib.util.module_from_spec(_spec)
sys.modules["routing"] = routing  # dataclasses need the module registered
_spec.loader.exec_module(routing)

ConfigError = routing.ConfigError
RoutingError = routing.RoutingError
ParseError = routing.ParseError
QuotaUnavailable = routing.QuotaUnavailable
QuotaReading = routing.QuotaReading
Pacer = routing.Pacer

FAKE_CLI = r'''
import json, sys
argv = sys.argv[1:]
if argv[:1] == ["quota"]:
    print("left 42")
    sys.exit(0)
if argv[:1] == ["resume"]:
    session = argv[1]
    prompt = argv[2]
else:
    session = "s-1"
    prompt = argv[argv.index("--prompt") + 1] if "--prompt" in argv else argv[-1]
print(json.dumps({
    "result": {"text": "ok:" + prompt},
    "session": session,
    "event": {"type": "tool", "detail": "ls -la"},
    "argv": argv,
}))
'''


def raw_config(quota_script=None):
    """Configuration with a cloud CLI named 'zeta' and an offline CLI named 'offline'."""
    zeta_quota = {"command": ["zeta-quota"], "regex": r"left (?P<remaining>\d+)", "reserve": 10}
    if quota_script:
        zeta_quota["command"] = [sys.executable, quota_script, "quota"]
    return {
        "integration_branch": "release/v2.0",
        "gate": "python3 .autopilot/check.py",
        "stage_defaults": {"spec": 2, "plan": 2, "review": 2, "approver": 3, "code": 1, "retry": 3},
        "scoring_weights": {"quota_weight": 1, "cost_weight": 1, "overprovision_weight": 0.5},
        "clis": {
            "zeta": {
                "command": ["zeta", "--model", "{model}", "{args}", "--prompt", "{prompt}"],
                "resume_command": ["zeta", "--resume", "{session}", "--prompt", "{prompt}"],
                "schema_args": ["--schema-file", "{schema_file}"],
                "skill_prefix": "/",
                "output_parser": {"type": "json_path", "reply": "result.text", "session_id": "session",
                                  "event_type": "event.type", "event_detail": "event.detail"},
                "quota": zeta_quota,
                "strip_env": ["ZETA_TOKEN"],
            },
            "offline": {
                "command": ["offline", "--model={model}", "{prompt}"],
                "skill_prefix": "/",
                "output_parser": {"type": "raw_text"},
                "quota": "unlimited",
                "env": {"OLLAMA_HOST": "http://127.0.0.1:11434"},
                "strip_env": ["OLLAMA_HOST"],
            },
        },
        "nodes": [
            {"id": "local", "cli": "offline", "model": "local-model", "capability": 2, "cost": 0},
            {"id": "paid", "cli": "zeta", "model": "paid-model", "capability": 4, "cost": 2, "args": ["--effort", "low"]},
        ],
        "edges": {"paid": ["local"], "local": []},
    }


def load(data):
    return routing.load_config(data)


class ConfigTests(unittest.TestCase):
    def test_valid_config_applies_defaults(self):
        cfg = load(raw_config())
        self.assertEqual(cfg.item_minutes, 0)
        self.assertEqual(cfg.call_minutes, 0)
        self.assertEqual(cfg.window_hours, 5)
        self.assertEqual(cfg.quota_poll_seconds, 60)
        self.assertEqual(cfg.clis["zeta"].quota.timeout_seconds, 90)
        self.assertTrue(cfg.clis["offline"].unlimited)
        self.assertEqual(cfg.node("paid").args, ("--effort", "low"))

    def test_legacy_keys_are_rejected_with_migration_guidance(self):
        for key in ("models", "reserves", "author_row", "session_quota"):
            data = raw_config()
            data[key] = {}
            with self.subTest(key=key), self.assertRaisesRegex(ConfigError, "autopilot.v2.json"):
                load(data)

    def test_unknown_top_level_and_node_keys_rejected(self):
        data = raw_config()
        data["surprise"] = 1
        with self.assertRaisesRegex(ConfigError, "unknown key"):
            load(data)
        data = raw_config()
        data["nodes"][0]["extra"] = True
        with self.assertRaisesRegex(ConfigError, "unknown key"):
            load(data)

    def test_unknown_placeholder_and_bad_args_rejected(self):
        cases = {
            "unknown placeholder": ["zeta", "{branch}"],
            "args substring": ["zeta", "--x={args}"],
            "unbalanced brace": ["zeta", "{model"],
            "empty placeholder": ["zeta", "{}"],
        }
        for label, command in cases.items():
            data = raw_config()
            data["clis"]["zeta"]["command"] = command
            with self.subTest(label), self.assertRaises(ConfigError):
                load(data)

    def test_args_not_allowed_in_schema_args_and_resume_requires_session(self):
        data = raw_config()
        data["clis"]["zeta"]["schema_args"] = ["--s", "{args}"]
        with self.assertRaisesRegex(ConfigError, "not allowed"):
            load(data)
        data = raw_config()
        data["clis"]["zeta"]["resume_command"] = ["zeta", "--resume"]
        with self.assertRaisesRegex(ConfigError, "reference"):
            load(data)

    def test_graph_references_cycles_and_ranges(self):
        data = raw_config()
        data["nodes"][1]["cli"] = "missing"
        with self.assertRaisesRegex(ConfigError, "not declared"):
            load(data)
        data = raw_config()
        data["edges"]["paid"] = ["ghost"]
        with self.assertRaisesRegex(ConfigError, "unknown node"):
            load(data)
        data = raw_config()
        data["edges"]["local"] = ["paid"]
        with self.assertRaisesRegex(ConfigError, "cycle"):
            load(data)
        data = raw_config()
        data["edges"]["local"] = ["local"]
        with self.assertRaisesRegex(ConfigError, "cycle"):
            load(data)
        data = raw_config()
        data["nodes"][0]["capability"] = 5
        with self.assertRaises(ConfigError):
            load(data)
        data = raw_config()
        data["nodes"][0]["cost"] = -1
        with self.assertRaises(ConfigError):
            load(data)
        data = raw_config()
        data["nodes"][0]["capability"] = True  # bool is not an integer
        with self.assertRaises(ConfigError):
            load(data)
        data = raw_config()
        data["nodes"][1]["id"] = "local"
        with self.assertRaisesRegex(ConfigError, "duplicated"):
            load(data)

    def test_quota_and_env_validation(self):
        data = raw_config()
        data["clis"]["zeta"]["quota"]["regex"] = r"(?P<remaining>\d+)(?P<used>\d+)"
        with self.assertRaisesRegex(ConfigError, "exactly one"):
            load(data)
        data = raw_config()
        data["clis"]["zeta"]["quota"]["regex"] = r"left (?P<other>\d+)"
        with self.assertRaisesRegex(ConfigError, "exactly one|unknown group"):
            load(data)
        data = raw_config()
        data["clis"]["zeta"]["quota"]["regex"] = r"("
        with self.assertRaisesRegex(ConfigError, "does not compile"):
            load(data)
        data = raw_config()
        data["clis"]["zeta"]["quota"]["reserve"] = 100
        with self.assertRaises(ConfigError):
            load(data)
        data = raw_config()
        data["clis"]["zeta"]["env"] = {"X": 1}
        with self.assertRaises(ConfigError):
            load(data)
        data = raw_config()
        data["clis"]["zeta"]["quota"] = "sometimes"
        with self.assertRaises(ConfigError):
            load(data)

    def test_stage_defaults_weights_and_parser_validation(self):
        data = raw_config()
        del data["stage_defaults"]["retry"]
        with self.assertRaisesRegex(ConfigError, "missing required"):
            load(data)
        data = raw_config()
        data["stage_defaults"]["code"] = 5
        with self.assertRaises(ConfigError):
            load(data)
        data = raw_config()
        data["scoring_weights"]["cost_weight"] = 0
        with self.assertRaises(ConfigError):
            load(data)
        data = raw_config()
        data["clis"]["zeta"]["output_parser"] = {"type": "xml"}
        with self.assertRaises(ConfigError):
            load(data)

    def test_load_config_file_names_the_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp) / "autopilot.json"
            path.write_text("{not json", encoding="utf-8")
            with self.assertRaisesRegex(ConfigError, "invalid JSON"):
                routing.load_config_file(path)
            path.write_text(json.dumps(raw_config()), encoding="utf-8")
            self.assertEqual(routing.load_config_file(path).nodes[0].id, "local")

    def test_stage_complexity_and_timeouts(self):
        cfg = load(raw_config())
        self.assertEqual(routing.stage_complexity(cfg, "code"), 1)
        self.assertEqual(routing.stage_complexity(cfg, "code", 3), 3)
        with self.assertRaises(ConfigError):
            routing.stage_complexity(cfg, "code", 5)
        with self.assertRaises(ConfigError):
            routing.stage_complexity(cfg, "unknown")
        self.assertIsNone(routing.timeout_seconds(0))
        self.assertEqual(routing.timeout_seconds(2), 120)


class ExpansionTests(unittest.TestCase):
    def setUp(self):
        self.cfg = load(raw_config())
        self.tmp = tempfile.TemporaryDirectory()
        self.base = {"PATH": os.environ.get("PATH", ""), "ZETA_TOKEN": "tok-zeta-999", "HOME": "/home/x"}

    def tearDown(self):
        self.tmp.cleanup()

    def test_arguments_are_literal_and_never_reexpanded(self):
        inv = routing.build_invocation(self.cfg, "paid", "{model} ; rm -rf / $(id)", base_env=self.base)
        self.assertEqual(inv.argv[-1], "{model} ; rm -rf / $(id)")
        self.assertEqual(inv.argv[:4], ["zeta", "--model", "paid-model", "--effort"])

    def test_node_args_spliced_in_place_and_literal_substring(self):
        inv = routing.build_invocation(self.cfg, "paid", "hi", base_env=self.base)
        self.assertEqual(inv.argv, ["zeta", "--model", "paid-model", "--effort", "low", "--prompt", "hi"])
        inv = routing.build_invocation(self.cfg, "local", "hi", base_env=self.base)
        self.assertEqual(inv.argv, ["offline", "--model=local-model", "hi"])

    def test_schema_is_omitted_when_none_and_appended_with_file_cleanup(self):
        inv = routing.build_invocation(self.cfg, "paid", "hi", base_env=self.base)
        self.assertFalse(inv.schema_applied)
        self.assertNotIn("--schema-file", inv.argv)

        inv = routing.build_invocation(self.cfg, "paid", "hi", schema={"type": "object"},
                                       run_dir=self.tmp.name, base_env=self.base)
        self.assertTrue(inv.schema_applied)
        self.assertEqual(inv.argv[-2], "--schema-file")
        schema_path = pathlib.Path(inv.argv[-1])
        self.assertTrue(schema_path.exists())
        self.assertEqual(json.loads(schema_path.read_text()), {"type": "object"})
        self.assertEqual(oct(schema_path.stat().st_mode & 0o777), "0o600")
        inv.cleanup()
        self.assertFalse(schema_path.exists())

    def test_schema_without_schema_args_is_not_applied_and_schema_file_needs_run_dir(self):
        inv = routing.build_invocation(self.cfg, "local", "hi", schema={"a": 1}, base_env=self.base)
        self.assertFalse(inv.schema_applied)
        with self.assertRaisesRegex(RoutingError, "run_dir"):
            routing.build_invocation(self.cfg, "paid", "hi", schema={"a": 1}, base_env=self.base)
        self.assertEqual(list(pathlib.Path(self.tmp.name).iterdir()), [])

    def test_schema_json_placeholder_is_expanded_without_a_file(self):
        data = raw_config()
        data["clis"]["zeta"]["schema_args"] = ["--json", "{schema_json}"]
        cfg = load(data)
        inv = routing.build_invocation(cfg, "paid", "hi", schema={"b": [1]}, base_env=self.base)
        self.assertEqual(inv.argv[-1], '{"b":[1]}')
        self.assertEqual(inv.cleanup_paths, [])

    def test_fresh_session_with_session_placeholder_is_a_missing_value(self):
        data = raw_config()
        data["clis"]["offline"]["command"] = ["offline", "{session}"]
        cfg = load(data)
        with self.assertRaisesRegex(RoutingError, "no value"):
            routing.build_invocation(cfg, "local", "hi", base_env=self.base)

    def test_resume_uses_resume_command_and_requires_support(self):
        inv = routing.build_invocation(self.cfg, "paid", "hi", session="s-7", base_env=self.base)
        self.assertTrue(inv.resumed)
        self.assertEqual(inv.argv, ["zeta", "--resume", "s-7", "--prompt", "hi"])
        with self.assertRaisesRegex(RoutingError, "resume_command"):
            routing.build_invocation(self.cfg, "local", "hi", session="s-7", base_env=self.base)
        with self.assertRaises(RoutingError):
            routing.build_invocation(self.cfg, "paid", "hi", session="", base_env=self.base)

    def test_environment_is_sanitized_then_configured(self):
        inv = routing.build_invocation(self.cfg, "local", "hi",
                                       base_env={"OLLAMA_HOST": "inherited", "PATH": "/bin"})
        self.assertEqual(inv.env["OLLAMA_HOST"], "http://127.0.0.1:11434")
        self.assertNotIn("ZETA_TOKEN", inv.env)
        inv = routing.build_invocation(self.cfg, "paid", "hi", base_env=self.base)
        self.assertNotIn("ZETA_TOKEN", inv.env)
        self.assertIn("HOME", inv.env)
        self.assertIn("tok-zeta-999", inv.secrets)

    def test_secrets_are_redacted_from_text(self):
        secrets = ("tok-zeta-999", "http://127.0.0.1:11434")
        text = "auth tok-zeta-999 via http://127.0.0.1:11434 done"
        self.assertEqual(routing.redact(text, secrets), "auth [REDACTED] via [REDACTED] done")
        self.assertEqual(routing.redact("nothing", ()), "nothing")

    def test_arbitrary_cli_name_needs_no_code(self):
        data = raw_config()
        data["clis"]["omega-9"] = data["clis"].pop("offline")
        data["nodes"][0]["cli"] = "omega-9"
        cfg = load(data)
        inv = routing.build_invocation(cfg, "local", "hi", base_env={"PATH": "/bin"})
        self.assertEqual(inv.cli, "omega-9")
        self.assertEqual(inv.argv[0], "offline")


class ParserTests(unittest.TestCase):
    def setUp(self):
        self.json_parser = routing.OutputParser(
            "json_path", reply="result.text", session_id="session",
            event_type="event.type", event_detail="event.detail")

    def test_raw_text_returns_text_without_session_or_events(self):
        parsed = routing.parse_output(routing.OutputParser("raw_text"), "plain answer")
        self.assertEqual((parsed.reply, parsed.session_id, parsed.events), ("plain answer", None, ()))

    def test_json_object_reply_session_and_list_index(self):
        text = json.dumps({"result": {"text": "done"}, "session": "abc"})
        parsed = routing.parse_output(self.json_parser, text)
        self.assertEqual((parsed.reply, parsed.session_id), ("done", "abc"))
        parser = routing.OutputParser("json_path", reply="items.1.text")
        self.assertEqual(routing.parse_output(parser, json.dumps({"items": [{"text": "a"}, {"text": "b"}]})).reply, "b")

    def test_missing_session_is_none_not_guessed(self):
        parsed = routing.parse_output(self.json_parser, json.dumps({"result": {"text": "x"}}))
        self.assertIsNone(parsed.session_id)
        parsed = routing.parse_output(self.json_parser, json.dumps({"result": {"text": "x"}, "session": 12}))
        self.assertIsNone(parsed.session_id)

    def test_ndjson_collects_events_and_last_reply(self):
        lines = "\n".join([
            json.dumps({"event": {"type": "start"}, "session": "s-1"}),
            json.dumps({"event": {"type": "tool", "detail": "pytest"}}),
            json.dumps({"result": {"text": "final"}, "event": {"type": "end", "detail": {"nested": 1}}}),
            "",
        ])
        parsed = routing.parse_output(self.json_parser, lines)
        self.assertEqual(parsed.reply, "final")
        self.assertEqual(parsed.session_id, "s-1")
        self.assertEqual(parsed.events, (("start", None), ("tool", "pytest"), ("end", None)))

    def test_malformed_output_fails_safely(self):
        with self.assertRaisesRegex(ParseError, "not found"):
            routing.parse_output(self.json_parser, json.dumps({"other": 1}))
        with self.assertRaisesRegex(ParseError, "not a string"):
            routing.parse_output(self.json_parser, json.dumps({"result": {"text": 5}}))
        with self.assertRaisesRegex(ParseError, "neither JSON nor NDJSON"):
            routing.parse_output(self.json_parser, "not json at all")
        with self.assertRaisesRegex(ParseError, "empty"):
            routing.parse_output(self.json_parser, "   \n  ")


class QuotaTests(unittest.TestCase):
    def setUp(self):
        self.cfg = load(raw_config())
        self.spec = self.cfg.clis["zeta"].quota

    def test_no_match_returns_none(self):
        self.assertIsNone(routing.parse_quota(self.spec, "nothing useful", now=0))

    def test_used_form_and_minimum_across_windows(self):
        spec = routing.QuotaSpec((), re.compile(r"w(?P<n>\d) used (?P<used>\d+)", re.M), 10, 90)
        self.assertEqual(routing.parse_quota(spec, "w1 used 30\nw2 used 80", now=0), (20, None))

    def test_tightest_window_reports_its_resets_at(self):
        spec = routing.QuotaSpec((), re.compile(r"(?P<remaining>\d+) resets (?P<resets_at>\d+)", re.M), 10, 90)
        text = "40 resets 2000\n25 resets 3000\n90 resets 9000"
        self.assertEqual(routing.parse_quota(spec, text, now=1000), (25, 3000))

    def test_passed_reset_counts_as_fully_available(self):
        spec = routing.QuotaSpec((), re.compile(r"(?P<remaining>\d+) resets (?P<resets_at>\d+)", re.M), 10, 90)
        self.assertEqual(routing.parse_quota(spec, "3 resets 500", now=1000), (100, None))

    def test_out_of_range_values_fail_closed(self):
        with self.assertRaises(QuotaUnavailable):
            routing.parse_quota(self.spec, "left 150", now=0)

    def test_read_quota_failures_are_unavailable(self):
        cli = self.cfg.clis["zeta"]

        def timeout(argv, env, seconds):
            raise subprocess.TimeoutExpired(argv, seconds)

        def exit_one(argv, env, seconds):
            return 1, "left 40"

        def no_match(argv, env, seconds):
            return 0, "garbage"

        for runner in (timeout, exit_one, no_match):
            with self.subTest(runner=runner.__name__), self.assertRaises(QuotaUnavailable):
                routing.read_quota(cli, base_env={"PATH": "/bin"}, now=lambda: 0, runner=runner)

    def test_read_quota_uses_sanitized_environment_and_fake_clock(self):
        cli = self.cfg.clis["zeta"]
        seen = {}

        def runner(argv, env, seconds):
            seen["env"] = dict(env)
            seen["seconds"] = seconds
            return 0, "left 55"

        reading = routing.read_quota(cli, base_env={"PATH": "/bin", "ZETA_TOKEN": "secret-x"},
                                     now=lambda: 1234.0, runner=runner)
        self.assertEqual((reading.remaining, reading.taken_at), (55, 1234.0))
        self.assertNotIn("ZETA_TOKEN", seen["env"])
        self.assertEqual(seen["seconds"], 90)

    def test_unlimited_reading_needs_no_command(self):
        reading = routing.read_quota(self.cfg.clis["offline"], base_env={}, now=lambda: 7.0)
        self.assertEqual((reading.remaining, reading.resets_at), (100, None))

    def test_staleness_rules(self):
        reading = QuotaReading(remaining=50, resets_at=2000, taken_at=1000)
        self.assertFalse(routing.is_stale(reading, now=1030, max_age=60))
        self.assertTrue(routing.is_stale(reading, now=1061, max_age=60))
        self.assertTrue(routing.is_stale(reading, now=2000, max_age=60))


class PacingTests(unittest.TestCase):
    def setUp(self):
        self.cfg = load(raw_config())
        self.cli = self.cfg.clis["zeta"]

    def test_rolling_allowance_with_reset_known(self):
        pacer = Pacer()
        reading = QuotaReading(remaining=80, resets_at=7200, taken_at=0)
        # (80 - 10) / 2h = 35 percent per hour
        self.assertTrue(pacer.check("zeta", self.cli, reading, now=0).allowed)
        pacer.record("zeta", 35, at=0)
        gate = pacer.check("zeta", self.cli, reading, now=0)
        self.assertFalse(gate.allowed)
        self.assertAlmostEqual(gate.wait_seconds, 3600)
        self.assertTrue(pacer.check("zeta", self.cli, reading, now=3600).allowed)

    def test_rolling_allowance_without_reset_uses_window(self):
        pacer = Pacer(window_hours=5)
        reading = QuotaReading(remaining=90, resets_at=None, taken_at=0)
        # (100 - 10) / 5 = 18 percent per hour; 17 used is still allowed
        pacer.record("zeta", 17, at=0)
        self.assertTrue(pacer.check("zeta", self.cli, reading, now=1).allowed)
        pacer.record("zeta", 2, at=1)
        self.assertFalse(pacer.check("zeta", self.cli, reading, now=2).allowed)

    def test_reserve_reached_waits_for_reset(self):
        pacer = Pacer()
        reading = QuotaReading(remaining=10, resets_at=1500, taken_at=0)
        gate = pacer.check("zeta", self.cli, reading, now=1000)
        self.assertFalse(gate.allowed)
        self.assertEqual(gate.wait_seconds, 500)

    def test_unlimited_is_never_paced(self):
        pacer = Pacer()
        pacer.record("offline", 99, at=0)
        gate = pacer.check("offline", self.cfg.clis["offline"], QuotaReading(0, None, 0), now=1)
        self.assertTrue(gate.allowed)

    def test_observed_drop_is_recorded_and_resets_are_not(self):
        pacer = Pacer()
        before = QuotaReading(80, 7200, 0)
        pacer.observe("zeta", before, QuotaReading(70, 7200, 100))
        self.assertAlmostEqual(pacer.consumed("zeta", now=100), 10)
        pacer.observe("zeta", before, QuotaReading(100, None, 200))
        self.assertAlmostEqual(pacer.consumed("zeta", now=200), 10)

    def test_consumption_expires_after_an_hour(self):
        pacer = Pacer()
        pacer.record("zeta", 20, at=0)
        self.assertEqual(pacer.consumed("zeta", now=3599), 20)
        self.assertEqual(pacer.consumed("zeta", now=3600), 0)


class SelectionTests(unittest.TestCase):
    def setUp(self):
        self.cfg = load(raw_config())
        self.pacer = Pacer()
        self.now = 1000.0
        self.fresh = {"zeta": QuotaReading(80, None, self.now)}

    def test_offline_zero_cost_beats_paid_with_default_weights(self):
        choice = routing.select(self.cfg, 1, self.fresh, self.pacer, now=self.now)
        self.assertEqual(choice.node.id, "local")

    def test_paid_node_with_equal_capability_loses_to_free_offline_node(self):
        data = raw_config()
        data["nodes"][1]["capability"] = 2
        data["nodes"][1]["cost"] = 1
        cfg = load(data)
        choice = routing.select(cfg, 2, self.fresh, self.pacer, now=self.now)
        self.assertEqual(choice.node.id, "local")

    def test_capability_below_complexity_is_filtered(self):
        choice = routing.select(self.cfg, 3, self.fresh, self.pacer, now=self.now)
        self.assertEqual(choice.node.id, "paid")
        self.assertTrue(any("capability 2 below complexity 3" in r for r in choice.reasons))

    def test_independent_approver_excludes_author_models(self):
        choice = routing.select(self.cfg, 1, self.fresh, self.pacer, now=self.now,
                                excluded_models={"local-model"})
        self.assertEqual(choice.node.id, "paid")
        blocked = routing.select(self.cfg, 1, self.fresh, self.pacer, now=self.now,
                                 excluded_models={"local-model", "paid-model"})
        self.assertIsNone(blocked.node)
        self.assertIn("no eligible node", blocked.blocked)

    def test_ties_resolve_in_configuration_order(self):
        data = raw_config()
        data["nodes"].append({"id": "twin", "cli": "offline", "model": "twin-model", "capability": 2, "cost": 0})
        cfg = load(data)
        choice = routing.select(cfg, 1, self.fresh, self.pacer, now=self.now, excluded_models={"paid-model"})
        self.assertEqual(choice.node.id, "local")

    def test_unknown_reading_needs_refresh_and_stale_reading_too(self):
        choice = routing.select(self.cfg, 3, {}, self.pacer, now=self.now)
        self.assertEqual(choice.needs_reading, ("zeta",))
        stale = {"zeta": QuotaReading(80, None, self.now - 500)}
        choice = routing.select(self.cfg, 3, stale, self.pacer, now=self.now)
        self.assertEqual(choice.needs_reading, ("zeta",))

    def test_unreadable_quota_blocks_with_diagnostic(self):
        choice = routing.select(self.cfg, 3, {"zeta": None}, self.pacer, now=self.now)
        self.assertIsNone(choice.node)
        self.assertIn("quota unreadable for zeta", choice.blocked)

    def test_reserve_exhaustion_waits_instead_of_blocking(self):
        readings = {"zeta": QuotaReading(10, self.now + 1000, self.now)}
        choice = routing.select(self.cfg, 3, readings, self.pacer, now=self.now)
        self.assertTrue(choice.waiting)
        self.assertEqual(choice.wait_seconds, 1000)
        self.assertIsNone(choice.blocked)

    def test_escalation_follows_edge_order_and_skips_ineligible(self):
        data = raw_config()
        data["nodes"].append({"id": "backup", "cli": "offline", "model": "backup-model", "capability": 4, "cost": 0})
        data["edges"]["paid"] = ["local", "backup"]
        cfg = load(data)
        choice = routing.escalate(cfg, "paid", 3, self.fresh, self.pacer, now=self.now)
        self.assertEqual(choice.node.id, "backup")
        choice = routing.escalate(cfg, "paid", 1, self.fresh, self.pacer, now=self.now)
        self.assertEqual(choice.node.id, "local")

    def test_escalation_without_usable_edge_reports_why(self):
        choice = routing.escalate(self.cfg, "local", 1, self.fresh, self.pacer, now=self.now)
        self.assertIsNone(choice.node)
        self.assertIn("no escalation edge from 'local'", choice.blocked)
        choice = routing.escalate(self.cfg, "paid", 4, self.fresh, self.pacer, now=self.now)
        self.assertIsNone(choice.node)
        self.assertIn("no eligible node", choice.blocked)

    def test_escalation_waits_when_only_target_is_paced(self):
        data = raw_config()
        data["edges"] = {"local": ["paid"], "paid": []}
        cfg = load(data)
        readings = {"zeta": QuotaReading(10, self.now + 300, self.now)}
        choice = routing.escalate(cfg, "local", 1, readings, self.pacer, now=self.now)
        self.assertIsNone(choice.node)
        self.assertTrue(choice.waiting)
        self.assertEqual(choice.wait_seconds, 300)
        self.assertIsNone(choice.blocked)


class FakeCliEndToEndTests(unittest.TestCase):
    """A fake CLI script exercises the full path: quota, selection, argv, parse, resume."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.script = pathlib.Path(self.tmp.name) / "fake_cli.py"
        self.script.write_text(FAKE_CLI, encoding="utf-8")
        data = raw_config(quota_script=str(self.script))
        py = [sys.executable, str(self.script)]
        data["clis"]["zeta"]["command"] = [*py, "run", "--model", "{model}", "{args}", "--prompt", "{prompt}"]
        data["clis"]["zeta"]["resume_command"] = [*py, "resume", "{session}", "{prompt}"]
        self.cfg = load(data)
        self.base = {"PATH": os.environ.get("PATH", ""), "ZETA_TOKEN": "tok-zeta-999", "HOME": "/home/x"}

    def tearDown(self):
        self.tmp.cleanup()

    def test_quota_select_run_parse_and_resume(self):
        cli = self.cfg.clis["zeta"]
        reading = routing.read_quota(cli, base_env=self.base)
        self.assertEqual(reading.remaining, 42)
        now = reading.taken_at
        choice = routing.select(self.cfg, 3, {"zeta": reading}, Pacer(), now=now)
        self.assertEqual(choice.node.id, "paid")

        inv = routing.build_invocation(self.cfg, choice.node.id, "hello {model}", base_env=self.base)
        try:
            completed = subprocess.run(inv.argv, env=inv.env, capture_output=True, text=True, check=True)
        finally:
            inv.cleanup()
        parsed = routing.parse_output(inv.parser, completed.stdout)
        self.assertEqual(parsed.reply, "ok:hello {model}")
        self.assertEqual(parsed.session_id, "s-1")
        self.assertEqual(parsed.events, (("tool", "ls -la"),))
        self.assertNotIn("tok-zeta-999", completed.stdout)

        resume = routing.build_invocation(self.cfg, "paid", "again", session=parsed.session_id,
                                          base_env=self.base)
        out = subprocess.run(resume.argv, env=resume.env, capture_output=True, text=True, check=True).stdout
        self.assertEqual(routing.parse_output(resume.parser, out).reply, "ok:again")
        self.assertIn("resume", json.loads(out)["argv"])


class FixtureSanityTests(unittest.TestCase):
    def test_base_config_is_not_mutated_between_loads(self):
        data = raw_config()
        snapshot = copy.deepcopy(data)
        load(data)
        self.assertEqual(data, snapshot)


if __name__ == "__main__":
    unittest.main(verbosity=2)
