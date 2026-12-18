import sys, random, itertools
from eng import System, history_system
from brute import brute, brute_menu, brute_one_letter
from math import comb

def check(sysobj):
    avail, M = brute(sysobj.knots, sysobj.spent)
    nb = int(M.sum())
    ne = sysobj.n_missing()
    assert nb == ne, (nb, ne)
    bm = brute_menu(avail, M)
    em, ill, tot = sysobj.menu()
    cl = sysobj.classes()
    cls_of = {n: A for A, ns in cl.items() for n in ns}
    for (x, y), v in bm.items():
        A, B = sorted([cls_of[x], cls_of[y]])
        assert em[(A, B)] == v, (x, y, A, B, em[(A, B)], v)
    assert sum(not v for v in bm.values()) == ill
    assert brute_one_letter(avail, M) == sysobj.one_letter()
    return nb, ill, tot

hist = [[(1, 2), (1, 3)], [(1, 2), (2, 9)], [(1, 2), (1, 2)], [(1, 2), (3, 9)], [(1, 2), (9, 10)], [(1,2),(1,9)]]
for h in hist:
    s = history_system(h)
    print(h, len(s.avail), check(s))
# small general systems: knots with fewer places to keep brute force small
random.seed(5)
n_ok = 0
for trial in range(60):
    K = random.randint(2, 4)
    P = random.randint(3, 5)
    # random names: some shared with 2-3 holders
    knots = [[] for _ in range(K)]
    nm = 100
    spent = set()
    for v in range(K):
        while len(knots[v]) < P:
            r = random.random()
            if r < 0.3 and K >= 2:
                hs = random.sample(range(K), random.choice([2, 3]) if K >= 3 else 2)
                if all(len(knots[u]) < P for u in hs):
                    for u in hs:
                        knots[u].append(nm)
                    if random.random() < 0.7:
                        spent.add(nm)
                    nm += 1
                    continue
            knots[v].append(nm); nm += 1
    from eng import W0
    W = frozenset(random.sample(range(P + 1), random.randint(1, P)))
    s = System(knots, spent, W=W)
    avail, M = brute(knots, spent, W=W)
    assert int(M.sum()) == s.n_missing()
    bm = brute_menu(avail, M)
    em, ill, tot = s.menu()
    cl = s.classes(); cls_of = {n: A for A, ns in cl.items() for n in ns}
    for (x, y), v in bm.items():
        A, B = sorted([cls_of[x], cls_of[y]])
        assert em[(A, B)] == v
    assert brute_one_letter(avail, M) == s.one_letter()
    n_ok += 1
print('random general systems ok', n_ok)
