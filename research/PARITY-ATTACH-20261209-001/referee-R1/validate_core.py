"""Referee R1: controls for ref_core (SAT tools against full enumeration; the archived reader against mine)."""
import json, random, sys
from itertools import combinations
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[2] / 'experiments/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births'))
import growth
from ref_core import Small, Big
rng = random.Random(5)
agree_f = agree_x = tot = nfaith = nforced = 0
for trial in range(600):
    n = rng.randint(5, 10)
    T = list(combinations(range(n), 3))
    K = rng.sample(T, rng.randint(2, min(len(T), 3 * n)))
    if len({v for k in K for v in k}) != n:
        continue
    sm = Small(n); A = sm.allowed(K)
    if not A.any():
        continue
    tot += 1
    f_small = sm.faithful_mask(A, K)
    bg = Big(K, seed=trial); f_big = bg.faithful(m=16)[0]; x_big = bg.forced_xors(); bg.close()
    x_small = sm.forced_xors(A)
    f_arch = growth.faithful(K)
    agree_f += (f_small == f_big == f_arch); nfaith += f_small
    agree_x += (sorted(map(tuple, x_big)) == sorted(map(tuple, x_small))); nforced += bool(x_small)
print('random stages', tot, 'faithful (enumeration = mine by SAT = archived reader):', agree_f, '| faithful ones', nfaith)
print('forced spaces equal (SAT hull = enumeration):', agree_x, '| stages with a forced xor', nforced)
# the stall stage
bg = Big([(0,1,2),(0,1,3),(0,2,3),(1,2,3)]); print('stall stage forced', bg.forced_xors(), 'faithful', bg.faithful()[0]); bg.close()
