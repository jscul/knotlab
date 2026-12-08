"""Referee R1, claim 2 by hand, checked on every credited part at x1 or x4 (39 credits, author's records as data):
a reading that forces a (b) at the close at x1 (x4) forces x1 (x4) to the opposite value, on the stage before the last
close. Also: under the joined reading J on the four orders, m = 1 - s is allowed exactly when x2 = x3 = s is."""
from pathlib import Path
import json, sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from rule import key
from legality import load, cut, births
from nae import sat, forced
from centre import orient
STUDY = HERE.parent
rows, eq = [], []
for f in sorted(STUDY.glob('plant_s*_n*.json')):
    d = json.loads(f.read_text())
    N = d['names']
    legal = [r for r in d['results'] if r['illegal_birth'] is None]
    if not legal:
        continue
    base = [key(k) for k in cut(load(d['seed']), N)]
    for r in legal:
        xs = tuple(r['stretch']); x0, x1, x2, x3, x4, x5 = xs
        seq = births(xs, N); before = base + seq[:7]
        m, a, b = N, N + 1, N + 2
        cr = r['credits']
        for i, x, outer, free in ((6, x1, x0, a), (7, x4, x5, b)):
            c = cr[i - 1]
            if not (c and c['credited']):
                continue
            R = orient(c, 0)
            fx = forced(N, before, R, [x, outer, free, m])
            rows.append({'file': f.name, 'stretch': xs, 'birth': i, 'x': fx[x], 'outer': fx[outer], 'free': fx[free],
                         'm': fx[m], 'lemma_holds': fx[x] == [1] and fx[free] == [0]})
        if cr[5] and cr[5]['credited'] and cr[6] and cr[6]['credited']:
            J = {**orient(cr[5], 0), **orient(cr[6], 0)}
            eq.append({'stretch': xs, 'm=1 allowed': sat(N, [(before, {**J, m: 1})]),
                       'x2=x3=0 allowed': sat(N, [(before, {**J, x2: 0, x3: 0})])})
out = {'parts': len(rows), 'lemma_holds': sum(r['lemma_holds'] for r in rows),
       'outer_forced_to_1': sum(r['outer'] == [1] for r in rows), 'm_forced': sum(len(r['m']) == 1 for r in rows),
       'equivalence_on_J': eq, 'rows': rows}
print(json.dumps({k: v for k, v in out.items() if k != 'rows'}, default=list))
(HERE / 'results/part_lemma.json').write_text(json.dumps(out, indent=1, default=list) + '\n')
