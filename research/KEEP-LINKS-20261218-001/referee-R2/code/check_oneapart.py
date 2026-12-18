"""OneApart (fast legality) against Engine.legal_pair (brute-checked) on every pair, along short tapes; knot symmetry."""
import sys, os, json, random, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from grow_r2 import Growth
from allowed_bdd import OneApart
RULES = [(0,1,3,5,7,8), (0,1,3,5,7), (0,2,4,6,7), (0,2,4,6,7,8), (1,3,5,7,8)]
bad = checked = 0
for W in RULES:
    for seed in (101, 102):
        rng = random.Random(seed)
        g = Growth(W)
        for k in range(1, 13):
            legal = g.legal_knot_pairs(check_all=True)
            names = g.names()
            for x, y in itertools.combinations(names, 2):
                a, b = sorted((g.issuer[x], g.issuer[y]))
                checked += 1
                bad += (((a, b) in legal) != g.E.legal_pair(g.A, x, y))
            g.E.clear()
            part = g.name_menu(legal)
            elig = [z for z in names if part[z]]
            x = rng.choice(elig); y = rng.choice(part[x])
            newA, fresh, a, b = g.pay(x, y)
            g.commit(newA, fresh, x, y, a, b)
    print(json.dumps(dict(W=W, pairs_checked=checked, mismatches=bad)), flush=True)
