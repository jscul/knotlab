"""How often is a 'two bipartite pair lists' stage faithful? Names 0 and 1; the other names split A | B; knots (0,a,b) for
a random set E of A-B pairs and (1,a,b) for a random set F of A-B pairs (each pair in with chance p). Every name must be
used. Reports the faithful share by split size, and log2 of the implied count of such faithful stages in R_01."""
from itertools import combinations
from math import comb, log2
import random, sys, json
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import rgate
rng = random.Random(7)
out = {}
for n in (8, 10, 12, 15, 18):
    rest = list(range(2, n))
    for sa in range(1, (n - 2) // 2 + 1):
        ok = tot = 0
        for trial in range(400):
            A = rest[:sa]; B = rest[sa:]
            K = []
            for y in (0, 1):
                K += [(y, a, b) for a in A for b in B if rng.random() < 0.5]
            if len({v for k in K for v in k}) < n:
                continue
            tot += 1
            ok += rgate.faithful(sorted(K), n)
        share = ok / tot if tot else None
        est = (log2(comb(n - 2, sa)) + 2 * sa * (n - 2 - sa) + log2(share)) if share else None
        out[f'{n}:{sa}'] = {'tested': tot, 'faithful': ok, 'log2_count_in_R01_approx': est}
        print(n, sa, tot, ok, None if est is None else round(est, 1), flush=True)
json.dump(out, open(__file__.rsplit('/', 1)[0] + '/two_bipartite.json', 'w'), indent=1)
