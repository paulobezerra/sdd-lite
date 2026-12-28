"""Checks a scenario before its matrix. Usage: preflight.py <scenario> [--call] [--cli <cli>]
Without --call no model is used. With it, each CLI answers one minimal request inside its restricted network."""
import pathlib, subprocess, sys

import run
from scenarios import IMAGE, NAMES, judge, materialize

scenario = sys.argv[1]
assert scenario in NAMES, scenario
failures = []
# --cli keeps the network checks to one CLI, so runs of the others are left alone
ONLY = sys.argv[sys.argv.index('--cli') + 1] if '--cli' in sys.argv else None

def check(name, ok, detail=''):
    print(('ok   ' if ok else 'FAIL ') + name + ('' if ok else f': {detail}'), flush=True)
    if not ok:
        failures.append(name)

versions = run.docker('run', '--rm', '--network', 'none', IMAGE, 'sh', '-c',
                      'codex --version && claude --version && agy --version && openspec --version && specify --help >/dev/null',
                      check=False)
check('image and tools answer', versions.returncode == 0, versions.stderr[-300:])

for key, (login, _, names) in run.LOGIN.items():
    check(f'{key} login file is saved', (run.CACHE / login / names[0]).exists(), 'log in again')

cells = run.main([scenario, 'preflight', '--setup-only'])
for spec, listed in cells.items():
    flow = spec.split(':')[0]
    prefix = {'sdd-lite': 'sdd-lite', 'speckit': 'speckit-', 'openspec': 'openspec'}[flow]
    names = [pathlib.Path(p).parent.name for p in listed or []]
    check(f'{spec} prepares and lists only its commands', bool(names) and all(n.startswith(prefix) for n in names), names)

# what the untouched start must fail, and nothing else
EXPECTED = {'planted-defect': {'maximum_fee_is_per_customer'},
            'improvement': {'csv_has_header_and_attachment', 'csv_numbers_match_the_page', 'csv_escapes_commas_and_quotes',
                            'csv_neutralizes_formulas', 'page_links_to_the_export'}}
work = run.CACHE / 'runs' / scenario
start = materialize(scenario, work / 'start')
report, log = judge(scenario, start, work / 'pristine')
failed = {name for name, passed in report.items() if not passed}
check('starting code is judged as expected, with no internet',
      bool(report) and failed == EXPECTED.get(scenario, set(report)), sorted(failed) or log[-400:])

for cli, hosts in run.HOSTS.items():
    if ONLY not in (None, cli):
        continue
    net = run.network(cli)
    try:
        host = next(h for h in hosts.split(',') if not h.startswith('.'))
        probe = lambda url, proxy: run.docker(
            'run', '--rm', '--network', net, IMAGE, 'curl', '-s', '-o', '/dev/null', '-m', '15',
            *(['-x', f'http://bench-proxy-{cli}:3128'] if proxy else []), url, check=False).returncode
        check(f'{cli} network reaches {host}', probe(f'https://{host}/', True) == 0, 'blocked')
        check(f'{cli} network blocks github.com', probe('https://github.com/', True) != 0, 'open')
        check(f'{cli} network has no other way out', probe('https://github.com/', False) != 0, 'open')
    finally:
        run.network_down(cli)

if '--call' in sys.argv:
    ASK = '"Reply with exactly: OK"'
    COMMANDS = {'codex': f'codex exec --json --dangerously-bypass-approvals-and-sandbox --skip-git-repo-check '
                         f'--web-search disabled -m gpt-6-luna {ASK}',
                'claude': f'claude -p {ASK} --model claude-haiku-5-5 --output-format stream-json --verbose '
                          f'--dangerously-skip-permissions --disallowedTools WebSearch,WebFetch',
                'agy': f'agy -p {ASK} --model gemini-4-hydrogen-medium --output-format stream-json '
                       f'--dangerously-skip-permissions'}
    for cli, command in COMMANDS.items():
        if ONLY not in (None, cli):
            continue
        login, sub, _ = run.LOGIN[cli]
        net, proxy = run.network(cli), f'http://bench-proxy-{cli}:3128'
        extra = ['-e', 'CLAUDE_CONFIG_DIR=/h/.claude', '-e', 'IS_SANDBOX=1'] if cli == 'claude' else []
        try:
            done = run.docker('run', '--rm', '--network', net, '-v', f'{run.CACHE / login}:/h/{sub}', '-e', 'HOME=/h',
                              '-e', f'HTTPS_PROXY={proxy}', '-e', f'https_proxy={proxy}', *extra, '-w', '/tmp', IMAGE,
                              'sh', '-c', f'timeout 120 {command} </dev/null', check=False)
        finally:
            log = run.network_down(cli)
        check(f'{cli} answers inside its network', done.returncode == 0 and 'OK' in done.stdout,
              (done.stdout + done.stderr)[-300:] + ' | proxy: ' + log[-300:])

print('READY' if not failures else f'NOT READY: {len(failures)} failure(s)')
sys.exit(bool(failures))
