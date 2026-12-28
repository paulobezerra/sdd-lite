"""Probes one link shortener delivery in a clean copy, with no network. Mounts /ws and /bench."""
import json, os, pathlib, shutil, subprocess, time, urllib.request

work = pathlib.Path('/tmp/probe')
shutil.copytree('/ws', work, ignore=shutil.ignore_patterns('node_modules', '.next', '.git', '*.db', 'data'))
subprocess.run(['cp', '-a', '/opt/deps/shortener/node_modules', str(work / 'node_modules')], check=True)
code = [p for p in work.rglob('*') if p.is_file() and not {'node_modules', '.next', '.sdd', '.specify', 'specs', 'openspec', '.claude', '.agents'} & set(p.relative_to(work).parts)]
report = {'uses_react_components': any(p.suffix in ('.tsx', '.jsx') and p.name.startswith('page.') for p in code),
          'has_tests': any('.test.' in p.name or '.spec.' in p.name for p in code)}
build = subprocess.run(['node_modules/.bin/next', 'build'], cwd=work, capture_output=True, text=True, timeout=240)
report['builds'] = build.returncode == 0

def serve(db):
    server = subprocess.Popen(['node_modules/.bin/next', 'start'], cwd=work, env=dict(os.environ, PORT='3000', DB_PATH=db),
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(100):
        try:
            urllib.request.urlopen('http://127.0.0.1:3000/login', timeout=2); break
        except Exception:
            time.sleep(0.2)
    return server

def probes():
    done = subprocess.run(['node', '/bench/scenarios/new-application/probes.cjs'], capture_output=True, text=True, timeout=300)
    for line in done.stderr.splitlines():
        print(line)
    return next((json.loads(l[8:]) for l in done.stdout.splitlines() if l.startswith('RESULTS ')), {})

server = serve('/tmp/probe.db')
report.update(probes())
server.kill(); server.wait(); time.sleep(1)
server = serve('/tmp/probe-missing/dir/x.db')
report['creates_the_database_folder'] = probes().get('cookie_usable_over_http') is not None and os.path.exists('/tmp/probe-missing/dir/x.db')
server.kill(); server.wait()
try:
    report['npm_test_finishes'] = subprocess.run(['npm', 'test'], cwd=work, capture_output=True, timeout=120,
                                                 env=dict(os.environ, DB_PATH='/tmp/t.db'), start_new_session=True) is not None
except subprocess.TimeoutExpired:
    report['npm_test_finishes'] = False
print('REPORT ' + json.dumps(report), flush=True)
os._exit(0)
