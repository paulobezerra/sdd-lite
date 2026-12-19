#!/bin/sh
set -eu

# Guard before config, lock creation, hook sourcing, Git or any setup.
if [ -e .sdd-lite-migration.json ] || [ -L .sdd-lite-migration.json ]; then
  printf '%s\n' 'Migration interrupted; run $sdd-lite init.' >&2
  exit 1
fi

# SDD Lite host-side delivery runner.
# Usage: host-deliver.sh [--check] ITEM[:DEPENDS_ON,...] ...

DELIVERY_FILE=".autopilot/delivery.sh"
DELIVER_CMD="${SDD_DELIVER_CMD:-docker compose -f .autopilot/compose.yml exec -T agent python3 /skill/scripts/deliver.py}"

hash_file() {
  if command -v sha256sum >/dev/null 2>&1; then
    sha256sum "$1" | awk '{print $1}'
  elif command -v shasum >/dev/null 2>&1; then
    shasum -a 256 "$1" | awk '{print $1}'
  else
    cksum "$1" | awk '{print $1 "-" $2}'
  fi
}

hash_string() {
  if command -v sha256sum >/dev/null 2>&1; then
    printf '%s' "$1" | sha256sum | awk '{print substr($1, 1, 12)}'
  elif command -v shasum >/dev/null 2>&1; then
    printf '%s' "$1" | shasum -a 256 | awk '{print substr($1, 1, 12)}'
  else
    printf '%s' "$1" | cksum | awk '{print $1 "-" $2}'
  fi
}

CHECKOUT=$(pwd -P)
REPO_HASH=$(hash_string "$CHECKOUT")
STATE_DIR="/tmp/sdd-lite-checkout-$REPO_HASH"
JOURNAL="$STATE_DIR/projections.json"
LOCK_DIR="$STATE_DIR/lock.d"
if [ -e .specs ] || [ -L .specs ]; then
  if [ ! -f "$JOURNAL" ]; then
    if [ -e .sdd-lite ] || [ -L .sdd-lite ]; then
      printf '%s\n' 'Layout collision: both .specs and .sdd-lite exist; resolve the collision before retrying.' >&2
    else
      printf '%s\n' 'Legacy layout; run $sdd-lite init.' >&2
    fi
    exit 1
  fi
fi
if [ -n "${SDD_HOST_RUN:-}" ]; then
  HOST_RUN="$SDD_HOST_RUN"
else
  HOST_RUN="${TMPDIR:-/tmp}/sdd-lite-host-$REPO_HASH"
fi
mkdir -p "$STATE_DIR" "$HOST_RUN"
LOG="$HOST_RUN/logbook.md"
if ! mkdir "$LOCK_DIR" 2>/dev/null; then
  printf '%s\n' "another host delivery run owns $LOCK_DIR (journal $JOURNAL); confirm the owner, hooks and children are stopped before removing only a stale lock directory" >&2
  [ ! -f "$LOCK_DIR/owner" ] || cat "$LOCK_DIR/owner" >&2
  exit 1
fi
RUN_ID="$$-$(date +%s)"
TG_RUN_ID=$(python3 -c 'import uuid; print(uuid.uuid4().hex)')
printf 'pid=%s run=%s checkout=%s\n' "$$" "$RUN_ID" "$CHECKOUT" > "$LOCK_DIR/owner"
RUNTIME_ACTIVE=0
STOP_RUN=0
SUMMARY_FILE=""
PROJECTION_EXCLUDES=""
PROJECTION_ACTIVE=0
# Item whose verified mark the container accepted and whose host proof is not yet recorded (T021-27).
MARK_PENDING_ITEM=""
# Host socket bridges (S022-06): only the bridges declared by the configured CLIs, queried from the runner.
# Each bridge starts around a container run and stops when that run ends; a bridge this script did not start is left alone.
BRIDGE_PIDS=""
BRIDGE_SOCKETS=""
bridge_stop() {
  for _bridge_pid in $BRIDGE_PIDS; do
    kill "$_bridge_pid" 2>/dev/null || true
  done
  for _bridge_sock in $BRIDGE_SOCKETS; do
    rm -f -- "$_bridge_sock"
  done
  BRIDGE_PIDS=""
  BRIDGE_SOCKETS=""
}

