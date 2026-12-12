st=$(claude auth status 2>/dev/null); echo "4 login: $(echo "$st" | jq -c '{loggedIn,authMethod,apiProvider,subscriptionType,loginExpiresAt}')"
[ "$(echo "$st" | jq -r .authMethod)" = "claude.ai" ] && [ -z "$ANTHROPIC_API_KEY" ] || { echo "STOP: not a subscription login"; exit 1; }
sum='{is_error,result:(.result|tostring|.[0:200]),seconds:(.duration_ms/1000),turns:.num_turns,in:.usage.input_tokens,cache_write:.usage.cache_creation_input_tokens,cache_read:.usage.cache_read_input_tokens,out:.usage.output_tokens,denials:(.permission_denials|length)}'
cd /workspace/repo
echo "5 answers: $(timeout 120 claude -p 'Reply with exactly OK' --model sonnet --output-format json </dev/null | jq -c "$sum")"
[ "$1" = short ] && exit 0
git switch -qC probe-claude origin/main; git config user.name probe; git config user.email probe@example.invalid
cp /source/.autopilot/check.py /tmp/check.py; mkdir -p .autopilot; cp /tmp/check.py .autopilot/check.py
echo "6 acts alone: $(timeout 300 claude -p 'Create probe.txt containing the single line hello. Run python3 .autopilot/check.py. If it exits 0, commit only probe.txt with message "test: probe". Do not push. Reply with the check output.' --model sonnet --permission-mode bypassPermissions --output-format json </dev/null | jq -c "$sum")"
echo "  verified by script: content=$(cat probe.txt) commit=$(git log -1 --format=%s) files=$(git show --name-only --format= HEAD | tr '\n' ' ')"
git switch -q --detach origin/main; git branch -qD probe-claude; rm -rf .autopilot
