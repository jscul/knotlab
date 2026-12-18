"""List the depth-5 labeled groups (same labeled living counts and W0 table) that a knot rule separates, with the
incremental engine for W0 and every knot rule; print each group's living counts and links."""
import sys, os
from collections import defaultdict
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from eng import wmask, is_knot, FULL, wset
from reach_growth import pay_count

W0 = wmask([0, 1, 3, 5, 7, 8])
RULES = [W0] + [w for w in range(1, FULL) if is_knot(w) and w != W0]
rec = {}


def visit(key, tabs, l, links):
    if len(key) == 5:
        rec[key] = (l, links, [t.tobytes() for t in tabs])
        return
    R = len(l)
    for a in range(R):
        for b in range(a, R):
            if l[a] < 1 or l[b] < 1 or (a == b and l[a] < 2):
                continue
            nt = []
            for W, T in zip(RULES, tabs):
                T2, l2 = pay_count(T, l, a, b, W)
                nt.append(T2)
            visit(key + ((a, b),), nt, l2, links + ((a, R), (b, R)))


visit((), [np.array([bool(W >> t & 1) for t in range(9)]) for W in RULES], (8,), ())
print('five-payment histories', len(rec), flush=True)
groups = defaultdict(list)
for k, (l, links, tb) in rec.items():
    groups[(l, tb[0])].append(k)
n_multi = sum(1 for g in groups.values() if len(g) > 1)
print('labeled groups with more than one history', n_multi)
sep = []
for (l, _), mem in groups.items():
    if len(mem) < 2:
        continue
    ws = [RULES[i] for i in range(1, len(RULES)) if len({rec[k][2][i] for k in mem}) > 1]
    if ws:
        sep.append((mem, ws))
print('separated groups', len(sep))
for mem, ws in sep:
    l = rec[mem[0]][0]
    print('living', l, 'dead knots', [v for v in range(len(l)) if l[v] == 0], '| rules', [wset(w) for w in ws])
    for k in mem:
        print('    ', [list(p) for p in k], 'links', rec[k][1])
