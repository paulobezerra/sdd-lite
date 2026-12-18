#!/bin/sh
set -eu

unset OPENAI_API_KEY CODEX_API_KEY ANTHROPIC_API_KEY GEMINI_API_KEY GOOGLE_API_KEY

mkdir -p "$HOME/.claude/skills" "$HOME/.agents/skills"
ln -sfn /skill "$HOME/.claude/skills/sdd-lite"
ln -sfn /skill "$HOME/.agents/skills/sdd-lite"

socat TCP-LISTEN:11435,bind=127.0.0.1,reuseaddr,fork \
    UNIX-CONNECT:/workspace/project/.autopilot/.ollama/host.sock &

exec "$@"
