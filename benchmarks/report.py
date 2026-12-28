"""Prints the table of one label of runs. Usage: report.py <label>
Tokens are input, output, and cache reads added up, in millions; a stage cut at the limit counts what it logged."""
import json, statistics, subprocess, sys

from scenarios import CACHE, NAMES

OWN = ('.sdd/', '.specify/', 'specs/', 'openspec/')

def row(path):
    result = json.loads(path.read_text())
    tokens = [m['tokens'] for m in result['metrics'] if m['tokens']]
    git = lambda *a: subprocess.run(['git', '-C', str(path.parent / 'ws'), *a], capture_output=True, text=True).stdout
    dirty = [l for l in git('status', '--porcelain').splitlines() if not l[3:].startswith(OWN)]
    delivered = [f for f in git('log', '--all', '--min-parents=1', '--name-only', '--format=').splitlines()
                 if f and not f.startswith(OWN)]
    return {'flow': result['flow'], 'cli': result['cli'], 'seconds': result.get('seconds'),
            'passed': f"{sum(result['judged'].values())}/{len(result['judged'])}",
            'all': round(sum(sum(t.values()) for t in tokens) / 1e6, 2),
            'new': round(sum(t['input'] + t['output'] for t in tokens) / 1e3),
            'committed': bool(delivered) and not dirty,
            'cut': any(s['exit'] == 'cut' for s in result['stages'])}

def compare(rows, measure, other):
    """Mean of the paired ratios SDD Lite / other and its 95% interval (Student t)."""
    ratios = [rows[s, c, 'sdd-lite'][measure] / rows[s, c, other][measure]
              for s, c, f in rows if f == other and (s, c, 'sdd-lite') in rows]
    if len(ratios) < 5:
        return f'{len(ratios)} | - | too few pairs'
    quantile = {5: 2.776, 6: 2.571, 7: 2.447, 8: 2.365, 9: 2.306}[len(ratios)]
    mean, half = statistics.mean(ratios), quantile * statistics.stdev(ratios) / len(ratios) ** 0.5
    return f'{len(ratios)} | {mean:.2f} | {mean - half:.2f} to {mean + half:.2f}'

if __name__ == '__main__':
    rows = {}
    print('| Scenario | CLI | Flow | Seconds | Tests | Tokens (M) | New tokens (k) | Code committed | Cut |')
    print('|---|---|---|---|---|---|---|---|---|')
    for scenario in NAMES:
        for path in sorted((CACHE / 'runs' / scenario / sys.argv[1]).glob('*/result.json'), key=lambda p: p.parent.name[::-1]):
            r = row(path)
            rows[scenario, r['cli'], r['flow']] = r
            print(f"| {scenario} | {r['cli']} | {r['flow']} | {r['seconds']:.0f} | {r['passed']} | {r['all']} | {r['new']} | "
                  f"{'yes' if r['committed'] else 'no'} | {'yes' if r['cut'] else 'no'} |")

    delivered = {k: v for k, v in rows.items() if not (v['passed'].startswith('0/'))}
    print('\n| Pairs | SDD Lite over | Measure | n | Mean ratio | 95% interval |\n|---|---|---|---|---|---|')
    for name, chosen in (('all', rows), ('both wrote code', delivered)):
        for other in ('speckit', 'openspec'):
            for measure in ('all', 'new', 'seconds'):
                pairs = {k: v for k, v in chosen.items() if (k[0], k[1], 'sdd-lite') in chosen}
                print(f'| {name} | {other} | {measure} | {compare(pairs, measure, other)} |')
