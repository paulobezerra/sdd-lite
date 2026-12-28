"""Runs cells of one scenario in parallel, one container each, then judges them.

Usage: run.py <scenario> <label> [<flow>:<cli> ...] [--setup-only] [--open-network <cli>] [--variant <name>]
--variant overlays variants/<name>/ on the SDD Lite skill and runs its flow without approval and review stages.
With no cell named, the nine run. Results go to ~/.cache/sdd-lite-bench/runs/<scenario>/<label>/.
"""
import argparse, json, pathlib, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

import metrics
from scenarios import CACHE, HERE, IMAGE, NAMES, judge, materialize

SDD_LITE_COMMIT = '6d9fa11'
FLOWS, CLIS = ('sdd-lite', 'speckit', 'openspec'), ('codex', 'claude', 'agy')
HOSTS = {'codex': 'chatgpt.com,.chatgpt.com,api.openai.com,auth.openai.com',
         'claude': 'api.anthropic.com,platform.claude.com,console.anthropic.com',
         'agy': '.googleapis.com,accounts.google.com'}
LOGIN = {'codex': ('codex-login', '.codex', ['auth.json']),
         'claude': ('claude-login', '.claude', ['.credentials.json', '.claude.json']),
         'agy': ('agy-login', '.gemini', ['antigravity-cli/antigravity-oauth-token-unified',
                 'antigravity-cli/antigravity-oauth-token-unified-session', 'antigravity-cli/settings.json', 'config'])}

def docker(*args, check=True):
    return subprocess.run(['docker', *args], check=check, capture_output=True, text=True)

def network(cli):
    """An internal network whose only way out is a proxy with the CLI's allow list."""
    name = f'bench-net-{cli}'
    docker('rm', '-f', f'bench-proxy-{cli}', check=False)
    docker('network', 'rm', name, check=False)
    docker('network', 'create', '--internal', name)
    docker('run', '-d', '--name', f'bench-proxy-{cli}', '-v', f'{HERE}:/bench:ro', IMAGE,
           'python3', '-I', '-u', '/bench/docker/proxy.py', HOSTS[cli])
    docker('network', 'connect', name, f'bench-proxy-{cli}')
    return name

def network_down(cli):
    log = docker('logs', f'bench-proxy-{cli}', check=False).stdout
    docker('rm', '-f', f'bench-proxy-{cli}', check=False)
    docker('network', 'rm', f'bench-net-{cli}', check=False)
    return log

def skill(variant=None):
    if variant:
        dest = CACHE / 'skill' / variant
        shutil.rmtree(dest, ignore_errors=True)
        shutil.copytree(skill(), dest)
        shutil.copytree(HERE / 'variants' / variant, dest, dirs_exist_ok=True)
        return dest
    dest = CACHE / 'skill' / SDD_LITE_COMMIT
    if not dest.exists():
        dest.mkdir(parents=True)
        archive = subprocess.run(['git', '-C', str(HERE.parent), 'archive', SDD_LITE_COMMIT, 'skills/sdd-lite'],
                                 check=True, capture_output=True).stdout
        subprocess.run(['tar', '-x', '-C', str(dest)], input=archive, check=True)
    return dest / 'skills/sdd-lite'

