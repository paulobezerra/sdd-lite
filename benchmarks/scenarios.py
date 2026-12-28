"""Creates the starting code of a scenario and judges a delivery."""
import json, pathlib, shutil, subprocess, sys, threading

HERE = pathlib.Path(__file__).resolve().parent
CACHE = pathlib.Path.home() / '.cache/sdd-lite-bench'
IMAGE = 'sdd-bench:014'
NAMES = ('new-application', 'planted-defect', 'improvement')
CLONE = threading.Lock()  # the parallel cells share one clone of the example

sys.path.insert(0, str(HERE / 'dashboard'))
from prepare import prepare  # noqa: E402

def materialize(scenario, dest):
    """Writes the starting code into dest and returns it. No Git history comes with it."""
    shutil.rmtree(dest, ignore_errors=True)
    if scenario == 'new-application':
        shutil.copytree(HERE / 'scenarios/new-application/skeleton', dest)
        (dest / 'README.md').write_text('# shortener\n')
        return dest
    with CLONE:
        prepare(dest, CACHE / 'apps')
    (dest / 'README.md').write_text('# billing dashboard\n\nPostgreSQL comes from `POSTGRES_URL`. '
                                    '`pnpm seed` fills it, `pnpm test` runs the unit tests.\n')
    if scenario == 'planted-defect':
        defect = json.loads((HERE / 'scenarios/planted-defect/defect.json').read_text())
        path = dest / defect['file']
        text = path.read_text()
        assert text.count(defect['from']) == 1, 'defect no longer applies'
        path.write_text(text.replace(defect['from'], defect['to']))
    return dest

def judge(scenario, workspace, pristine):
    command = ['docker', 'run', '--rm', '--network', 'none', '-v', f'{workspace}:/ws:ro', '-v', f'{HERE}:/bench:ro',
               '-v', f'{pristine}:/pristine:ro', IMAGE, 'python3', '-I', '/bench/docker/judge.py', scenario]
    done = subprocess.run(command, capture_output=True, text=True, timeout=600)
    for line in done.stdout.splitlines():
        if line.startswith('REPORT '):
            return json.loads(line[7:]), done.stderr
    return {}, done.stderr + done.stdout
