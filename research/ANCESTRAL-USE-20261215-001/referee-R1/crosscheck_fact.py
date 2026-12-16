"""Cross-check the factored law (rfact) against the unfactored vectorized law (rlawnp) on
seeded random free-draw histories: same menus, same prices, same missing set (after
reordering groups), and every cross-factor pair illegal in the unfactored law."""
import sys, random
sys.path.insert(0, __file__.rsplit('/', 1)[0] or '.')
import rlawnp, rfact
from itertools import combinations

def same(s, t):
    groups, rows = rfact.expand(t)
    order = [s.groups.index(g) for g in groups]
    srows = {tuple(r[k] for k in order) for r in s.W.tolist()}
    return sorted(groups) == sorted(s.groups) and srows == rows

rng = random.Random(11)
n = cross = 0
for trial in range(60):
    s, t = rlawnp.seed(), rfact.seed()
    for step in range(6):
        ms, mt = rlawnp.menu(s), rfact.menu(t)
        assert ms[0] == mt[0] and ms[1] == mt[1] and ms[3] == mt[3]
        for i, j in combinations(s.names(), 2):
            ls = ms[2][(s.where(i), s.where(j))]
            assert ls == rfact.legal(t, i, j, mt)
            if t.where(i)[0] != t.where(j)[0]:
                assert not ls
                cross += 1
        names = s.names()
        elig = [x for x in names if ms[0][x] > 0]
        i = rng.choice(elig)
        part = [y for y in names if y != i and ms[2][(s.where(i), s.where(y))]]
        j = rng.choice(part)
        assert rlawnp.price(s, i, j, ms) == rfact.price(t, i, j, mt)
        s, t = rlawnp.pay(s, i, j), rfact.pay(t, i, j)
        assert same(s, t)
        n += 1
print('agreed on', n, 'payments;', cross, 'cross-factor pairs all illegal')