bridge_start() {
  _bridge_rows=$(python3 "$SCRIPT_DIR/deliver.py" --bridge-config) || die "cannot read host_bridge declarations"
  [ -n "$_bridge_rows" ] || return 0
  command -v socat >/dev/null 2>&1 || die "socat is required by a configured host_bridge"
  _bridge_tab=$(printf '\t')
  while IFS="$_bridge_tab" read -r _bridge_sock _bridge_target _bridge_health; do
    case "$_bridge_sock" in
      *[[:space:]]*) die "host_bridge socket path must not contain whitespace: $_bridge_sock" ;;
    esac
    if [ "$_bridge_health" != "-" ] && ! curl -fsS -m 2 "http://$_bridge_target$_bridge_health" >/dev/null 2>&1; then
      die "host service at $_bridge_target is not answering $_bridge_health; start it before delivery"
    fi
    if [ -S "$_bridge_sock" ] && [ "$_bridge_health" != "-" ] && curl --unix-socket "$_bridge_sock" -fsS -m 2 "http://localhost$_bridge_health" >/dev/null 2>&1; then
      continue
    fi
    mkdir -p "$(dirname "$_bridge_sock")"
    chmod 700 "$(dirname "$_bridge_sock")"
    rm -f -- "$_bridge_sock"
    socat "UNIX-LISTEN:$_bridge_sock,unlink-early,mode=0600,fork" "TCP:$_bridge_target" >/dev/null 2>&1 &
    BRIDGE_PIDS="$BRIDGE_PIDS $!"
    BRIDGE_SOCKETS="$BRIDGE_SOCKETS $_bridge_sock"
    _bridge_wait=0
    while [ ! -S "$_bridge_sock" ] && [ "$_bridge_wait" -lt 50 ]; do
      sleep 0.1
      _bridge_wait=$((_bridge_wait + 1))
    done
    [ -S "$_bridge_sock" ] || die "host socket bridge $_bridge_sock did not start"
  done <<BRIDGES
$_bridge_rows
BRIDGES
}

rt() {
  if [ -n "${SCRIPT_DIR:-}" ] && [ -f "$SCRIPT_DIR/telegram_runtime.py" ]; then
    SDD_HOST_RUN="$HOST_RUN" SDD_STATE_DIR="$STATE_DIR" python3 "$SCRIPT_DIR/telegram_runtime.py" "$@"
  fi
}

