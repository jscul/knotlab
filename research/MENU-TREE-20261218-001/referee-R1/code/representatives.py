"""Scaffold check: the law's menu is constant on every knot-pair class of names (so one representative per knot suffices)."""
import sys, random, json
sys.path.insert(0, '.')
from reflib import *
seed = int(sys.argv[1]); rng = random.Random(seed)
h = law.seed(); states = classes = bad = 0
for k in range(1, 101):
    adj, deg, n, total = law.menu(h)
    by = {}
    for x in sorted(law.labels(h)):
        by.setdefault(law.issue(x), []).append(x)
    ks = sorted(by)
    for i, a in enumerate(ks):
        for b in ks[i:]:
            vals = set()
            for x in by[a]:
                for y in by[b]:
                    if x != y:
                        vals.add(bool(adj[x] >> y & 1) if x < y or True else None)
            if vals:
                classes += 1; bad += len(vals) > 1
    states += 1
    elig = sorted(v for v in deg if deg[v]); x = rng.choice(elig); y = rng.choice(sorted(law.positions(adj[x])))
    h = law.pay(h, x, y, first(k))
print(json.dumps(dict(seed=seed, states=states, knot_pair_classes=classes, nonconstant=bad)))
