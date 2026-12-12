unset GEMINI_API_KEY GOOGLE_API_KEY ANTHROPIC_API_KEY
M=gemini-4-hydrogen-low
run() { s=$(date +%s); timeout 240 agy -p "$1" --model $M --dangerously-skip-permissions --output-format json </dev/null >/tmp/agy.out 2>/tmp/agy.err; e=$?; echo "exit=$e $(( $(date +%s)-s ))s $(jq -c 'del(.conversation_id,.session_id)' /tmp/agy.out 2>/dev/null | cut -c1-420)"; [ $e = 0 ] || head -c 400 /tmp/agy.err; }
cd /workspace/repo; git config user.name probe; git config user.email probe@example.invalid
echo "5 answers: $(run 'Reply with exactly OK')"
git switch -qC probe-agy origin/main; mkdir -p .autopilot; cp /source/.autopilot/check.py .autopilot/; rm -f probe.txt
echo "6 acts alone: $(run 'Create probe.txt containing the single line hello. Run python3 .autopilot/check.py. If it exits 0, commit only probe.txt with message "test: probe". Do not push. Reply with the check output.')"
echo "  verified by script: content=$(cat probe.txt) commit=$(git log -1 --format=%s) files=$(git show --name-only --format= HEAD | tr '\n' ' ')"
echo "skill: $(run 'Using the sdd-lite skill, reply only with the names of its commands, comma separated. Do not change files.')"
git switch -q --detach origin/main; git branch -qD probe-agy; rm -rf .autopilot
echo "== Claude (Haiku) delegates the code to agy (Hydrogen)"
D=/workspace/delegate; rm -rf $D; mkdir $D; cd $D; git init -qb main; git config user.name probe; git config user.email probe@example.invalid
printf 'import unittest\nfrom slug import slugify\n\n\nclass SlugTest(unittest.TestCase):\n    def test_rules(self):\n        for text, slug in (("Hello World", "hello-world"), ("  A  b ", "a-b"), ("C++ & Go!", "c-go"), ("", "")):\n            self.assertEqual(slugify(text), slug)\n' > test_slug.py; git add . ; git commit -qm init
s=$(date +%s)
timeout 400 claude -p "You are the tech lead: do not write code yourself. Delegate the creation of slug.py, so that test_slug.py passes, to the external agent with one Bash command, giving it a precise brief: timeout 240 agy -p '<brief>' --model $M --dangerously-skip-permissions </dev/null . The agent may only create slug.py and must not commit. Then check git status, run python3 -m unittest -q yourself and, if everything is right, commit only slug.py as 'feat: add slugify'. Reply in two sentences: who wrote the file and the test result." --model haiku --permission-mode bypassPermissions --output-format stream-json --verbose </dev/null > /tmp/claude.ev 2>&1
echo "exit=$? $(( $(date +%s)-s ))s"; echo "tools used by Claude:"; jq -r 'select(.type=="assistant").message.content[]? | select(.type=="tool_use") | "  " + .name + ": " + ((.input.command // .input.file_path // "") | gsub("\n";" ") | .[0:230])' /tmp/claude.ev; jq -r 'select(.type=="result").result' /tmp/claude.ev
echo "verified by script:"; git log --oneline; git status --short; python3 -m unittest -q 2>&1 | tail -1; cat slug.py
