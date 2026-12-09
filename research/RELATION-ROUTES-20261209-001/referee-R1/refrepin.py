"""Referee R1: the three relations first forced at a newborn's birth, read on old names.
At its birth a newborn n on (p, q) holds only (p, q, n), so a pin (v, n, =) reads on old names as the stage with the knot
(p, q, v) written (v a parent: the pin (p, q, !=)). For the triple's parity relative to v, find the first birth at which it
is forced on old names in that stage (bisection; monotone), and that birth's write.
Usage: refrepin.py LAW SEED F a,b,rel x,y,z"""
from itertools import product
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import refrel as RR  # noqa: E402
from pysat.solvers import Solver

law, sd, F = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
a, b, rel = (int(x) for x in sys.argv[4].split(','))
trip = [int(x) for x in sys.argv[5].split(',')]
h, start, acc = RR.regrow(law, sd)
seen = {v for k in start for v in k}; born = {}; par = {}
for i, k in enumerate(acc, 1):
    for v in k:
        if v not in seen:
            born[i] = v; seen.add(v); par[i] = [u for u in k if u != v]
n = born[F]; p, q = par[F]
v = a if b == n else b
assert rel == 0
extra = tuple(sorted({p, q, v}))
bornat = {x: i for i, x in born.items()}

def forced(m):
    names = [v] + trip + list(extra)
    if any(bornat.get(x, 0) > m for x in names):
        return False
    s = Solver(name='m22')
    for k in start + acc[:m] + ([extra] if len(extra) == 3 else []):
        s.add_clause([u + 1 for u in k]); s.add_clause([-(u + 1) for u in k])
    if len(extra) == 2:   # v is a parent: the pin (p, q, !=)
        s.add_clause([extra[0] + 1, extra[1] + 1]); s.add_clause([-(extra[0] + 1), -(extra[1] + 1)])
    vals = set()
    for bits in product((0, 1), repeat=3):
        if s.solve(assumptions=[RR.L(v, 0)] + [RR.L(x, bb) for x, bb in zip(trip, bits)]):
            vals.add(sum(bits) % 2)
    s.delete()
    return len(vals) == 1

assert forced(F - 1), 'not forced on old names at F - 1'
lo, hi = 0, F - 1
while hi - lo > 1:
    mid = (lo + hi) // 2
    if forced(mid): hi = mid
    else: lo = mid
print(dict(seed=sd, F=F, newborn=n, parents=(p, q), pin=(a, b, rel), old_name_reading=('pin (p, q, !=)' if len(extra) == 2 else f'knot {extra} written'),
           forced_at_F_minus_1=True, first_forced_on_old_names=hi, not_forced_before=not forced(hi - 1),
           write=('newborn %d' % born[hi]) if hi in born else 'old write', knot_at_that_birth=acc[hi - 1]))
