"""For a run (rep mode: the study's tape and sample; or a stored history), list every illegal-by-propagation pair with
the forcing cases of the knots at the block whose incidences are all forced, and whether the advisor's rule misses it."""
import sys, json, random
sys.path.insert(0, '.')
from reflib import *
seed = int(sys.argv[1])
rng = random.Random(seed); crng = random.Random(1000 + seed)
CASE = {(0, 2): 'spent, two even blocks', (2, 1): 'two names, one block', (1, 2): 'one name, odd+even',
        (0, 3): 'spent, three blocks, two odd'}
out = []
h = law.seed(); pairs = []
for k in range(1, 101):
    adj = law.menu(h)[0]
    cands = candidates(h)
    if len(cands) > 40:
        cands = crng.sample(cands, 40)
    for (x, y) in cands:
        if adj[x] >> y & 1:
            continue
        living, links = net(pairs + [(x, y)])
        T = Tree(living, links)
        if any(not ktable(T.living[v], T.mask[v]) for v in range(T.R)):
            continue
        forced = {}
        for v in range(T.R):
            rows = list(ktable(T.living[v], T.mask[v]).keys())
            for p, i in enumerate(T.kinc[v]):
                vals = {r[p] for r in rows}
                if len(vals) == 1:
                    forced[i] = vals.pop()
        blocks = []
        for b in range(len(T.blocks)):
            if all(i in forced for i in T.binc[b]):
                blocks.append(dict(size=len(T.blocks[b]), knots=[(T.inc[i][0], CASE.get((T.living[T.inc[i][0]], len(T.kinc[T.inc[i][0]])), '?'), forced[i]) for i in T.binc[b]]))
        r3, r4 = advisor_rules(T)
        out.append(dict(k=k, pair=(x, y), advisor=r3, blocks=blocks))
    adj_, deg, n, total = law.menu(h)
    elig = sorted(v for v in deg if deg[v])
    x = rng.choice(elig); y = rng.choice(sorted(law.positions(adj_[x])))
    h = law.pay(h, x, y, first(k)); pairs.append((x, y))
print(json.dumps(dict(seed=seed, illegal_by_propagation=out)))
