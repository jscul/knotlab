"""Post-run control (the frozen control base failed the incidence test on two pairs, so its copies were refused and it read
nothing): three names that are not a knot, each tied to r, the four names free (all 16 words), and every (vi, r) passing the
incidence test, on law A seed 0 at 300 births. Expected: the six far names miss nothing. Run from the repository root:
  .venv/bin/python -B research/LIFT-KNOT-20261209-001/control2.py
"""
from itertools import combinations, product
from pathlib import Path
import gzip
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lift as L   # noqa: E402
from pysat.solvers import Cadical195   # noqa: E402

h = json.loads(gzip.decompress((L.ROOT / 'research/ONE-HISTORY-DEPTH-20261207-001/histories/A_s0_b3000.json.gz').read_bytes()))
kn = [tuple(sorted(k)) for k in h['start']] + [tuple(sorted(k)) for k in h['accepted']][:300]
have = set(kn)
nb = {}
for k in kn:
    for v in k:
        nb.setdefault(v, set()).update(u for u in k if u != v)
s = Cadical195()
for k in kn:
    s.add_clause([v + 1 for v in k]); s.add_clause([-(v + 1) for v in k])
found = None
for r in sorted(nb):
    for T in combinations(sorted(nb[r]), 3):
        if T in have or not all(L.incidence_ok(kn, v, r) for v in T):
            continue
        S = list(T) + [r]
        if all(s.solve(assumptions=[(v + 1) if b else -(v + 1) for v, b in zip(S, w)]) for w in product((0, 1), repeat=4)):
            found = (list(T), r); break
    if found:
        break
s.delete()
res = {'control_triple': found[0], 'r': found[1], 'runs': []}
for name in ('even12_21', 'even12_20', 'even13_n13_0'):
    for e in ([0, 3], [1, 2]):
        rr = L.run(kn, found[0], found[1], name, e, 'seen')
        res['runs'].append({k: rr.get(k) for k in ('stage', 'entrance', 'grown', 'faithful', 'missing', 'five_name_parts_missing')})
(HERE / 'control2.json').write_text(json.dumps(res, indent=1) + '\n')
print(json.dumps(res, indent=1))
