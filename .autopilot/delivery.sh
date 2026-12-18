#!/bin/sh
# Host-only delivery script for SDD Lite release/v2.0.
# Merges each reviewed spec branch into release/v2.0 and pushes to origin (never touches main, never opens a PR).

DELIVERY_PACE="per-feature"
INTEGRATION_BRANCH="release/v2.0"
BASE_BRANCH="main"
OLLAMA_SOCK=".autopilot/.ollama/host.sock"

ensure_ollama_bridge() {
  if command -v socat >/dev/null 2>&1 && curl -fsS -m 2 http://127.0.0.1:11434/api/tags >/dev/null 2>&1; then
    mkdir -p ".autopilot/.ollama"
    chmod 700 ".autopilot/.ollama"
    if ! curl --unix-socket "$OLLAMA_SOCK" -fsS -m 2 http://localhost/api/tags >/dev/null 2>&1; then
      rm -f "$OLLAMA_SOCK"
      nohup socat "UNIX-LISTEN:$OLLAMA_SOCK,unlink-early,mode=0600,fork" TCP:127.0.0.1:11434 >/dev/null 2>&1 &
      sleep 1
    fi
  fi
}

check_delivery() {
  ensure_ollama_bridge
  git fetch origin "$BASE_BRANCH" >/dev/null 2>&1 || return 1
  if ! git ls-remote --exit-code --heads origin "$INTEGRATION_BRANCH" >/dev/null 2>&1; then
    if ! git show-ref --verify --quiet "refs/heads/$INTEGRATION_BRANCH"; then
      git branch "$INTEGRATION_BRANCH" "origin/$BASE_BRANCH"
    fi
    git push origin "$INTEGRATION_BRANCH"
  fi
}

deliver_item() {
  _item="$1"
  _branch="$2"
  _head="${3:-}"

  git fetch origin "$INTEGRATION_BRANCH" >/dev/null 2>&1 || return 1
  if git show-ref --verify --quiet "refs/heads/$INTEGRATION_BRANCH"; then
    git checkout "$INTEGRATION_BRANCH"
    git merge --ff-only "origin/$INTEGRATION_BRANCH" >/dev/null 2>&1 || true
  else
    git checkout -b "$INTEGRATION_BRANCH" "origin/$INTEGRATION_BRANCH"
  fi

  git merge --no-ff "$_branch" -m "merge($_item): integrate $_branch into $INTEGRATION_BRANCH"
  python3 .autopilot/check.py
  git push origin "$INTEGRATION_BRANCH"
}

verify_item() {
  _item="$1"
  _branch="$2"
  _head="${3:-}"

  _local_head=$(git rev-parse "$INTEGRATION_BRANCH")
  _remote_head=$(git ls-remote origin "refs/heads/$INTEGRATION_BRANCH" | awk '{print $1}')
  [ -n "$_remote_head" ] && [ "$_local_head" = "$_remote_head" ] || return 1
  git merge-base --is-ancestor "$_branch" "$INTEGRATION_BRANCH" || return 1
  python3 .autopilot/check.py || return 1

  # Bootstrap pause checkpoints: mark item delivered and pause cleanly so the
  # updated skill/runner from release/v2.0 is promoted before the next item runs.
  case "$_item" in
    021*|022*)
      if command -v fetch_origin >/dev/null 2>&1 && command -v run_deliver >/dev/null 2>&1; then
        fetch_origin || return 1
        run_deliver --mark-delivered "$_item" "$_head" || return 1
        if [ "${_item#021}" != "$_item" ]; then
          _next_step="Update installed /skill to release/v2.0, run '/sdd-lite init' on $INTEGRATION_BRANCH to migrate .specs/ -> .sdd-lite/, commit & push, then resume '/sdd-lite autopilot'."
        else
          _next_step="Update installed /skill to release/v2.0 so the generic CLI + routing graph runner takes over, then resume '/sdd-lite autopilot'."
        fi
        if command -v log >/dev/null 2>&1; then
          log "DELIVERED_AND_VERIFIED $_item ($_branch)"
          log "BOOTSTRAP_PAUSE after $_item: $_next_step"
        else
          printf '%s\n' "BOOTSTRAP_PAUSE after $_item: $_next_step"
        fi
        exit 0
      fi
      ;;
  esac
}

on_failure() {
  _item="$1"
  _branch="$2"
  _stage="${3:-unknown}"
  _reason="${4:-failed}"
  printf '%s\n' "Delivery failed for $_item ($_branch) at $_stage: $_reason. Leaving $INTEGRATION_BRANCH at last verified commit without touching $BASE_BRANCH." >&2
}
