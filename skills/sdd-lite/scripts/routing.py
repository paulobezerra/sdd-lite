"""Provider-neutral routing primitives for the autopilot runner (spec 022, T022-01).

Agent CLIs are declared in configuration and interpreted here: no CLI name is
ever special-cased. Commands are argv lists that are never passed to a shell.
The module is standard-library only and does not start agents itself, except
for the quota command run by `read_quota`, which accepts an injected runner.
"""
from __future__ import annotations

import json
import math
import os
import re
import subprocess
import time
import uuid
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

PLACEHOLDERS = frozenset({"model", "prompt", "session", "schema_json", "schema_file"})
ARGS = "{args}"
STAGES = ("spec", "plan", "review", "approver", "code", "retry")
QUOTA_GROUPS = frozenset({"remaining", "used", "resets_at"})
DEFAULT_QUOTA_TIMEOUT = 90
HOUR = 3600.0

DEFAULTS: dict[str, Any] = {
    "item_minutes": 0,
    "call_minutes": 0,
    "window_hours": 5,
    "plan_attempts": 3,
    "code_attempts": 3,
    "review_attempts": 2,
    "cooldown_minutes": 15,
    "stall_seconds": 30,
    "quota_poll_seconds": 60,
    "quota_wait_seconds": 600,
    "heartbeat_seconds": 60,
}
TOP_REQUIRED = frozenset({"integration_branch", "gate", "stage_defaults", "scoring_weights", "clis", "nodes", "edges"})
LEGACY_KEYS = {
    "models": "fixed model rows were replaced by `clis` and `nodes`",
    "reserves": "reserves moved to each CLI's `quota.reserve`",
    "author_row": "stage routing moved to `stage_defaults` and graph `edges`",
    "session_quota": "session penalties were removed; pacing uses the observed quota only",
}
_PLACEHOLDER = re.compile(r"\{([^{}]*)\}")
_REDACTED = "[REDACTED]"


class RoutingError(Exception):
    """A runtime problem: missing value, unsupported session, unusable output."""


class ConfigError(RoutingError):
    """Invalid configuration; raised before any agent dispatch."""


class ParseError(RoutingError):
    """CLI output does not match the declared output parser."""


class QuotaUnavailable(RoutingError):
    """A quota reading could not be obtained or is invalid (fails closed)."""


@dataclass(frozen=True)
class OutputParser:
    kind: str
    reply: str | None = None
    session_id: str | None = None
    event_type: str | None = None
    event_detail: str | None = None


@dataclass(frozen=True)
class QuotaSpec:
    command: tuple[str, ...]
    regex: re.Pattern[str]
    reserve: int
    timeout_seconds: float


@dataclass(frozen=True)
class HostBridge:
    kind: str
    socket_path: str
    host_target: str
    health_path: str | None


@dataclass(frozen=True)
class Cli:
    name: str
    command: tuple[str, ...]
    resume_command: tuple[str, ...] | None
    schema_args: tuple[str, ...] | None
    skill_prefix: str
    output_parser: OutputParser
    quota: QuotaSpec | None  # None means "unlimited"
    env: Mapping[str, str]
    strip_env: tuple[str, ...]
    host_bridge: HostBridge | None

    @property
    def unlimited(self) -> bool:
        return self.quota is None


@dataclass(frozen=True)
class Node:
    id: str
    cli: str
    model: str
    args: tuple[str, ...]
    capability: int
    cost: int


@dataclass(frozen=True)
class Weights:
    quota_weight: float
    cost_weight: float
    overprovision_weight: float


@dataclass(frozen=True)
class Config:
    integration_branch: str
    gate: str
    item_minutes: int
    call_minutes: int
    window_hours: float
    plan_attempts: int
    code_attempts: int
    review_attempts: int
    cooldown_minutes: float
    stall_seconds: float
    quota_poll_seconds: float
    quota_wait_seconds: float
    heartbeat_seconds: float
    stage_defaults: Mapping[str, int]
    weights: Weights
    clis: Mapping[str, Cli]
    nodes: tuple[Node, ...]
    edges: Mapping[str, tuple[str, ...]]

    def node(self, node_id: str) -> Node:
        for node in self.nodes:
            if node.id == node_id:
                return node
        raise ConfigError(f"unknown node '{node_id}'")


# --------------------------------------------------------------------------
# Configuration validation
# --------------------------------------------------------------------------

