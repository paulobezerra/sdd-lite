"""Reviews every delivery of a label with one reviewer, blind to the framework that made it.

Usage: review.py [<label>] [--only <n> ...] [--build-only]
Each delivery becomes a repository holding the starting code plus the delivered change, uncommitted, with the
framework folders, its history, and requirement or task IDs removed. Results go to
~/.cache/sdd-lite-bench/reviews/<label>/<n>/findings.json; map.json there says which delivery is which.
"""
import argparse, json, pathlib, random, re, shutil, subprocess
from concurrent.futures import ThreadPoolExecutor

from run import FLOWS, CLIS, docker, network, network_down
from scenarios import CACHE, HERE, IMAGE, NAMES, materialize

REVIEWER = 'claude-sonnet-5-6'
DROP = {'.git', '.sdd', '.specify', 'specs', 'openspec', '.claude', '.agents', '.agent', '.codex', '.gemini',
        'node_modules', '.next', 'data', 'AGENTS.md', 'CLAUDE.md', 'GEMINI.md', 'tsconfig.tsbuildinfo', 'next-env.d.ts'}
IDS = re.compile(r'\b(?:(?:AC|FR|NFR|SC|US)-?\d+|T\d{3}(?:-\d+)?|B\d{3}-\d+|D-\d+)\b')
NAMES_OF_FLOWS = re.compile(r'sdd[- ]?lite|spec[- ]?kit|openspec', re.I)

def files(root):
    found = {}
    for path in root.rglob('*'):
        rel = path.relative_to(root)
        if path.is_file() and not DROP & set(rel.parts) and '.sqlite' not in path.name and not path.is_symlink():
            found[rel] = path
    return found

def git(repo, *args):
    return subprocess.run(['git', '-C', str(repo), '-c', 'user.name=r', '-c', 'user.email=r@local', *args],
                          check=True, capture_output=True, text=True).stdout

def build(delivery, pristine, dest):
    """Returns how many files the delivery changed."""
    shutil.rmtree(dest, ignore_errors=True)
    shutil.copytree(pristine, dest)
    git(dest, 'init', '-q'); (dest / '.git/info/exclude').write_text('node_modules\n.next\n')
    git(dest, 'add', '-A'); git(dest, 'commit', '-qm', 'start')
    before, after = files(pristine), files(delivery)
    for rel in before.keys() - after.keys():
        (dest / rel).unlink()
    for rel, path in after.items():
        data = path.read_bytes()
        if rel in before and before[rel].read_bytes() == data:
            continue
        try:
            data = NAMES_OF_FLOWS.sub('the tool', IDS.sub('REQ', data.decode())).encode()
        except UnicodeDecodeError:
            pass
        (dest / rel).parent.mkdir(parents=True, exist_ok=True)
        (dest / rel).write_bytes(data)
    return len(git(dest, 'status', '--porcelain', '--untracked-files=all').splitlines())

def review(scenario, folder):
    home = folder / 'home/.claude'
    home.mkdir(parents=True, exist_ok=True)
    (folder / 'out').mkdir(exist_ok=True)
    for name in ('.credentials.json', '.claude.json'):
        source = CACHE / 'claude-login' / name
        if source.exists():
            shutil.copy2(source, home / name)
    proxy = 'http://bench-proxy-claude:3128'
    command = ['run', '--rm', '--name', f'bench-review-{folder.name}', '-v', f'{folder}:/run/cell', '-v', f'{HERE}:/bench:ro',
               '-e', 'HOME=/run/cell/home', '-e', 'CLAUDE_CONFIG_DIR=/run/cell/home/.claude', '-e', 'IS_SANDBOX=1',
               '--network', 'bench-net-claude', '-e', f'HTTPS_PROXY={proxy}', '-e', f'HTTP_PROXY={proxy}',
               '-e', f'https_proxy={proxy}', '-e', 'NO_PROXY=127.0.0.1,localhost',
               IMAGE, 'python3', '-I', '/bench/docker/reviewer.py', scenario, REVIEWER]
    try:
        done = subprocess.run(['docker', *command], capture_output=True, text=True, timeout=900)
    except subprocess.TimeoutExpired:
        docker('rm', '-f', f'bench-review-{folder.name}', check=False)
        done = subprocess.CompletedProcess(command, 'cut', '', 'cut after 900 s')
    (folder / 'container.log').write_text(done.stdout + done.stderr)
    login = home / '.credentials.json'
    if login.exists() and login.stat().st_size:
        shutil.copy2(login, CACHE / 'claude-login/.credentials.json')
    shutil.rmtree(home, ignore_errors=True)
    path = folder / 'out/findings.json'
    try:
        found = json.loads(path.read_text())['findings']
        print(folder.name, {s: sum(f['severity'] == s for f in found) for s in ('critical', 'major', 'minor')}, flush=True)
    except (OSError, ValueError, KeyError):
        print(folder.name, 'NO FINDINGS FILE', (done.stdout + done.stderr)[-300:], flush=True)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('label', nargs='?', default='clean')
    parser.add_argument('--only', nargs='*', default=[])
    parser.add_argument('--build-only', action='store_true')
    args = parser.parse_args()
    base = CACHE / 'reviews' / args.label
    base.mkdir(parents=True, exist_ok=True)
    cells = [(s, f, c) for s in NAMES for f in FLOWS for c in CLIS]
    random.Random(14).shuffle(cells)  # fixed order that tells nothing about the framework
    mapping, todo = {}, []
    # the start each run got; runs/<scenario>/pristine is the judge's correct version, not the planted defect
    starts = {s: materialize(s, base / 'start' / s) for s in NAMES}
    for n, (scenario, flow, cli) in enumerate(cells, 1):
        key = f'{n:02}'
        delivery = CACHE / 'runs' / scenario / args.label / f'{flow}-{cli}/ws'
        folder = base / key
        done = (folder / 'out/findings.json').exists()
        changed = None if done else build(delivery, starts[scenario], folder / 'ws')
        mapping[key] = {'scenario': scenario, 'flow': flow, 'cli': cli}
        if not done and changed and (not args.only or key in args.only):
            todo.append((scenario, folder))
        elif changed == 0:
            print(key, 'nothing delivered', flush=True)
    (base / 'map.json').write_text(json.dumps(mapping, indent=1))
    if args.build_only:
        return print(len(todo), 'to review')
    try:
        network('claude')
        with ThreadPoolExecutor(3) as pool:
            list(pool.map(lambda item: review(*item), todo))
    finally:
        (base / 'proxy.log').write_text(network_down('claude'))

if __name__ == '__main__':
    main()
