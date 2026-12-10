"""Referee: delete the knots on each block of 10 consecutive names (0-9, 10-19, ..., 90-99), and as many knots drawn at
random from that block's knots as the first block's count; bits names 100-115 keep at N names. Cross-check one count
with a second enumeration (CaDiCaL with blocking clauses)."""
import sys, random, json
from math import log2
from pysat.solvers import Solver
sys.path.insert(0, 'research/LEVEL-LOCAL-20261210-001/referee-R1')
import rr
tag, N = sys.argv[1], int(sys.argv[2])
W = list(range(100, 116)); Ws = set(W)
start, acc = rr.load(tag)
kn, _ = rr.stage(start, acc, N)
full = rr.bits(kn, W)
rng = random.Random(5)
base = None
rows = []
for g0 in range(0, 100, 10):
    G = set(range(g0, g0 + 10))
    on = [i for i, k in enumerate(kn) if any(v in G for v in k)]
    if base is None:
        base = len(on)
    keep = [k for i, k in enumerate(kn) if i not in set(on)]
    b_all = rr.bits(keep, W)
    sub = set(rng.sample(on, min(base, len(on))))
    b_sub = rr.bits([k for i, k in enumerate(kn) if i not in sub], W)
    own = sum(1 for i in on if any(v in Ws for v in kn[i]))
    rows.append((g0, len(on), own, round(b_all / full, 3), round(b_sub / full, 3)))
    print(tag, N, f'names {g0}-{g0+9}: knots {len(on)} (on the set {own}) -> kept {b_all/full:.3f}; {min(base, len(on))} of them at random -> kept {b_sub/full:.3f}', flush=True)
# cross-check the names 10-19 deletion by blocking enumeration with CaDiCaL
G = set(range(10, 20)); keep = [k for k in kn if not any(v in G for v in k)]
s = Solver(name='cadical153')
for k in keep:
    s.add_clause([v + 1 for v in k]); s.add_clause([-(v + 1) for v in k])
for v in W:
    s.add_clause([v + 1, -(v + 1)])
n = 0
while s.solve():
    m = s.get_model(); n += 1
    s.add_clause([-(v + 1) if m[v] > 0 else (v + 1) for v in W])
print('cross-check, names 10-19 deleted: words by blocking', n, 'bits', 16 - log2(n))
