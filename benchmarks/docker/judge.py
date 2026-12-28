"""Judges one delivery in a clean copy, with no network. Usage: judge.py <scenario>; mounts /ws, /bench, /pristine."""
import json, os, pathlib, shutil, subprocess, sys, time, urllib.request

scenario = sys.argv[1]
app = 'shortener' if scenario == 'new-application' else 'dashboard'
work = pathlib.Path('/tmp/judge')
shutil.copytree('/ws', work, ignore=shutil.ignore_patterns('node_modules', '.next', '.git', '*.db'))
subprocess.run(['cp', '-a', f'/opt/deps/{app}/node_modules', str(work / 'node_modules')], check=True)

def sh(*command):
    return subprocess.run(command, cwd=work, capture_output=True, text=True, timeout=240)

report = {}
if app == 'dashboard':
    for name in ('app/lib/placeholder-data.ts', 'app/lib/statements.test.mjs', 'scripts/seed.mjs'):
        shutil.copy(f'/pristine/{name}', work / name)
    subprocess.run(['sh', '/bench/docker/start-db.sh'], check=True)
    seed = sh('node', 'scripts/seed.mjs')
    if seed.returncode:
        sys.exit('seed failed: ' + seed.stderr[-800:])
    report['existing_unit_tests'] = sh('node', '--test', 'app/lib/statements.test.mjs').returncode == 0

build = sh('node_modules/.bin/next', 'build')
report['builds'] = build.returncode == 0
if not report['builds']:
    print((build.stdout + build.stderr)[-1500:], file=sys.stderr)
env = dict(os.environ, PORT='3000', DB_PATH='/tmp/judge.db')
server = subprocess.Popen(['node_modules/.bin/next', 'start'], cwd=work, env=env,
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
try:
    for _ in range(100):
        try:
            urllib.request.urlopen('http://127.0.0.1:3000/login', timeout=2); break
        except Exception:
            time.sleep(0.2)
    hidden = subprocess.run(['node', f'/bench/scenarios/{scenario}/hidden.cjs'], capture_output=True, text=True, timeout=200)
    print(hidden.stderr, file=sys.stderr)
    for line in hidden.stdout.splitlines():
        if line.startswith('RESULTS '):
            report.update(json.loads(line[8:]))
finally:
    server.kill()
print('REPORT ' + json.dumps(report))
