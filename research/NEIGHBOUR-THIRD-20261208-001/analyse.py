"""Compare credited-closing bands under the neighbour third with the uniform-third census.
Run from the repository root: .venv/bin/python -B research/NEIGHBOUR-THIRD-20261208-001/analyse.py
"""
from collections import Counter
from pathlib import Path
import json
import random

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
UNI = ROOT / 'research/RUNNING-CLOSINGS-20261207-001/census'


def band(n):
    return 'to300' if n <= 300 else '300-600' if n <= 600 else '600-1200' if n <= 1200 else 'over'


def read(paths, lower=47):
    tapes = []
    for f in paths:
        d = json.loads(Path(f).read_text())
        c = Counter()
        for r in d['closings']:
            if r['depth'] >= 2 and r['birth'] <= 10:
                c[('built', band(r['n']))] += 1
                continue
            two = sum(v < lower for v in r['operands'])
            for k in ('all', f"orig{two}", 'new' if not r['held_before'] else 're', f"d{r['depth']}"):
                c[(k, band(r['n']))] += 1
        tapes.append((Path(f).stem, c, d))
    return tapes


def ratio(cs, k='all'):
    a = sum(c[(k, '300-600')] for c in cs); b = sum(c[(k, '600-1200')] for c in cs)
    return (a, b, round(b / a, 3) if a else None)


def boot(cs, reps=4000, seed=7):
    rng = random.Random(seed); out = []
    for _ in range(reps):
        s = [rng.choice(cs) for _ in cs]
        a, b, r = ratio(s)
        if r is not None:
            out.append(r)
    out.sort()
    return round(out[int(0.025 * len(out))], 3), round(out[int(0.975 * len(out)) - 1], 3)


def main():
    nb = read(sorted((HERE / 'census').glob('either_*.json')))
    un = read([p for p in sorted(UNI.glob('*.json')) if p.name != 'summary.json' and 'run_139' not in p.name])
    groups = {'neighbour bare': [c for n, c, _ in nb if 'bare' in n], 'neighbour after-ten': [c for n, c, _ in nb if 'after_ten' in n],
              'uniform bare': [c for n, c, _ in un if n.startswith('run_47')], 'uniform after-ten': [c for n, c, _ in un if n.startswith('after10')]}
    out = {'groups': {}}
    for g, cs in groups.items():
        row = {}
        for k in ('all', 'orig2', 'orig1', 'orig0', 'new', 're', 'd2'):
            row[k] = {'to300': sum(c[(k, 'to300')] for c in cs), **dict(zip(('300-600', '600-1200', 'ratio'), ratio(cs, k)))}
        row['bootstrap_all'] = boot(cs)
        row['tapes_below_one'] = sum(1 for c in cs if ratio([c])[2] is not None and ratio([c])[2] < 1)
        row['tapes'] = len(cs)
        out['groups'][g] = row
    # offer logs: neighbour tapes and the uniform replays
    offers = {}
    for f in sorted((HERE / 'tapes').glob('*.json')):
        d = json.loads(f.read_text())
        acc3 = Counter(); orig_pair_offers = Counter()
        for w in d['windows']:
            b = band(w['names'])
            for kind, ok_knot, ok_payer, route, accepted, cnt in w['offers']:
                if kind == 'old' and ok_payer == 2:
                    orig_pair_offers[b] += cnt
                if kind == 'old' and ok_knot == 3 and accepted:
                    acc3[b] += cnt
        offers[f.stem] = {'old_offers_on_original_pairs': dict(orig_pair_offers), 'accepted_three_original_writes': dict(acc3),
                          'final_names': d['result']['final_names']}
    out['offers'] = offers
    (HERE / 'analysis.json').write_text(json.dumps(out, indent=1) + '\n')
    for g, row in out['groups'].items():
        print(g, row['tapes'], 'all', row['all'], 'boot', row['bootstrap_all'], 'below1', row['tapes_below_one'])
        print('   orig2', row['orig2'], 'new', row['new'], 'd2', row['d2'])
    for k, v in offers.items():
        print(k, v)


if __name__ == '__main__':
    main()