cleanup() {
  _cleanup_status=$?
  bridge_stop
  _cleanup_rc=0
  if [ -n "$MARK_PENDING_ITEM" ]; then
    # A verifier that marks and exits 0 pauses the run; any other exit is an interruption.
    if [ "$_cleanup_status" -eq 0 ]; then
      log "BOOTSTRAP_PAUSE after $MARK_PENDING_ITEM: verifier exited after its verified mark; draft finalization skipped, next run resumes with it"
      if [ "$RUNTIME_ACTIVE" -eq 1 ]; then
        rt emit-event --run-id "$TG_RUN_ID" --event BOOTSTRAP_PAUSE --pace "${DELIVERY_PACE:-unknown}" --item "$MARK_PENDING_ITEM" --detail "verifier exited after its verified mark" || true
      fi
    else
      log "INTERRUPTED after verified mark of $MARK_PENDING_ITEM (exit $_cleanup_status); next run resumes with it"
    fi
  fi
  if [ -f "$JOURNAL" ]; then projection_action clear || _cleanup_rc=1; fi
  if [ -n "${SCRIPT_DIR:-}" ] && [ -f "$SCRIPT_DIR/deliver.py" ]; then
    python3 "$SCRIPT_DIR/deliver.py" --draft-restore || _cleanup_rc=1
  fi
  if [ -n "$SUMMARY_FILE" ]; then rm -f -- "$SUMMARY_FILE"; fi
  if [ -n "$PROJECTION_EXCLUDES" ]; then rm -f -- "$PROJECTION_EXCLUDES"; fi
  rm -f -- "$LOCK_DIR/owner"
  rmdir "$LOCK_DIR" 2>/dev/null || true
  if [ "$RUNTIME_ACTIVE" -eq 1 ]; then
    rt run-end --run-id "$TG_RUN_ID" || true
  fi
  rmdir "$STATE_DIR" 2>/dev/null || true
  if [ "$_cleanup_rc" -ne 0 ]; then printf '%s\n' "projection cleanup failed; preserve $JOURNAL and resolve the collision" >&2; return 1; fi
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

log() {
  _ts=$(date '+%H:%M:%S' 2>/dev/null || printf '00:00:00')
  _line="- $_ts $1"
  printf '%s\n' "$_line"
  printf '%s\n' "$_line" >> "$LOG"
}

die() {
  log "ERROR: $1"
  exit 1
}

# The journal is created before projections. Every recovery operation validates
# the complete owned tree before removing anything.
projection_action() {
  python3 - "$1" "$JOURNAL" "$CHECKOUT" "$RUN_ID" "${2:-}" <<'PYPROJ'
import base64, hashlib, json, os, pathlib, re, sys

action, journal_name, checkout, run_id, data_name = sys.argv[1:]
journal = pathlib.Path(journal_name)
owner_file = journal.with_name("projections.owner")
root = pathlib.Path(checkout)
def fail(message):
    raise SystemExit("projection recovery: " + message)
def digest(data):
    return hashlib.sha256(data).hexdigest()
def read_record():
    try:
        if journal.is_symlink() or not journal.is_file(): fail("invalid projection journal")
        data = json.loads(journal.read_text())
        if owner_file.is_symlink() or not owner_file.is_file(): fail("missing projection owner")
        owner = json.loads(owner_file.read_text())
        if data["checkout"] != checkout or not re.fullmatch(r"\d+-\d+", data["owner"]) or owner != {"checkout": checkout, "owner": data["owner"]} or not isinstance(data["files"], dict) or not data["files"]:
            fail("invalid journal owner or checkout")
        for name, entry in data["files"].items():
            if not re.fullmatch(r"\.specs/features/\d{3}-[A-Za-z0-9._-]+/(?:pr|review)\.md", name):
                fail("invalid owned path")
            raw = base64.b64decode(entry["data"], validate=True)
            if digest(raw) != entry["sha256"]:
                fail("invalid recorded content")
        return data
    except (OSError, ValueError, KeyError, TypeError) as error:
        fail(str(error))
def owned_dirs(data):
    result = {".specs", ".specs/features"}
    result.update(str(pathlib.PurePosixPath(name).parent) for name in data["files"])
    return result
def validate(data):
    dirs = owned_dirs(data)
    if os.path.lexists(root / ".specs"):
        for base, names, files in os.walk(root / ".specs", followlinks=False):
            relbase = pathlib.Path(base).relative_to(root).as_posix()
            if relbase not in dirs or pathlib.Path(base).is_symlink(): fail("unexpected directory")
            for name in names:
                rel = f"{relbase}/{name}"
                if rel not in dirs or (root / rel).is_symlink(): fail("unowned directory")
            for name in files:
                rel = f"{relbase}/{name}"
                path = root / rel
                if rel not in data["files"] or path.is_symlink() or not path.is_file() or digest(path.read_bytes()) != data["files"][rel]["sha256"]:
                    fail("changed or unowned file: " + rel)
        if (root / ".specs").is_symlink() or not (root / ".specs").is_dir(): fail("invalid root")
def materialize(data):
    if os.path.lexists(root / ".specs"): fail("projection path already exists")
    for name in sorted(owned_dirs(data), key=lambda v: (v.count("/"), v)):
        (root / name).mkdir()
    for name, entry in data["files"].items():
        with (root / name).open("xb") as handle:
            handle.write(base64.b64decode(entry["data"]))
def remove(data):
    validate(data)
    for name in data["files"]:
        path = root / name
        if os.path.lexists(path): path.unlink()
    for name in sorted(owned_dirs(data), key=lambda v: (-v.count("/"), v)):
        path = root / name
        if path.exists(): path.rmdir()
try:
    if action == "prepare":
        if journal.exists() or os.path.lexists(root / ".specs"): fail("projection collision")
        records = json.loads(pathlib.Path(data_name).read_text())
        files = {}
        for item in records:
            name = item["item"]
            if not re.fullmatch(r"\d{3}-[A-Za-z0-9._-]+", name): fail("invalid item")
            for kind in ("pr", "review"):
                raw = item[kind].encode("utf-8")
                path = f".specs/features/{name}/{kind}.md"
                if path in files: fail("duplicate item")
                files[path] = {"data": base64.b64encode(raw).decode(), "sha256": digest(raw)}
        data = {"checkout": checkout, "owner": run_id, "files": files}
        with owner_file.open("x") as handle:
            json.dump({"checkout": checkout, "owner": run_id}, handle); handle.flush(); os.fsync(handle.fileno())
        with journal.open("x") as handle:
            json.dump(data, handle); handle.flush(); os.fsync(handle.fileno())
        materialize(data)
    elif action == "resume":
        materialize(read_record())
    elif action in ("suspend", "clear"):
        remove(read_record())
        if action == "clear":
            journal.unlink()
            owner_file.unlink()
    else:
        fail("unknown action")
except (OSError, ValueError, KeyError, TypeError) as error:
    fail(str(error))
PYPROJ
}

if [ -f "$JOURNAL" ]; then
  projection_action clear || die "cannot recover $JOURNAL; preserve files and resolve the collision"
elif [ -e "$STATE_DIR/projections.owner" ] || [ -L "$STATE_DIR/projections.owner" ]; then
  die "orphan projection owner in $STATE_DIR; resolve the collision"
fi
if [ -e .specs ] || [ -L .specs ]; then
  die "legacy root remains after recovery; resolve the collision"
fi

CHECK_ONLY=0
BOOTSTRAP_ONLY=0
ITEMS=""
for _arg in "$@"; do
  if [ "$_arg" = "--check" ]; then
    CHECK_ONLY=1
  elif [ "$_arg" = "--bootstrap-import" ]; then
    BOOTSTRAP_ONLY=1
  else
    ITEMS="${ITEMS:+$ITEMS }$_arg"
  fi
done

if [ "$BOOTSTRAP_ONLY" -eq 1 ]; then
  if [ "$CHECK_ONLY" -eq 1 ] || [ -n "$ITEMS" ]; then
    printf '%s\n' "usage: host-deliver.sh --bootstrap-import (alone)" >&2
    exit 1
  fi
elif [ -z "$ITEMS" ]; then
  printf '%s\n' "usage: host-deliver.sh [--check] ITEM[:DEPENDS_ON,...] ..." >&2
  exit 1
fi

# Validate .autopilot/delivery.sh and compose :ro mount before sourcing or running container.
[ -f "$DELIVERY_FILE" ] || die "missing $DELIVERY_FILE"
sh -n "$DELIVERY_FILE" || die "syntax error in $DELIVERY_FILE"

if [ -z "${SDD_DELIVER_CMD:-}" ] && [ -f ".autopilot/compose.yml" ]; then
  if ! grep -Eq '^[[:space:]]*-[[:space:]].*delivery\.sh:[^[:space:]]*:ro([[:space:]#"'\'']|$)' ".autopilot/compose.yml"; then
    die ".autopilot/compose.yml must mount $DELIVERY_FILE with :ro"
  fi
