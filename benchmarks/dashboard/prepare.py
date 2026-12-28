"""Builds the dashboard application from the pinned public example, without history."""
import json, pathlib, shutil, subprocess, sys

REPO = 'https://github.com/vercel/next-learn.git'
COMMIT = 'bb2558441a6673ab76c89914c25018bffa27a2ba'
HERE = pathlib.Path(__file__).resolve().parent

def run(*a, **k):
    subprocess.run(a, check=True, **k)

def edit(path, old, new, count=1):
    text = path.read_text()
    assert text.count(old) >= count, (path, old)
    path.write_text(text.replace(old, new))

def prepare(dest, cache):
    clone = cache / 'next-learn'
    if not clone.exists():
        run('git', 'clone', '-q', REPO, str(clone))
    run('git', '-C', str(clone), 'checkout', '-q', COMMIT)
    shutil.rmtree(dest, ignore_errors=True)
    shutil.copytree(clone / 'dashboard/final-example', dest)
    shutil.copy(clone / 'license.md', dest / 'license.md')
    for name in ('README.md', '.env.example', 'app/seed', 'app/query'):
        target = dest / name
        shutil.rmtree(target) if target.is_dir() else target.unlink(missing_ok=True)
    shutil.copytree(HERE / 'overlay', dest, dirs_exist_ok=True)

    # run without internet and without SSL to the local database
    for path in (dest / 'auth.ts', dest / 'app/lib/actions.ts', dest / 'app/lib/data.ts'):
        edit(path, ", { ssl: 'require' }", '')
    (dest / 'app/ui/fonts.ts').write_text(
        "export const inter = { className: 'font-sans' };\nexport const lusitana = { className: 'font-serif' };\n")

    # remove what names the original project
    edit(dest / 'app/layout.tsx', "  metadataBase: new URL('https://next-learn-dashboard.vercel.sh'),\n", '')
    edit(dest / 'app/page.tsx', 'https://nextjs.org/learn/', '/')
    for path in [*dest.rglob('*.ts'), *dest.rglob('*.tsx')]:
        text = path.read_text()
        kept = '\n'.join(l for l in text.split('\n')
                         if not (l.lstrip().startswith('//') and 'http' in l))
        path.write_text(kept.replace('Acme', 'Ledger'))
    edit(dest / 'app/ui/dashboard/nav-links.tsx', "href: '/dashboard/customers', icon: UserGroupIcon },",
         "href: '/dashboard/customers', icon: UserGroupIcon },\n  { name: 'Statements', href: '/dashboard/statements', icon: DocumentDuplicateIcon },")

    package = json.loads((dest / 'package.json').read_text())
    package['name'] = 'billing-dashboard'
    package['scripts'].update({'test': 'node --test app/lib/*.test.mjs', 'seed': 'node scripts/seed.mjs', 'dev': 'next dev'})
    (dest / 'package.json').write_text(json.dumps(package, indent=2) + '\n')
    (dest / '.gitignore').write_text('node_modules/\n.next/\nnext-env.d.ts\n*.tsbuildinfo\n')

if __name__ == '__main__':
    prepare(pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]))
