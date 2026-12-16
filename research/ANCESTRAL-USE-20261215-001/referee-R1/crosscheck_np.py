"""Cross-check the vectorized law (rlawnp) against the set version (rlaw) on seeded random
free-draw histories: same missing sets, same menus, same named prices."""
import sys, random
sys.path.insert(0, __file__.rsplit('/', 1)[0] or '.')
import rlaw, rlawnp
from itertools import combinations

def same(s, t):
    return s.groups == t.groups and set(map(tuple, t.W.tolist())) == set(s.H)

rng = random.Random(7)
n = 0
for trial in range(40):
    s, t = rlaw.seed(), rlawnp.seed()
    for step in range(5):
        ms, mt = rlaw.menu(s), rlawnp.menu(t)
        assert ms[0] == mt[0] and ms[1] == mt[1] and ms[3] == mt[3]
        assert rlaw.k2(s) and rlawnp.k2(t)
        names = s.names()
        # also check every pair's legality against nonemptiness of the payment
        if step < 3:
            for i, j in combinations(names, 2):
                lg = ms[2][(s.where(i), s.where(j))]
                assert lg == (not rlawnp.pay(t, i, j).empty)
        elig = [x for x in names if ms[0][x] > 0]
        i = rng.choice(elig)
        part = [y for y in names if y != i and ms[2][(s.where(i), s.where(y))]]
        j = rng.choice(part)
        assert rlaw.price(s, i, j, ms) == rlawnp.price(t, i, j, mt)
        s, t = rlaw.pay(s, i, j), rlawnp.pay(t, i, j)
        assert same(s, t)
        n += 1
print('agreed on', n, 'payments')