fi

DELIVERY_HASH=$(hash_file "$DELIVERY_FILE")

# shellcheck source=/dev/null
. "./$DELIVERY_FILE"

case "${DELIVERY_PACE:-}" in
  end-of-run|per-feature) ;;
  *) die "DELIVERY_PACE must be 'end-of-run' or 'per-feature' in $DELIVERY_FILE" ;;
esac

[ -n "${INTEGRATION_BRANCH:-}" ] || die "INTEGRATION_BRANCH must be non-empty in $DELIVERY_FILE"

# Load the same branch validator as the runner before hooks, fetches or container work.
SCRIPT_DIR=$(CDPATH= cd "$(dirname "$0")" && pwd -P)
if ! python3 - "$SCRIPT_DIR/deliver.py" "$INTEGRATION_BRANCH" <<'PYBRANCH'
import importlib.util, sys
sys.dont_write_bytecode = True
try:
    spec = importlib.util.spec_from_file_location("sdd_lite_runner", sys.argv[1])
    runner = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(runner)
    if runner.BASE != sys.argv[2]:
        raise ValueError("host integration branch differs from JSON integration_branch")
except (Exception, SystemExit) as error:
    print(f"integration branch validation failed: {error}", file=sys.stderr)
    sys.exit(1)
PYBRANCH
then
  die "integration branch declarations must match"
fi

python3 "$SCRIPT_DIR/deliver.py" --draft-park || die "cannot park owned release draft"

if [ "$DELIVERY_PACE" = "per-feature" ]; then
  command -v deliver_item >/dev/null 2>&1 || die "$DELIVERY_FILE must define deliver_item for per-feature pace"
  command -v verify_item >/dev/null 2>&1 || die "$DELIVERY_FILE must define verify_item for per-feature pace"
else
  command -v deliver_run >/dev/null 2>&1 || die "$DELIVERY_FILE must define deliver_run for end-of-run pace"
fi

verify_delivery_hash() {
  _now_hash=$(hash_file "$DELIVERY_FILE")
  if [ "$_now_hash" != "$DELIVERY_HASH" ]; then
    die "$DELIVERY_FILE changed during container execution; aborting"
  fi
}

run_deliver() {
  _rc=0
  if [ "$PROJECTION_ACTIVE" -eq 1 ]; then projection_action suspend || die "cannot suspend projections"; fi
  bridge_start
  eval "$DELIVER_CMD \"\$@\"" || _rc=$?
  bridge_stop
  if [ "$PROJECTION_ACTIVE" -eq 1 ]; then projection_action resume || die "cannot restore projections"; fi
  verify_delivery_hash
  if [ "$_rc" -eq 0 ] && [ "$1" = "--mark-delivered" ]; then MARK_PENDING_ITEM=$2; fi
  return "$_rc"
}

protect_projection_index() {
  SDD_PROJECTION_CONFIG_COUNT=${GIT_CONFIG_COUNT:-0}
  case "$SDD_PROJECTION_CONFIG_COUNT" in ''|*[!0-9]*) die "invalid GIT_CONFIG_COUNT" ;; esac
  PROJECTION_EXCLUDES=$(mktemp "$HOST_RUN/projection-excludes.XXXXXXXX") || die "cannot protect projection index"
  SDD_PREVIOUS_EXCLUDES=$(git config --path --get core.excludesfile 2>/dev/null || true)
  if [ -z "$SDD_PREVIOUS_EXCLUDES" ] && [ -n "${HOME:-}" ]; then
    SDD_PREVIOUS_EXCLUDES="${XDG_CONFIG_HOME:-$HOME/.config}/git/ignore"
  fi
  if [ -n "$SDD_PREVIOUS_EXCLUDES" ] && [ -f "$SDD_PREVIOUS_EXCLUDES" ]; then cat "$SDD_PREVIOUS_EXCLUDES" > "$PROJECTION_EXCLUDES"; fi
  printf '\n/.specs/\n' >> "$PROJECTION_EXCLUDES"
  export "GIT_CONFIG_KEY_$SDD_PROJECTION_CONFIG_COUNT=core.excludesfile" "GIT_CONFIG_VALUE_$SDD_PROJECTION_CONFIG_COUNT=$PROJECTION_EXCLUDES"
  GIT_CONFIG_COUNT=$((SDD_PROJECTION_CONFIG_COUNT + 1))
  export GIT_CONFIG_COUNT
}

unprotect_projection_index() {
  GIT_CONFIG_COUNT=$SDD_PROJECTION_CONFIG_COUNT
  export GIT_CONFIG_COUNT
  unset "GIT_CONFIG_KEY_$SDD_PROJECTION_CONFIG_COUNT" "GIT_CONFIG_VALUE_$SDD_PROJECTION_CONFIG_COUNT"
  rm -f -- "$PROJECTION_EXCLUDES"
  PROJECTION_EXCLUDES=""
}

prepare_projection() {
  _projection_data=$(mktemp "$HOST_RUN/projection-data.XXXXXXXX") || die "cannot prepare projections"
  if ! run_deliver --projection-data "$@" > "$_projection_data"; then
    rm -f -- "$_projection_data"
    die "cannot read committed projection inputs"
  fi
  projection_action prepare "$_projection_data" || die "cannot create legacy projections"
  protect_projection_index
  rm -f -- "$_projection_data"
  PROJECTION_ACTIVE=1
}

