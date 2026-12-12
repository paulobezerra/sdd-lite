st=$(codex login status 2>&1); echo "4 login: $st"
case "$st" in *ChatGPT*) ;; *) echo "STOP: not a ChatGPT login"; exit 1;; esac
[ -z "$OPENAI_API_KEY$CODEX_API_KEY" ] || { echo "STOP: API key present"; exit 1; }
run() { s=$(date +%s); timeout 300 codex exec -m gpt-6-luna --dangerously-bypass-approvals-and-sandbox --json -o /tmp/last "$1" </dev/null >/tmp/ev 2>/tmp/err; e=$?; echo "exit=$e $(( $(date +%s)-s ))s answer=$(head -c 200 /tmp/last | tr '\n' ' ') usage=$(jq -c 'select(.type=="turn.completed").usage' /tmp/ev | tail -1)"; [ $e = 0 ] || { tail -3 /tmp/ev | cut -c1-400; tail -3 /tmp/err | cut -c1-300; }; }
cd /workspace/repo; rm -f /tmp/last
echo "5 answers: $(run 'Reply with exactly OK')"
[ "$1" = short ] && exit 0
git switch -qC probe-codex origin/main; git config user.name probe; git config user.email probe@example.invalid
mkdir -p .autopilot; cp /source/.autopilot/check.py .autopilot/check.py; rm -f probe.txt
echo "6 acts alone: $(run 'Create probe.txt containing the single line hello. Run python3 .autopilot/check.py. If it exits 0, commit only probe.txt with message "test: probe". Do not push. Reply with the check output.')"
echo "  verified by script: content=$(cat probe.txt) commit=$(git log -1 --format=%s) files=$(git show --name-only --format= HEAD | tr '\n' ' ')"
git switch -q --detach origin/main; git branch -qD probe-codex; rm -rf .autopilot
mkdir -p ~/.agents/skills && rm -rf ~/.agents/skills/sdd-lite && cp -r /source/skills/sdd-lite ~/.agents/skills/
echo "skill: $(run 'Using the sdd-lite skill, reply only with the names of its commands, comma separated. Do not change files.')"