def cell(scenario, base, spec, args):
    flow, cli = spec.split(':')
    folder = base / f'{flow}-{cli}'
    shutil.rmtree(folder, ignore_errors=True)
    materialize(scenario, folder / 'ws')
    home = folder / 'home'
    home.mkdir()
    login, sub, names = LOGIN[cli]
    if not args.setup_only:
        for name in names:
            source, target = CACHE / login / name, home / sub / name
            target.parent.mkdir(parents=True, exist_ok=True)
            if source.is_dir(): shutil.copytree(source, target)
            elif source.exists(): shutil.copy2(source, target)
    command = ['run', '--rm', '--name', f'bench-{scenario}-{flow}-{cli}', '-v', f'{folder}:/run/cell',
               '-v', f'{HERE}:/bench:ro', '-v', f'{args.skill}:/skill:ro', '-e', 'HOME=/run/cell/home']
    if cli == 'claude':
        command += ['-e', 'CLAUDE_CONFIG_DIR=/run/cell/home/.claude', '-e', 'IS_SANDBOX=1']
    if args.setup_only or cli in args.open_network:
        command += ['--network', 'none'] if args.setup_only else []
    else:
        proxy = f'http://bench-proxy-{cli}:3128'
        command += ['--network', f'bench-net-{cli}', '-e', f'HTTPS_PROXY={proxy}', '-e', f'HTTP_PROXY={proxy}',
                    '-e', f'https_proxy={proxy}', '-e', 'NO_PROXY=127.0.0.1,localhost']
    if args.variant:
        command += ['-e', f'BENCH_VARIANT={args.variant}']
    command += [IMAGE, 'python3', '-I', '/bench/docker/cell.py', scenario, flow, cli]
    if args.setup_only:
        command.append('--setup-only')
    try:
        done = subprocess.run(['docker', *command], capture_output=True, text=True, timeout=900)
    except subprocess.TimeoutExpired:
        docker('rm', '-f', f'bench-{scenario}-{flow}-{cli}', check=False)
        done = subprocess.CompletedProcess(command, 'cut', '', 'container cut after 900 s')
    (folder / 'container.log').write_text(done.stdout + done.stderr)
    if args.setup_only:
        listed = [json.loads(l[9:]) for l in done.stdout.splitlines() if l.startswith('COMMANDS ')]
        return spec, listed[0] if listed else None
    # keep a refreshed login usable for the next run
    first = home / sub / names[0]
    if first.exists() and first.stat().st_size and first.read_bytes() != (CACHE / login / names[0]).read_bytes():
        shutil.copy2(first, CACHE / login / names[0])
    shutil.rmtree(home / sub, ignore_errors=True)
    path = folder / 'out/record.json'
    record = json.loads(path.read_text()) if path.exists() else {'scenario': scenario, 'flow': flow, 'cli': cli,
                                                                'error': done.stderr[-600:]}
    record['metrics'] = metrics.run(folder / 'out', cli) if (folder / 'out').exists() else []
    record['judged'], log = judge(scenario, folder / 'ws', CACHE / 'runs' / scenario / 'pristine')
    record['network'] = 'open' if cli in args.open_network else 'allow list'
    (folder / 'judge.log').write_text(log)
    (folder / 'result.json').write_text(json.dumps(record, indent=1))
    passed = sum(record['judged'].values())
    print(f"{spec:18} {record.get('seconds')}s passed={passed}/{len(record['judged'])}", flush=True)
    return spec, record

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('scenario', choices=NAMES)
    parser.add_argument('label')
    parser.add_argument('cells', nargs='*')
    parser.add_argument('--setup-only', action='store_true')
    parser.add_argument('--open-network', action='append', default=[], choices=CLIS)
    parser.add_argument('--variant')
    args = parser.parse_args(argv)
    args.skill = skill(args.variant)
    cells = args.cells or [f'{f}:{c}' for f in FLOWS for c in CLIS]
    base = CACHE / 'runs' / args.scenario / args.label
    materialize('improvement' if args.scenario != 'new-application' else args.scenario,
                CACHE / 'runs' / args.scenario / 'pristine')
    used = [] if args.setup_only else sorted({c.split(':')[1] for c in cells} - set(args.open_network))
    try:
        for cli in used:
            network(cli)
        with ThreadPoolExecutor(9) as pool:
            return dict(pool.map(lambda spec: cell(args.scenario, base, spec, args), cells))
    finally:
        for cli in used:
            (base / f'proxy-{cli}.log').write_text(network_down(cli))

if __name__ == '__main__':
    main()