clear_projection() {
  projection_action clear || die "cannot remove legacy projections"
  unprotect_projection_index
  PROJECTION_ACTIVE=0
}

prepare_summary() {
  SUMMARY_FILE=$(mktemp "$HOST_RUN/summary.XXXXXXXX") || die "cannot create delivery summary"
  # run_deliver resolves the exact item and reviewed commits from committed Review files.
  run_deliver --delivery-summary "$@" > "$SUMMARY_FILE" || die "cannot prepare delivery summary"
  chmod 400 "$SUMMARY_FILE" || die "cannot protect delivery summary"
  SUMMARY_HASH=$(hash_file "$SUMMARY_FILE")
  SDD_LITE_DELIVERY_SUMMARY="$(cd "$(dirname "$SUMMARY_FILE")" && pwd -P)/$(basename "$SUMMARY_FILE")"
  export SDD_LITE_DELIVERY_SUMMARY
}

verify_summary() {
  [ -f "$SUMMARY_FILE" ] && [ "$(hash_file "$SUMMARY_FILE")" = "$SUMMARY_HASH" ] || die "delivery summary changed during hook"
}

clear_summary() {
  verify_summary
  rm -f -- "$SUMMARY_FILE"
  SUMMARY_FILE=""
  unset SDD_LITE_DELIVERY_SUMMARY
}

has_origin() {
  git remote get-url origin >/dev/null 2>&1
}

fetch_origin() {
  if has_origin; then
    git fetch -q origin "$INTEGRATION_BRANCH"
  fi
}

call_on_failure() {
  if command -v on_failure >/dev/null 2>&1; then
    on_failure "$1" "$2" "$3" "$4" || true
  fi
}

is_in_list() {
  case " $2 " in
    *" $1 "*) return 0 ;;
    *) return 1 ;;
  esac
}

# Release bootstrap (S021-07): import the v1 021 checkpoint from the host logbook before any selection.
# The host fetches public origin and passes only counts and the branch; the container verifies the marker,
# private history, the reviewed branch and the committed migration, then records the import.
BOOTSTRAP_ITEM="021-unify-feature-and-spec"
BOOTSTRAP_BRANCH="feature/$BOOTSTRAP_ITEM"

bootstrap_import() {
  _bs_delivered=$(grep -F "DELIVERED_AND_VERIFIED $BOOTSTRAP_ITEM (" "$LOG" 2>/dev/null || true)
  _bs_paused=$(grep -F "BOOTSTRAP_PAUSE after $BOOTSTRAP_ITEM:" "$LOG" 2>/dev/null || true)
  _bs_count=$(printf '%s' "$_bs_delivered" | grep -c . || true)
  _bs_pause_count=$(printf '%s' "$_bs_paused" | grep -c . || true)
  _bs_branch="-"
  if [ "$_bs_count" = 1 ]; then
    _bs_branch=$(printf '%s\n' "$_bs_delivered" | sed -n "s/.*DELIVERED_AND_VERIFIED $BOOTSTRAP_ITEM (\([^)]*\)).*/\1/p")
    [ -n "$_bs_branch" ] || _bs_branch="-"
  fi
  fetch_origin || die "git fetch origin $INTEGRATION_BRANCH failed"
  if ! run_deliver --bootstrap-import "$_bs_count" "$_bs_pause_count" "$_bs_branch"; then
    die "v1 bootstrap checkpoint for $BOOTSTRAP_ITEM was not imported; resolve the diagnostic above before selection"
  fi
}

run_preflight() {
  bootstrap_import
  if command -v check_delivery >/dev/null 2>&1; then
    check_delivery || die "check_delivery failed"
  fi
  fetch_origin || die "git fetch origin $INTEGRATION_BRANCH failed"
  if [ "$DELIVERY_PACE" = "per-feature" ] \
    && git rev-parse --verify "refs/remotes/origin/$INTEGRATION_BRANCH" >/dev/null 2>&1 \
    && git rev-parse --verify "refs/heads/$INTEGRATION_BRANCH" >/dev/null 2>&1; then
    if ! git merge-base --is-ancestor "refs/heads/$INTEGRATION_BRANCH" "refs/remotes/origin/$INTEGRATION_BRANCH"; then
      die "local $INTEGRATION_BRANCH is not an ancestor of origin/$INTEGRATION_BRANCH; push setup commits before per-feature delivery"
    fi
  fi
  _chk_rc=0
  # Host ownership of the parked draft: a bare --check would restore it before finalization.
  # shellcheck disable=SC2086
  run_deliver --host-batch --check $ITEMS || _chk_rc=$?
  if [ "$_chk_rc" -ne 0 ]; then
    die "container --check failed (exit $_chk_rc)"
  fi
  log "HOST_CHECK OK"
}

if [ "$BOOTSTRAP_ONLY" -eq 1 ]; then
  bootstrap_import
  exit 0
fi

run_preflight

if [ "$CHECK_ONLY" -eq 1 ]; then
  exit 0
