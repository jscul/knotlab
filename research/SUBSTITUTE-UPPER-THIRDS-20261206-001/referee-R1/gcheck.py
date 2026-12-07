"""Claim 1/3 side check: at the two terminal snapshots, how many held pairs accept a fresh name
(G), by the referee's own exact gate (sim.Gate, triples with the fresh name checked by SAT where
the model pool does not cover them). The author reports G = P = 118 and 344."""
import json
from math import comb

import numpy as np

import nae
from nae import stage
from sim import Gate, TRI, tindex, held_pairs

base47, tape47, base139, tape139 = nae.lowers()
out = {}
for n, base, tape, age in ((47, base47, tape47, 10), (139, base139, tape139, 22)):
    knots = stage(base, tape[:age - 1])
    g = Gate(knots, 3)
    pairs = sorted(held_pairs(g.knots))
    passing = 0
    refused = []
    for (a, b) in pairs:
        f = g.n
        g.act += 1
        act = g.act
        g.s.add_clause([a + 1, b + 1, f + 1, -act])
        g.s.add_clause([-(a + 1), -(b + 1), -(f + 1), -act])
        same = ~(g.B[a] ^ g.B[b])
        rnd = np.array([g.rng.getrandbits(64) for _ in range(g.B.shape[1])], dtype=np.uint64)
        g.B[f] = (same & ~g.B[a]) | (~same & rnd)
        g.n += 1
        lo, hi = comb(f, 3), comb(f + 1, 3)
        tri = TRI[lo:hi]
        reqw = np.zeros(hi - lo, dtype=bool)
        reqw[tindex((a, b, f)) - lo] = True
        miss = g.uncovered(tri, reqw, g.valid)
        ok, models, wit = g.resolve(tri, miss, [act])
        g.n -= 1
        g.B[f] = 0
        g.s.add_clause([-act])
        if ok:
            passing += 1
        else:
            refused.append([a, b, wit])
    out[f'{n}/{age}'] = {'names': g.n, 'held_pairs_P': len(pairs), 'fresh_admitting_G': passing, 'refused': refused}
    print(n, age, out[f'{n}/{age}'], flush=True)
(nae.HERE / 'gcheck.json').write_text(json.dumps(out, indent=1, default=str) + '\n')