def _keys(obj: Mapping[str, Any], where: str, required: Iterable[str], optional: Iterable[str] = ()) -> None:
    required = set(required)
    allowed = required | set(optional)
    missing = sorted(required - obj.keys())
    unknown = sorted(set(obj.keys()) - allowed)
    if missing:
        raise ConfigError(f"{where} is missing required key(s): {', '.join(missing)}")
    if unknown:
        raise ConfigError(f"{where} has unknown key(s): {', '.join(unknown)}")


def _obj(value: Any, where: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ConfigError(f"{where} must be an object")
    return value


def _list(value: Any, where: str) -> list[Any]:
    if not isinstance(value, list):
        raise ConfigError(f"{where} must be a list")
    return value


def _str(value: Any, where: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ConfigError(f"{where} must be a non-empty string")
    return value


def _str_list(value: Any, where: str, *, nonempty: bool = False) -> tuple[str, ...]:
    items = _list(value, where)
    if nonempty and not items:
        raise ConfigError(f"{where} must not be empty")
    for index, item in enumerate(items):
        if not isinstance(item, str):
            raise ConfigError(f"{where}[{index}] must be a string")
    return tuple(items)


def _int(value: Any, where: str, minimum: int, maximum: int | None = None) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ConfigError(f"{where} must be an integer")
    if value < minimum or (maximum is not None and value > maximum):
        bound = f">= {minimum}" if maximum is None else f"between {minimum} and {maximum}"
        raise ConfigError(f"{where} must be {bound}")
    return value


def _num(value: Any, where: str, minimum: float, *, strict: bool = False) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ConfigError(f"{where} must be a finite number")
    if value < minimum or (strict and value == minimum):
        raise ConfigError(f"{where} must be {'>' if strict else '>= '}{minimum}")
    return float(value)


def _check_template(argv: Sequence[str], where: str, *, allow_args: bool) -> None:
    for index, element in enumerate(argv):
        here = f"{where}[{index}]"
        if ARGS in element and element != ARGS:
            raise ConfigError(f"{here}: {{args}} must be a standalone argv element")
        if element == ARGS:
            if not allow_args:
                raise ConfigError(f"{here}: {{args}} is not allowed in this template")
            continue
        for match in _PLACEHOLDER.finditer(element):
            if match.group(1) not in PLACEHOLDERS:
                raise ConfigError(f"{here}: unknown placeholder {{{match.group(1)}}}")
        leftover = _PLACEHOLDER.sub("", element)
        if "{" in leftover or "}" in leftover:
            raise ConfigError(f"{here}: unbalanced or malformed braces")


def _argv(value: Any, where: str) -> tuple[str, ...]:
    return _str_list(value, where, nonempty=True)


def _parser(value: Any, where: str) -> OutputParser:
    obj = _obj(value, where)
    kind = obj.get("type")
    if kind == "raw_text":
        _keys(obj, where, {"type"})
        return OutputParser("raw_text")
    if kind != "json_path":
        raise ConfigError(f"{where}.type must be 'raw_text' or 'json_path'")
    _keys(obj, where, {"type", "reply"}, {"session_id", "event_type", "event_detail"})

    def path(name: str) -> str | None:
        if obj.get(name) is None:
            return None
        text = _str(obj[name], f"{where}.{name}")
        alternatives = text.split("|")
        if any(not alt or any(not segment for segment in alt.split(".")) for alt in alternatives):
            raise ConfigError(f"{where}.{name} must be a dot-separated JSON path")
        return text

    return OutputParser(
        "json_path",
        reply=path("reply"),
        session_id=path("session_id"),
        event_type=path("event_type"),
        event_detail=path("event_detail"),
    )


def _quota(value: Any, where: str) -> QuotaSpec | None:
    if value == "unlimited":
        return None
    obj = _obj(value, where)
    _keys(obj, where, {"command", "regex", "reserve"}, {"timeout_seconds"})
    command = _argv(obj["command"], f"{where}.command")
    text = _str(obj["regex"], f"{where}.regex")
    try:
        regex = re.compile(text, re.M)
    except re.error as error:
        raise ConfigError(f"{where}.regex does not compile: {error}") from error
    names = set(regex.groupindex)
    if names - QUOTA_GROUPS:
        raise ConfigError(f"{where}.regex has unknown group(s): {', '.join(sorted(names - QUOTA_GROUPS))}")
    if ("remaining" in names) == ("used" in names):
        raise ConfigError(f"{where}.regex must contain exactly one of (?P<remaining>) or (?P<used>)")
    reserve = _int(obj["reserve"], f"{where}.reserve", 0, 99)
    timeout = _num(obj.get("timeout_seconds", DEFAULT_QUOTA_TIMEOUT), f"{where}.timeout_seconds", 0, strict=True)
    return QuotaSpec(command, regex, reserve, timeout)


def _bridge(value: Any, where: str) -> HostBridge | None:
    if value is None:
        return None
    obj = _obj(value, where)
    _keys(obj, where, {"kind", "socket_path", "host_target"}, {"health_path"})
    if obj["kind"] != "unix_socket":
        raise ConfigError(f"{where}.kind must be 'unix_socket'")
    health = obj.get("health_path")
    if health is not None:
        health = _str(health, f"{where}.health_path")
    return HostBridge("unix_socket", _str(obj["socket_path"], f"{where}.socket_path"),
                      _str(obj["host_target"], f"{where}.host_target"), health)


def _cli(name: str, value: Any) -> Cli:
    where = f"clis.{name}"
    obj = _obj(value, where)
    _keys(obj, where, {"command", "skill_prefix", "output_parser", "quota"},
          {"resume_command", "schema_args", "env", "strip_env", "host_bridge"})
    command = _argv(obj["command"], f"{where}.command")
    _check_template(command, f"{where}.command", allow_args=True)
    resume = None
    if obj.get("resume_command") is not None:
        resume = _argv(obj["resume_command"], f"{where}.resume_command")
        _check_template(resume, f"{where}.resume_command", allow_args=True)
        if not any("{session}" in element for element in resume):
            raise ConfigError(f"{where}.resume_command must reference {{session}}")
    schema_args = None
    if obj.get("schema_args") is not None:
        schema_args = _argv(obj["schema_args"], f"{where}.schema_args")
        _check_template(schema_args, f"{where}.schema_args", allow_args=False)
    env_raw = obj.get("env", {})
    env_obj = _obj(env_raw, f"{where}.env")
    env: dict[str, str] = {}
    for key, env_value in env_obj.items():
        if not key or "=" in key or not isinstance(env_value, str):
            raise ConfigError(f"{where}.env must map variable names to string values")
        env[key] = env_value
    strip = _str_list(obj.get("strip_env", []), f"{where}.strip_env")
    if any(not item or "=" in item for item in strip):
        raise ConfigError(f"{where}.strip_env must contain variable names")
    return Cli(
        name=name,
        command=command,
        resume_command=resume,
        schema_args=schema_args,
        skill_prefix=_str(obj["skill_prefix"], f"{where}.skill_prefix"),
        output_parser=_parser(obj["output_parser"], f"{where}.output_parser"),
        quota=_quota(obj["quota"], f"{where}.quota"),
        env=env,
        strip_env=strip,
        host_bridge=_bridge(obj.get("host_bridge"), f"{where}.host_bridge"),
    )


def _check_acyclic(edges: Mapping[str, tuple[str, ...]]) -> None:
    state: dict[str, int] = {}

    def visit(node: str) -> None:
        state[node] = 1
        for target in edges.get(node, ()):
            if state.get(target) == 1:
                raise ConfigError(f"edges contain a cycle through '{target}'")
            if target not in state:
                visit(target)
        state[node] = 2

    for node in edges:
        if node not in state:
            visit(node)


def _graph(raw_nodes: Any, raw_edges: Any, clis: Mapping[str, Cli]) -> tuple[tuple[Node, ...], dict[str, tuple[str, ...]]]:
    items = _list(raw_nodes, "nodes")
    if not items:
        raise ConfigError("nodes must not be empty")
    nodes: list[Node] = []
    seen: set[str] = set()
    for index, item in enumerate(items):
        where = f"nodes[{index}]"
        obj = _obj(item, where)
        _keys(obj, where, {"id", "cli", "model", "capability", "cost"}, {"args"})
        node_id = _str(obj["id"], f"{where}.id")
        if node_id in seen:
            raise ConfigError(f"{where}.id '{node_id}' is duplicated")
        seen.add(node_id)
        cli = _str(obj["cli"], f"{where}.cli")
        if cli not in clis:
            raise ConfigError(f"{where}.cli '{cli}' is not declared in clis")
        nodes.append(Node(
            id=node_id,
            cli=cli,
            model=_str(obj["model"], f"{where}.model"),
            args=_str_list(obj.get("args", []), f"{where}.args"),
            capability=_int(obj["capability"], f"{where}.capability", 1, 4),
            cost=_int(obj["cost"], f"{where}.cost", 0, 3),
        ))
    edge_obj = _obj(raw_edges, "edges")
    for source, targets in edge_obj.items():
        if source not in seen:
            raise ConfigError(f"edges references unknown node '{source}'")
        for target in _list(targets, f"edges.{source}"):
            if not isinstance(target, str) or target not in seen:
                raise ConfigError(f"edges.{source} references unknown node {target!r}")
    edges = {node.id: tuple(_list(edge_obj.get(node.id, []), f"edges.{node.id}")) for node in nodes}
    _check_acyclic(edges)
    return tuple(nodes), edges


def load_config(data: Any) -> Config:
    """Validate a parsed configuration document and return an immutable Config."""
    obj = _obj(data, "config")
    for key in obj:
        if key in LEGACY_KEYS:
            raise ConfigError(
                f"legacy key '{key}' is not supported: {LEGACY_KEYS[key]}. "
                "Migrate to .autopilot/autopilot.v2.json at the post-022 cutover."
            )
    _keys(obj, "config", TOP_REQUIRED, DEFAULTS)
    values = {key: obj.get(key, default) for key, default in DEFAULTS.items()}

    branch = _str(obj["integration_branch"], "integration_branch")
    if any(ch.isspace() for ch in branch) or branch.startswith("-"):
        raise ConfigError("integration_branch must be a Git branch name")

    stage_obj = _obj(obj["stage_defaults"], "stage_defaults")
    _keys(stage_obj, "stage_defaults", STAGES)
    stage_defaults = {stage: _int(stage_obj[stage], f"stage_defaults.{stage}", 1, 4) for stage in STAGES}

    weights_obj = _obj(obj["scoring_weights"], "scoring_weights")
    _keys(weights_obj, "scoring_weights", {"quota_weight", "cost_weight", "overprovision_weight"})
    weights = Weights(
        quota_weight=_num(weights_obj["quota_weight"], "scoring_weights.quota_weight", 0),
        cost_weight=_num(weights_obj["cost_weight"], "scoring_weights.cost_weight", 0, strict=True),
        overprovision_weight=_num(weights_obj["overprovision_weight"], "scoring_weights.overprovision_weight", 0),
    )

    cli_obj = _obj(obj["clis"], "clis")
    if not cli_obj:
        raise ConfigError("clis must not be empty")
    clis: dict[str, Cli] = {}
    for name, value in cli_obj.items():
        if not name.strip():
            raise ConfigError("clis names must be non-empty")
        clis[name] = _cli(name, value)

    nodes, edges = _graph(obj["nodes"], obj["edges"], clis)

    return Config(
        integration_branch=branch,
        gate=_str(obj["gate"], "gate"),
        item_minutes=_int(values["item_minutes"], "item_minutes", 0),
        call_minutes=_int(values["call_minutes"], "call_minutes", 0),
        window_hours=_num(values["window_hours"], "window_hours", 0, strict=True),
        plan_attempts=_int(values["plan_attempts"], "plan_attempts", 1),
        code_attempts=_int(values["code_attempts"], "code_attempts", 1),
        review_attempts=_int(values["review_attempts"], "review_attempts", 1),
        cooldown_minutes=_num(values["cooldown_minutes"], "cooldown_minutes", 0),
        stall_seconds=_num(values["stall_seconds"], "stall_seconds", 0, strict=True),
        quota_poll_seconds=_num(values["quota_poll_seconds"], "quota_poll_seconds", 0, strict=True),
        quota_wait_seconds=_num(values["quota_wait_seconds"], "quota_wait_seconds", 0, strict=True),
        heartbeat_seconds=_num(values["heartbeat_seconds"], "heartbeat_seconds", 0, strict=True),
        stage_defaults=stage_defaults,
        weights=weights,
        clis=clis,
        nodes=nodes,
        edges=edges,
    )


def load_config_file(path: str | os.PathLike[str]) -> Config:
    """Read and validate a configuration file; errors name the file."""
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except OSError as error:
        raise ConfigError(f"{path}: cannot read configuration: {error}") from error
    except json.JSONDecodeError as error:
        raise ConfigError(f"{path}: invalid JSON: {error}") from error
    try:
        return load_config(data)
    except ConfigError as error:
        raise ConfigError(f"{path}: {error}") from error


def stage_complexity(cfg: Config, stage: str, task_complexity: int | None = None) -> int:
    """Complexity for a stage; an in-task `- **Complexity:** N` overrides the stage default."""
    if stage not in cfg.stage_defaults:
        raise ConfigError(f"unknown stage '{stage}'")
    if task_complexity is None:
        return cfg.stage_defaults[stage]
    return _int(task_complexity, "task complexity", 1, 4)


def timeout_seconds(minutes: int) -> float | None:
    """Convert an item or call limit in minutes; 0 disables the limit."""
    return minutes * 60.0 if minutes > 0 else None


# --------------------------------------------------------------------------
# Argument expansion, environment and redaction
# --------------------------------------------------------------------------

def _fill(text: str, values: Mapping[str, str | None]) -> str:
    def replace(match: re.Match[str]) -> str:
        name = match.group(1)
        if name not in PLACEHOLDERS:
            raise RoutingError(f"unknown placeholder {{{name}}}")
        value = values.get(name)
        if value is None:
            raise RoutingError(f"placeholder {{{name}}} has no value in this context")
        return value

    # Single pass: substituted values are never expanded again.
    return _PLACEHOLDER.sub(replace, text)


def expand_argv(template: Sequence[str], values: Mapping[str, str | None], args: Sequence[str] = ()) -> list[str]:
    """Expand an argv template without a shell. `{args}` splices node args in place."""
    argv: list[str] = []
    for element in template:
        if element == ARGS:
            argv.extend(args)
        else:
            argv.append(_fill(element, values))
    return argv


def build_env(cli: Cli, base_env: Mapping[str, str]) -> dict[str, str]:
    """Inherited environment minus `strip_env`, then the CLI's configured `env`."""
    strip = set(cli.strip_env)
    env = {key: value for key, value in base_env.items() if key not in strip}
    env.update(cli.env)
    return env


def secret_values(cli: Cli, base_env: Mapping[str, str]) -> tuple[str, ...]:
    """Values that must never reach logs: stripped inherited values and configured env values."""
    values = {base_env[name] for name in cli.strip_env if base_env.get(name)}
    values.update(value for value in cli.env.values() if value)
    return tuple(sorted(values, key=len, reverse=True))


def redact(text: str, secrets: Iterable[str]) -> str:
    for secret in sorted((s for s in secrets if s), key=len, reverse=True):
        text = text.replace(secret, _REDACTED)
    return text


# --------------------------------------------------------------------------
# Invocation and output parsing
# --------------------------------------------------------------------------

@dataclass
class Invocation:
    cli: str
    node: str
    model: str
    argv: list[str]
    env: dict[str, str]
    parser: OutputParser
    secrets: tuple[str, ...]
    resumed: bool
    schema_applied: bool
    cleanup_paths: list[Path] = field(default_factory=list)

    def cleanup(self) -> None:
        for path in self.cleanup_paths:
            path.unlink(missing_ok=True)
        self.cleanup_paths.clear()


def _write_schema_file(run_dir: Path, content: str) -> Path:
    path = run_dir / f"schema-{uuid.uuid4().hex}.json"
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
        handle.write(content)
    return path


def build_invocation(
    cfg: Config,
    node_id: str,
    prompt: str,
    *,
    session: str | None = None,
    schema: Any = None,
    run_dir: str | os.PathLike[str] | None = None,
    base_env: Mapping[str, str] | None = None,
) -> Invocation:
    """Build argv and environment for one node call. Call `cleanup()` after the call.

    A `session` selects `resume_command` (fresh session when None). A `schema`
    adds `schema_args` only when the CLI declares them; `{schema_file}` is
    written inside `run_dir` (default `$SDD_RUN`) and removed by `cleanup()`.
    """
    node = cfg.node(node_id)
    cli = cfg.clis[node.cli]
    base = dict(os.environ if base_env is None else base_env)
    if session is not None and not session:
        raise RoutingError("session must be a non-empty string or None (fresh session)")
    if session is not None and cli.resume_command is None:
        raise RoutingError(f"CLI '{cli.name}' declares no resume_command; a fresh session is required")
    template = cli.resume_command if session is not None else cli.command

    values: dict[str, str | None] = {"model": node.model, "prompt": prompt, "session": session}
    argv = expand_argv(template, values, node.args)

    schema_applied = False
    cleanup: list[Path] = []
    try:
        if schema is not None and cli.schema_args is not None:
            schema_json = json.dumps(schema, sort_keys=True, separators=(",", ":"))
            schema_values: dict[str, str | None] = {**values, "schema_json": schema_json, "schema_file": None}
            if any("{schema_file}" in element for element in cli.schema_args):
                directory = run_dir if run_dir is not None else base.get("SDD_RUN")
                if not directory:
                    raise RoutingError("{schema_file} requires run_dir or $SDD_RUN")
                path = _write_schema_file(Path(directory), schema_json)
                cleanup.append(path)
                schema_values["schema_file"] = str(path)
            argv.extend(expand_argv(cli.schema_args, schema_values))
            schema_applied = True
    except BaseException:
        for path in cleanup:
            path.unlink(missing_ok=True)
        raise

    return Invocation(
        cli=cli.name,
        node=node.id,
        model=node.model,
        argv=argv,
        env=build_env(cli, base),
        parser=cli.output_parser,
        secrets=secret_values(cli, base),
        resumed=session is not None,
        schema_applied=schema_applied,
        cleanup_paths=cleanup,
    )


@dataclass(frozen=True)
class Parsed:
    reply: str
    session_id: str | None
    events: tuple[tuple[str | None, str | None], ...]


def _lookup(obj: Any, path: str) -> Any:
    current = obj
    for segment in path.split("."):
        if isinstance(current, dict) and segment in current:
            current = current[segment]
        elif isinstance(current, list) and segment.isdigit() and int(segment) < len(current):
            current = current[int(segment)]
        else:
            return None
    return current


def _scalar(value: Any) -> str | None:
    if isinstance(value, str):
        return value
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return str(value)
    return None


def _json_objects(text: str) -> list[Any]:
    """Whole-document JSON (object or list), otherwise one JSON value per non-empty line (NDJSON)."""
    try:
        parsed = json.loads(text)
    except json.JSONDecodeError:
        objects: list[Any] = []
        first_error: tuple[int, json.JSONDecodeError] | None = None
        has_nonempty = False
        for number, line in enumerate(text.splitlines(), start=1):
            if not line.strip():
                continue
            has_nonempty = True
            try:
                objects.append(json.loads(line))
            except json.JSONDecodeError as error:
                if first_error is None:
                    first_error = (number, error)
        if not has_nonempty:
            raise ParseError("output is empty")
        if not objects:
            assert first_error is not None
            raise ParseError(f"output line {first_error[0]} is neither JSON nor NDJSON: {first_error[1]}") from first_error[1]
        return objects
    return parsed if isinstance(parsed, list) else [parsed]


def parse_output(parser: OutputParser, text: str) -> Parsed:
    """Apply the declared parser. Missing `session_id` yields None (fresh retry), never a guess."""
    if parser.kind == "raw_text":
        return Parsed(reply=text, session_id=None, events=())
    reply: str | None = None
    session: str | None = None
    events: list[tuple[str | None, str | None]] = []
    reply_paths = (parser.reply or "").split("|")
    session_paths = parser.session_id.split("|") if parser.session_id else []
    for item in _json_objects(text):
        if not isinstance(item, dict):
            continue
        empty_match = False
        for alt in reply_paths:
            value = _lookup(item, alt)
            if value is None:
                continue
            if isinstance(value, dict):
                reply = json.dumps(value)
                empty_match = False
                break
            if isinstance(value, str):
                if value:
                    reply = value
                    empty_match = False
                    break
                empty_match = True
                continue
            raise ParseError(f"reply path '{alt}' is not a string")
        if empty_match and reply is None:
            reply = ""
        for alt in session_paths:
            found = _lookup(item, alt)
            if isinstance(found, str) and found:
                session = found
                break
        if parser.event_type:
            kind = _scalar(_lookup(item, parser.event_type))
            if kind is not None:
                detail = _scalar(_lookup(item, parser.event_detail)) if parser.event_detail else None
                events.append((kind, detail))
    if reply is None:
        raise ParseError(f"reply path '{parser.reply}' not found in output")
    return Parsed(reply=reply, session_id=session, events=tuple(events))


# --------------------------------------------------------------------------
# Quota readings
# --------------------------------------------------------------------------

@dataclass(frozen=True)
class QuotaReading:
    remaining: int
    resets_at: int | None
    taken_at: float


def parse_quota(spec: QuotaSpec, text: str, now: float) -> tuple[int, int | None] | None:
    """Return (minimum remaining, resets_at of that window) or None when nothing matches."""
    matches = list(spec.regex.finditer(text))
    if not matches:
        return None
    best: tuple[int, int | None] | None = None
    for match in matches:
        groups = match.groupdict()
        resets = groups.get("resets_at")
        resets_at = int(resets) if resets is not None else None
        if resets_at is not None and resets_at < now:
            remaining, resets_at = 100, None  # window already reset
        elif groups.get("remaining") is not None:
            remaining = int(groups["remaining"])
        elif groups.get("used") is not None:
            remaining = 100 - int(groups["used"])
        else:
            raise QuotaUnavailable("quota regex matched without a remaining or used value")
        if not 0 <= remaining <= 100:
            raise QuotaUnavailable(f"quota value out of range: {remaining}")
        if best is None or remaining < best[0]:
            best = (remaining, resets_at)
    return best


def _default_runner(argv: list[str], env: Mapping[str, str], timeout: float) -> tuple[int, str]:
    completed = subprocess.run(argv, env=dict(env), capture_output=True, text=True,
                               timeout=timeout, check=False)
    return completed.returncode, completed.stdout + completed.stderr


def read_quota(
    cli: Cli,
    *,
    base_env: Mapping[str, str] | None = None,
    now: Callable[[], float] = time.time,
    runner: Callable[[list[str], Mapping[str, str], float], tuple[int, str]] | None = None,
) -> QuotaReading:
    """Run the CLI's quota command. Any failure raises QuotaUnavailable (fail closed)."""
    clock = now()
    if cli.quota is None:
        return QuotaReading(remaining=100, resets_at=None, taken_at=clock)
    base = dict(os.environ if base_env is None else base_env)
    env = build_env(cli, base)
    run = runner or _default_runner
    try:
        code, output = run(list(cli.quota.command), env, cli.quota.timeout_seconds)
    except subprocess.TimeoutExpired as error:
        raise QuotaUnavailable(f"quota command for '{cli.name}' timed out") from error
    except OSError as error:
        raise QuotaUnavailable(f"quota command for '{cli.name}' could not start: {error}") from error
    if code != 0:
        raise QuotaUnavailable(f"quota command for '{cli.name}' exited with {code}")
    result = parse_quota(cli.quota, redact(output, secret_values(cli, base)), clock)
    if result is None:
        raise QuotaUnavailable(f"quota output for '{cli.name}' matched no reading")
    return QuotaReading(remaining=result[0], resets_at=result[1], taken_at=clock)


def is_stale(reading: QuotaReading, now: float, max_age: float) -> bool:
    """Stale readings never authorize a call; a passed reset forces a fresh reading."""
    if now - reading.taken_at > max_age:
        return True
    return reading.resets_at is not None and now >= reading.resets_at


# --------------------------------------------------------------------------
# Pacing (rolling hour, fake-clock friendly)
# --------------------------------------------------------------------------

@dataclass(frozen=True)
class Gate:
    allowed: bool
    wait_seconds: float | None
    reason: str


class Pacer:
    """Tracks observed consumption per CLI in a rolling hour and decides whether a call may start."""

    def __init__(self, window_hours: float = 5.0) -> None:
        self.window_hours = window_hours
        self._usage: dict[str, list[tuple[float, float]]] = {}

    def record(self, cli_name: str, percent: float, at: float) -> None:
        if percent > 0:
            self._usage.setdefault(cli_name, []).append((at, percent))

    def observe(self, cli_name: str, before: QuotaReading, after: QuotaReading) -> None:
        """Record a drop between two readings of the same window; resets record nothing."""
        if before.resets_at == after.resets_at and after.remaining < before.remaining:
            self.record(cli_name, before.remaining - after.remaining, after.taken_at)

    def consumed(self, cli_name: str, now: float) -> float:
        entries = [(at, pct) for at, pct in self._usage.get(cli_name, []) if now - at < HOUR]
        self._usage[cli_name] = entries
        return sum(pct for _, pct in entries)

    def check(self, cli_name: str, cli: Cli, reading: QuotaReading, now: float) -> Gate:
        if cli.quota is None:
            return Gate(True, None, "unlimited")
        reserve = cli.quota.reserve
        if reading.remaining <= reserve:
            wait = (reading.resets_at - now) if reading.resets_at is not None and reading.resets_at > now else None
            return Gate(False, wait, f"reserve {reserve}% reached ({reading.remaining}% left)")
        if reading.resets_at is not None:
            hours_left = max(1.0, (reading.resets_at - now) / HOUR)
            allowance = (reading.remaining - reserve) / hours_left
        else:
            allowance = (100 - reserve) / self.window_hours
        used = self.consumed(cli_name, now)
        if used >= allowance:
            entries = self._usage.get(cli_name, [])
            wait = (min(at for at, _ in entries) + HOUR - now) if entries else None
            return Gate(False, wait, f"hourly allowance {allowance:.1f}% used ({used:.1f}%)")
        return Gate(True, None, "within allowance")


# --------------------------------------------------------------------------
# Graph selection and escalation
# --------------------------------------------------------------------------

@dataclass(frozen=True)
class Choice:
    node: Node | None
    waiting: bool = False
    wait_seconds: float | None = None
    needs_reading: tuple[str, ...] = ()
    blocked: str | None = None
    reasons: tuple[str, ...] = ()


@dataclass(frozen=True)
class _Assessment:
    status: str  # eligible | ineligible | needs_reading | unreadable | wait
    score: float | None
    wait: float | None
    cli: str
    reason: str


def _score(cfg: Config, node: Node, margin: float, complexity: int) -> float:
    w = cfg.weights
    return w.quota_weight * margin - w.cost_weight * node.cost - w.overprovision_weight * (node.capability - complexity)


def _assess(cfg: Config, node: Node, complexity: int, readings: Mapping[str, QuotaReading | None],
            pacer: Pacer, now: float, max_age: float, excluded: frozenset[str]) -> _Assessment:
    def out(status: str, reason: str, score: float | None = None, wait: float | None = None) -> _Assessment:
        return _Assessment(status, score, wait, node.cli, f"{node.id}: {reason}")

    if node.capability < complexity:
        return out("ineligible", f"capability {node.capability} below complexity {complexity}")
    if node.model in excluded:
        return out("ineligible", "model already used by an author (independence)")
    cli = cfg.clis[node.cli]
    if cli.quota is None:
        return out("eligible", "unlimited", _score(cfg, node, 1.0, complexity))
    if node.cli not in readings:
        return out("needs_reading", f"no quota reading for {node.cli}")
    reading = readings[node.cli]
    if reading is None:
        return out("unreadable", f"quota unreadable for {node.cli}")
    if is_stale(reading, now, max_age):
        return out("needs_reading", f"quota reading for {node.cli} is stale")
    gate = pacer.check(node.cli, cli, reading, now)
    if not gate.allowed:
        return out("wait", gate.reason, wait=gate.wait_seconds)
    margin = (reading.remaining - cli.quota.reserve) / (100 - cli.quota.reserve)
    return out("eligible", "eligible", _score(cfg, node, margin, complexity))


def _choose(cfg: Config, candidates: Sequence[Node], complexity: int, readings: Mapping[str, QuotaReading | None],
            pacer: Pacer, now: float, max_age: float, excluded: frozenset[str], ordered: bool) -> Choice:
    assessed = [(index, node, _assess(cfg, node, complexity, readings, pacer, now, max_age, excluded))
                for index, node in enumerate(candidates)]
    reasons = tuple(a.reason for _, _, a in assessed)
    eligible = [(index, node, a) for index, node, a in assessed if a.status == "eligible"]
    if eligible:
        if ordered:
            pick = eligible[0][1]
        else:
            pick = max(eligible, key=lambda item: (item[2].score, -item[0]))[1]
        return Choice(node=pick, reasons=reasons)
    needs = tuple(dict.fromkeys(a.cli for _, _, a in assessed if a.status == "needs_reading"))
    if needs:
        return Choice(node=None, needs_reading=needs, reasons=reasons)
    waits = [a.wait for _, _, a in assessed if a.status == "wait"]
    if any(a.status == "wait" for _, _, a in assessed):
        known = [w for w in waits if w is not None]
        return Choice(node=None, waiting=True, wait_seconds=min(known) if known else None, reasons=reasons)
    if not assessed:
        return Choice(node=None, blocked="no candidate nodes", reasons=reasons)
    return Choice(node=None, blocked="no eligible node: " + "; ".join(reasons), reasons=reasons)


def _max_age(cfg: Config, max_age: float | None) -> float:
    return cfg.quota_poll_seconds if max_age is None else max_age


def select(cfg: Config, complexity: int, readings: Mapping[str, QuotaReading | None], pacer: Pacer, *,
           now: float, excluded_models: Iterable[str] = (), max_age: float | None = None) -> Choice:
    """Pick the best eligible node by score (ties: configuration order).

    `readings` maps CLI name -> QuotaReading, or None when the reading failed.
    `excluded_models` lists models that must not be used (approver independence).
    """
    complexity = _int(complexity, "complexity", 1, 4)
    return _choose(cfg, cfg.nodes, complexity, readings, pacer, now, _max_age(cfg, max_age),
                   frozenset(excluded_models), ordered=False)


def escalate(cfg: Config, failed_node_id: str, complexity: int, readings: Mapping[str, QuotaReading | None],
             pacer: Pacer, *, now: float, excluded_models: Iterable[str] = (),
             max_age: float | None = None) -> Choice:
    """Choose the first eligible configured edge target of `failed_node_id`, in edge order.

    `blocked` explains why no edge is usable; the caller then retries in a fresh session.
    """
    complexity = _int(complexity, "complexity", 1, 4)
    targets = [cfg.node(target) for target in cfg.edges.get(failed_node_id, ())]
    if not targets:
        return Choice(node=None, blocked=f"no escalation edge from '{failed_node_id}'")
    return _choose(cfg, targets, complexity, readings, pacer, now, _max_age(cfg, max_age),
                   frozenset(excluded_models), ordered=True)
