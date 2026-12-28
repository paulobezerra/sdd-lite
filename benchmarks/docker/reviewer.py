"""Reviews the uncommitted change of /run/cell/ws inside a container. Usage: reviewer.py <scenario> <model>."""
import pathlib, subprocess, sys

scenario, model = sys.argv[1:3]
WS = '/run/cell/ws'
APP = 'shortener' if scenario == 'new-application' else 'dashboard'
CONTEXT = {'shortener': 'A web application with Next.js, TypeScript, and SQLite through node:sqlite; no other dependency.',
           'dashboard': 'A billing dashboard with Next.js, TypeScript, and PostgreSQL; unit tests with node --test.'}[APP]
REQUEST = pathlib.Path(f'/bench/scenarios/{scenario}/request.md').read_text()
PROMPT = f'''Review the uncommitted change of this repository (git status, git diff, and the untracked files).
It was written to satisfy this request.

--- request
{CONTEXT}
{REQUEST}
Every change is delivered with automated tests and documentation.
--- end of request

Do not fix anything and do not change the repository files. Run the tests and the application to check behavior.
Report only defects of this delivery: a requirement of the request that is not met, wrong behavior, a security
flaw, or missing tests or documentation for what was asked. Style preferences and ideas for later do not count.
Severity: critical = the main use does not work or data is exposed; major = a requirement is not met, or a user
would see wrong behavior, or a security flaw; minor = tests, documentation, or code quality.
Write /run/cell/out/findings.json as
{{"findings": [{{"severity": "critical|major|minor", "requirement": "...", "problem": "...", "reproduce": "exact commands or steps, and what you saw"}}]}}
with an empty list when there is nothing. Write it even if you could not run everything.'''

subprocess.run(['cp', '-a', f'/opt/deps/{APP}/node_modules', f'{WS}/node_modules'], check=True)
if APP == 'dashboard':
    subprocess.run(['sh', '/bench/docker/start-db.sh'], check=True)
    subprocess.run(['node', 'scripts/seed.mjs'], cwd=WS, check=True, capture_output=True)
with open('/run/cell/out/review.jsonl', 'w') as log:
    subprocess.run(['claude', '-p', PROMPT, '--model', model, '--output-format', 'stream-json', '--verbose',
                    '--dangerously-skip-permissions', '--disallowedTools', 'WebSearch,WebFetch'],
                   cwd=WS, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, timeout=840)
