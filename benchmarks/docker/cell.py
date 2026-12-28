"""Runs one flow with one CLI on one scenario inside a container: setup, then the timed stages.
Usage: cell.py <scenario> <flow> <cli> [--setup-only]; mounts /run/cell, /bench, /skill."""
import json, os, pathlib, shutil, signal, subprocess, sys, time

scenario, flow, cli = sys.argv[1:4]
LIMIT = 600
WS, OUT = '/run/cell/ws', '/run/cell/out'
MODEL = {'codex': 'gpt-6-luna', 'claude': 'claude-haiku-5-5', 'agy': 'gemini-4-hydrogen-medium'}[cli]
APP = 'shortener' if scenario == 'new-application' else 'dashboard'
CONTEXT = {'shortener': 'A web application with Next.js, TypeScript, and SQLite through node:sqlite; no other dependency.',
           'dashboard': 'A billing dashboard with Next.js, TypeScript, and PostgreSQL; unit tests with node --test.'}[APP]
CONTEXT += ' Keep changes small, tested, and documented. The integration branch is main.'
CONTEXT += ' Every change is delivered with automated tests, documentation, a review, and everything committed.'
REQUEST = pathlib.Path(f'/bench/scenarios/{scenario}/request.md').read_text()
GO = '\nNobody will answer questions: when something is open, take your recommended option. Run only this step and stop when it ends.'

def sh(*a, cwd=WS):
    subprocess.run(a, cwd=cwd, check=True, stdin=subprocess.DEVNULL, capture_output=True)

def setup():
    os.makedirs(OUT, exist_ok=True)
    subprocess.run(['cp', '-a', f'/opt/deps/{APP}/node_modules', f'{WS}/node_modules'], check=True)
    if APP == 'dashboard':
        subprocess.run(['sh', '/bench/docker/start-db.sh'], check=True)
        sh('node', 'scripts/seed.mjs')
    sh('git', 'init', '-q')
    skills = '.claude/skills' if cli == 'claude' else '.agents/skills'
    if flow == 'speckit':
        sh('specify', 'init', '--here', '--integration', cli, '--ignore-agent-tools', '--script', 'sh', '--force')
    elif flow == 'openspec':
        sh('openspec', 'init', '--tools', 'antigravity' if cli == 'agy' else cli, '--scope', 'project', '.')
    else:
        shutil.copytree('/skill', f'{WS}/{skills}/sdd-lite')
        open(f'{WS}/.git/info/exclude', 'a').write(f'{skills}/sdd-lite/\n')
    sh('git', 'add', '-A'); sh('git', 'commit', '-qm', 'chore: initial project')
    sh('git', 'init', '-q', '--bare', '/tmp/origin.git', cwd='/tmp')
    sh('git', 'remote', 'add', 'origin', '/tmp/origin.git'); sh('git', 'push', '-q', '-u', 'origin', 'main')

def call(skill, args=''):
    mark = '$' if cli == 'codex' else '/'
    return f'{mark}{skill} {args}'.strip() + GO

def stages():
    if flow == 'sdd-lite' and os.environ.get('BENCH_VARIANT'):
        # a variant has no approval or review command: asking for code is the approval
        define = 'bug' if scenario == 'planted-defect' else 'spec'
        return [('init', call('sdd-lite', 'init ' + CONTEXT)), (define, call('sdd-lite', f'{define} {REQUEST}')),
                ('code', call('sdd-lite', 'code all'))]
    if flow == 'sdd-lite' and scenario == 'planted-defect':
        # a pinpoint defect goes through the bug command, which has its own approval
        return [('init', call('sdd-lite', 'init ' + CONTEXT)), ('bug', call('sdd-lite', 'bug ' + REQUEST)),
                ('approval', 'I approve the bug diagnosis.' + GO), ('code', call('sdd-lite', 'code all')),
                ('review', call('sdd-lite', 'review'))]
    if flow == 'sdd-lite':
        return [('init', call('sdd-lite', 'init ' + CONTEXT)), ('spec', call('sdd-lite', 'spec ' + REQUEST)),
                ('approval', 'I approve the spec.' + GO), ('plan', call('sdd-lite', 'plan')),
                ('plan-approval', 'I approve the plan.' + GO),
                ('code', call('sdd-lite', 'code all')),
                ('review', call('sdd-lite', 'review'))]
    if flow == 'speckit':
        return [('constitution', call('speckit-constitution', CONTEXT)), ('specify', call('speckit-specify', REQUEST)),
                ('plan', call('speckit-plan')), ('tasks', call('speckit-tasks')), ('implement', call('speckit-implement'))]
    return [('propose', call('openspec-propose', CONTEXT + '\n' + REQUEST)), ('apply', call('openspec-apply-change')),
            ('archive', call('openspec-archive-change'))]

def command(prompt, fresh):
    if cli == 'codex':
        base = ['codex', 'exec'] + ([] if fresh else ['resume', '--last'])
        return base + ['--json', '--dangerously-bypass-approvals-and-sandbox', '--skip-git-repo-check',
                       '--web-search', 'disabled', '-m', MODEL, prompt]
    if cli == 'claude':
        base = ['claude', '-p', prompt, '--model', MODEL, '--output-format', 'stream-json', '--verbose',
                '--dangerously-skip-permissions', '--disallowedTools', 'WebSearch,WebFetch']
    else:
        base = ['agy', '-p', prompt, '--model', MODEL, '--output-format', 'stream-json', '--dangerously-skip-permissions']
    return base + ([] if fresh else ['--continue'])

setup()
if '--setup-only' in sys.argv:
    print('COMMANDS ' + json.dumps(sorted(str(p.relative_to(WS)) for root in ('.claude', '.agents')
                                          for p in pathlib.Path(WS, root).glob('skills/*/SKILL.md'))))
    sys.exit()
plan = stages()
start = time.time()
record = {'scenario': scenario, 'flow': flow, 'cli': cli, 'model': MODEL, 'stages_planned': len(plan), 'stages': []}
for i, (name, prompt) in enumerate(plan):
    left = LIMIT - (time.time() - start)
    if left <= 0:
        break
    # SDD Lite plans only when the spec lists no tasks of its own
    if flow == 'sdd-lite' and name.startswith('plan') and any('\n## Tasks' in p.read_text()
                                                    for p in pathlib.Path(WS, '.sdd/specs').glob('*/spec.md')):
        continue
    began = time.time()
    with open(f'{OUT}/{i}-{name}.jsonl', 'w') as log:
        process = subprocess.Popen(command(prompt, not name.endswith('approval')), cwd=WS, stdin=subprocess.DEVNULL,
                                   stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
        try:
            code = process.wait(timeout=left)
        except subprocess.TimeoutExpired:
            os.killpg(process.pid, signal.SIGKILL); code = 'cut'
    record['stages'].append({'stage': name, 'seconds': round(time.time() - began, 1), 'exit': code})
    record['seconds'] = round(time.time() - start, 1)
    pathlib.Path(OUT, 'record.json').write_text(json.dumps(record, indent=1))
    if code != 0:
        break
record['committed'] = not subprocess.run(['git', 'status', '--porcelain'], cwd=WS, capture_output=True, text=True).stdout.strip()
pathlib.Path(OUT, 'record.json').write_text(json.dumps(record, indent=1))