fi

rt run-start --run-id "$TG_RUN_ID" --pace "$DELIVERY_PACE" --pid "$$" || true
RUNTIME_ACTIVE=1

configured_backlog_path() {
  python3 -c '
import pathlib, re
p = pathlib.Path(".sdd-lite/project-context.md")
if p.is_file():
    t = p.read_text(encoding="utf-8", errors="replace")
    if re.search(r"(?im)^-\s*\*\*Project backlog:\*\*\s*disabled\b", t):
        raise SystemExit(0)
    m = re.search(r"(?im)^-\s*\*\*Backlog path:\*\*\s*`?([^`\n]+?)`?\s*$", t)
    if m:
        print(m.group(1).strip())
        raise SystemExit(0)
print(".sdd-lite/backlog.md")
'
}

safe_point_and_controls() {
  rt safe-point-enter --run-id "$TG_RUN_ID" || true
  if [ -n "${SDD_HOST_SAFE_POINT_HOOK:-}" ]; then
    sh -c "$SDD_HOST_SAFE_POINT_HOOK" || true
  fi
  rt safe-point-leave --run-id "$TG_RUN_ID" || true

  _bpath=$(configured_backlog_path || true)
  while [ -n "$(git status --porcelain 2>/dev/null)" ]; do
    if [ -n "$_bpath" ] && [ -n "$(git status --porcelain -- "$_bpath" 2>/dev/null)" ]; then
      _dirty_msg="uncommitted backlog flush in $_bpath must be committed or stashed before continuing"
    else
      _dirty_msg="uncommitted changes in worktree must be committed or stashed before continuing"
    fi
    log "$_dirty_msg"
    rt run-update --run-id "$TG_RUN_ID" --state paused || true
    _d_choice=$(rt wait-decision --run-id "$TG_RUN_ID" --kind dirty_backlog --pace "$DELIVERY_PACE" --reason "$_dirty_msg" --choices "Retomar|Parar execução") || {
      STOP_RUN=1
      return 1
    }
    if [ "$_d_choice" = "Parar execução" ]; then
      STOP_RUN=1
      return 1
    fi
  done
  rt run-update --run-id "$TG_RUN_ID" --state running || true

  _ctrls=$(rt check-controls --run-id "$TG_RUN_ID" 2>/dev/null || printf '0 0')
  _want_pause=${_ctrls%% *}
  _want_stop=${_ctrls#* }
  if [ "$_want_stop" = "1" ]; then
    STOP_RUN=1
    log "RUN_STOPPED by Telegram control"
    return 1
  fi
  if [ "$_want_pause" = "1" ]; then
    rt run-update --run-id "$TG_RUN_ID" --state paused || true
    _p_choice=$(rt wait-decision --run-id "$TG_RUN_ID" --kind paused --pace "$DELIVERY_PACE" --reason "Run paused by owner" --choices "Retomar") || _p_choice=""
    rt clear-pause --run-id "$TG_RUN_ID" || true
    rt run-update --run-id "$TG_RUN_ID" --state running || true
    _ctrls2=$(rt check-controls --run-id "$TG_RUN_ID" 2>/dev/null || printf '0 0')
    _want_stop2=${_ctrls2#* }
    if [ "$_want_stop2" = "1" ] || [ "$_p_choice" = "Parar execução" ]; then
      STOP_RUN=1
      log "RUN_STOPPED by Telegram control"
      return 1
    fi
  fi
  return 0
}

if [ "$DELIVERY_PACE" = "end-of-run" ]; then
  BLOCKED=""
  for _spec in $ITEMS; do
    if ! safe_point_and_controls; then
      break
    fi
    case "$_spec" in
      *:*)
        _item=${_spec%%:*}
        _deps=${_spec#*:}
        ;;
      *)
        _item=$_spec
        _deps=""
        ;;
    esac

    if run_deliver --is-delivered "$_item" || run_deliver --is-privately-ready "$_item"; then
      log "$_item: already delivered or privately ready"
      continue
    fi

    _dep_failed=0
    if [ -n "$_deps" ]; then
      _old_ifs=$IFS
      IFS=','
      for _dep in $_deps; do
        [ -n "$_dep" ] || continue
        if is_in_list "$_dep" "$BLOCKED"; then
          log "$_item: skipped, depends on blocked $_dep"
          _dep_failed=1
          break
        fi
        if ! run_deliver --is-delivered "$_dep" && ! run_deliver --is-privately-ready "$_dep"; then
          log "$_item: skipped, missing dependency $_dep"
          _dep_failed=1
          break
        fi
      done
      IFS=$_old_ifs
    fi
    if [ "$_dep_failed" -eq 1 ]; then
      BLOCKED="${BLOCKED:+$BLOCKED }$_item"
      continue
    fi

    while true; do
      rt run-update --run-id "$TG_RUN_ID" --state running --active-item "$_item" || true
      _item_rc=0
      run_deliver --host-batch "$_item" || _item_rc=$?
      if [ "$_item_rc" -eq 0 ]; then
        break
      fi
      log "$_item: BLOCKED (container exit $_item_rc)"
      rt emit-event --run-id "$TG_RUN_ID" --event BLOCKED --pace "$DELIVERY_PACE" --item "$_item" --detail "container exit $_item_rc" || true
      rt run-update --run-id "$TG_RUN_ID" --state blocked --active-item "$_item" || true
      _b_choice=$(rt wait-decision --run-id "$TG_RUN_ID" --kind blocked_item --pace "$DELIVERY_PACE" --item "$_item" --reason "container exit $_item_rc" --choices "Retomar|Pular item|Parar execução") || _b_choice=""
      if [ "$_b_choice" = "Retomar" ]; then
        continue
      fi
      BLOCKED="${BLOCKED:+$BLOCKED }$_item"
      if [ "$_b_choice" = "Parar execução" ]; then
        STOP_RUN=1
      fi
      break
    done
    rt run-update --run-id "$TG_RUN_ID" --state running --clear-active-item || true
    if [ "$STOP_RUN" -eq 1 ]; then
      break
    fi
  done

  if [ "$STOP_RUN" -eq 1 ]; then
    rt emit-event --run-id "$TG_RUN_ID" --event HOST_FINISHED --pace "$DELIVERY_PACE" --detail "stopped early; blocked: ${BLOCKED:-none}" || true
    log "HOST_FINISHED (stopped early; blocked: ${BLOCKED:-none})"
    exit 1
  fi

  _batch_rc=0
  if [ -n "$BLOCKED" ]; then
    _batch_rc=1
  fi
  fetch_origin || true

  _delivered_lines=$(
    # shellcheck disable=SC2086
    run_deliver --delivered-list $ITEMS
  )
  verify_delivery_hash

  _delivered_items=""
  _last_branch=""
  if [ -n "$_delivered_lines" ]; then
    _old_ifs=$IFS
    IFS='
'
    for _line in $_delivered_lines; do
      [ -n "$_line" ] || continue
      _d_item=${_line%% *}
      _d_branch=${_line#* }
      _delivered_items="${_delivered_items:+$_delivered_items }$_d_item"
      _last_branch="$_d_branch"
    done
    IFS=$_old_ifs
  fi

  if [ -n "$_delivered_items" ]; then
    # shellcheck disable=SC2086
    prepare_summary $_delivered_items
    # shellcheck disable=SC2086
    prepare_projection $_delivered_items
    if ! deliver_run "$_delivered_items" "$_last_branch"; then
      call_on_failure "run" "$_last_branch" "deliver" "deliver_run failed"
      rt emit-event --run-id "$TG_RUN_ID" --event DELIVERY_FAILED --pace "$DELIVERY_PACE" --branch "$_last_branch" --detail "deliver_run failed" || true
      die "DELIVERY_FAILED (deliver_run)"
    fi
    verify_summary
    _ev_file=""
    _verify_hook=""
    if command -v verify_run >/dev/null 2>&1; then
      _ev_file=$(mktemp "$HOST_RUN/verified-evidence.XXXXXXXX") || die "cannot create verifier evidence file"
      _verify_hook="verify_run"
      if ! SDD_LITE_VERIFIED_EVIDENCE="$_ev_file" verify_run "$_delivered_items" "$_last_branch"; then
        rm -f -- "$_ev_file"
        call_on_failure "run" "$_last_branch" "verify" "verify_run failed"
        rt emit-event --run-id "$TG_RUN_ID" --event DELIVERY_FAILED --pace "$DELIVERY_PACE" --branch "$_last_branch" --detail "verify_run failed" || true
        die "DELIVERY_FAILED (verify_run)"
      fi
    fi
    clear_projection
    clear_summary
    # Mark only the items whose batch hook and optional verifier succeeded.
    # shellcheck disable=SC2086
    run_deliver --mark-batch-delivered $_delivered_items || die "could not record host delivery"
    _last_head=$(git rev-parse --verify "refs/heads/${_last_branch}^{commit}")
    # shellcheck disable=SC2086
    run_deliver --record-host-proof end-of-run "$_last_branch" "$_last_head" deliver_run "$_verify_hook" "$_ev_file" $_delivered_items
    [ -z "$_ev_file" ] || rm -f -- "$_ev_file"
    for _d_item in $_delivered_items; do
      rt emit-event --run-id "$TG_RUN_ID" --event DELIVERED_AND_VERIFIED --pace "$DELIVERY_PACE" --item "$_d_item" --branch "$_last_branch" || true
    done
  fi

  if [ "$_batch_rc" -eq 0 ]; then
    # shellcheck disable=SC2086
    if ! run_deliver --finalize-host-draft end-of-run $ITEMS; then
      log "DRAFT_NOT_FINALIZED: proof unavailable or destination conflict"
    fi
  fi

  rt emit-event --run-id "$TG_RUN_ID" --event HOST_FINISHED --pace "$DELIVERY_PACE" --detail "container exit $_batch_rc" || true
  log "HOST_FINISHED (container exit $_batch_rc)"
  exit "$_batch_rc"
fi

# per-feature pace
BLOCKED=""
for _spec in $ITEMS; do
  if ! safe_point_and_controls; then
    break
  fi
  case "$_spec" in
    *:*)
      _item=${_spec%%:*}
      _deps=${_spec#*:}
      ;;
    *)
      _item=$_spec
      _deps=""
      ;;
  esac

  if run_deliver --is-delivered "$_item"; then
    log "$_item: already delivered"
    continue
  fi

  _dep_failed=0
  if [ -n "$_deps" ]; then
    _old_ifs=$IFS
    IFS=','
    for _dep in $_deps; do
      [ -n "$_dep" ] || continue
      if is_in_list "$_dep" "$BLOCKED"; then
        log "$_item: skipped, depends on blocked $_dep"
        _dep_failed=1
        break
      fi
      if ! run_deliver --is-delivered "$_dep"; then
        log "$_item: skipped, missing dependency $_dep"
        _dep_failed=1
        break
      fi
    done
    IFS=$_old_ifs
  fi
  if [ "$_dep_failed" -eq 1 ]; then
    BLOCKED="${BLOCKED:+$BLOCKED }$_item"
    continue
  fi

  _item_delivered=0
  while true; do
    fetch_origin || die "git fetch origin $INTEGRATION_BRANCH failed"
    rt run-update --run-id "$TG_RUN_ID" --state running --active-item "$_item" || true
    _item_rc=0
    run_deliver --defer-integrate "$_item" || _item_rc=$?
    if [ "$_item_rc" -eq 0 ]; then
      _item_delivered=1
      break
    fi
    log "$_item: BLOCKED (container exit $_item_rc)"
    rt emit-event --run-id "$TG_RUN_ID" --event BLOCKED --pace "$DELIVERY_PACE" --item "$_item" --detail "container exit $_item_rc" || true
    rt run-update --run-id "$TG_RUN_ID" --state blocked --active-item "$_item" || true
    _b_choice=$(rt wait-decision --run-id "$TG_RUN_ID" --kind blocked_item --pace "$DELIVERY_PACE" --item "$_item" --reason "container exit $_item_rc" --choices "Retomar|Pular item|Parar execução") || _b_choice=""
    if [ "$_b_choice" = "Retomar" ]; then
      continue
    fi
    BLOCKED="${BLOCKED:+$BLOCKED }$_item"
    if [ "$_b_choice" = "Parar execução" ]; then
      STOP_RUN=1
    fi
    break
  done
  if [ "$_item_delivered" -eq 0 ]; then
    rt run-update --run-id "$TG_RUN_ID" --state running --clear-active-item || true
    if [ "$STOP_RUN" -eq 1 ]; then
      break
    fi
    continue
  fi

  _ready_info=$(run_deliver --ready-info "$_item")
  verify_delivery_hash
  _branch=${_ready_info%% *}
  _head=${_ready_info#* }

  prepare_summary "$_item=$_head"
  prepare_projection "$_item=$_head"
  if ! deliver_item "$_item" "$_branch" "$_head"; then
    call_on_failure "$_item" "$_branch" "deliver" "deliver_item failed"
    rt emit-event --run-id "$TG_RUN_ID" --event DELIVERY_FAILED --pace "$DELIVERY_PACE" --item "$_item" --branch "$_branch" --detail "deliver_item failed" || true
    die "DELIVERY_FAILED $_item (deliver_item)"
  fi

  verify_summary
  _ev_file=$(mktemp "$HOST_RUN/verified-evidence.XXXXXXXX") || die "cannot create verifier evidence file"
  if ! SDD_LITE_VERIFIED_EVIDENCE="$_ev_file" verify_item "$_item" "$_branch" "$_head"; then
    rm -f -- "$_ev_file"
    call_on_failure "$_item" "$_branch" "verify" "verify_item failed"
    rt emit-event --run-id "$TG_RUN_ID" --event DELIVERY_FAILED --pace "$DELIVERY_PACE" --item "$_item" --branch "$_branch" --detail "verify_item failed" || true
    die "DELIVERY_FAILED $_item (verify_item)"
  fi

  clear_projection
  clear_summary
  fetch_origin || die "git fetch origin $INTEGRATION_BRANCH failed"
  run_deliver --mark-delivered "$_item" "$_head"
  run_deliver --record-host-proof per-feature "$_branch" "$_head" deliver_item verify_item "$_ev_file" "$_item"
  rm -f -- "$_ev_file"
  MARK_PENDING_ITEM=""
  log "DELIVERED_AND_VERIFIED $_item ($_branch)"
  rt emit-event --run-id "$TG_RUN_ID" --event DELIVERED_AND_VERIFIED --pace "$DELIVERY_PACE" --item "$_item" --branch "$_branch" || true
  rt run-update --run-id "$TG_RUN_ID" --state running --clear-active-item || true
done

if [ -z "$BLOCKED" ] && [ "$STOP_RUN" -eq 0 ]; then
  # shellcheck disable=SC2086
  if ! run_deliver --finalize-host-draft per-feature $ITEMS; then
    log "DRAFT_NOT_FINALIZED: proof unavailable or destination conflict"
  fi
fi

rt emit-event --run-id "$TG_RUN_ID" --event HOST_FINISHED --pace "$DELIVERY_PACE" --detail "blocked: ${BLOCKED:-none}" || true
log "HOST_FINISHED blocked: ${BLOCKED:-none}"
if [ -n "$BLOCKED" ] || [ "$STOP_RUN" -eq 1 ]; then
  exit 1
fi
exit 0
