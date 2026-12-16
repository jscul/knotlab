"""Independent referee: the vectorized factorization agrees with the plain one
on every factorization met in the rebuilt preparation, both arms and a part of
the closure search, and on random relations.

Usage: python -B check_finest.py
"""
import sys, json, random
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import wlaw

calls = []
orig = wlaw.finest


def spy(cells, T):
    a = orig(cells, T)
    b = wlaw.finest_slow(cells, T)
    key = lambda fs: sorted((tuple(c for c in F.cells), F.T) for F in fs)
    assert key(a) == key(b)
    calls.append(len(T))
    return a


wlaw.finest = spy
import prep70, search
s70, rows, rec = prep70.rebuild(False)
for which in 'EO':
    prep70.arm(s70, which, (0, 1, 2))
search.main(28, 3000)
rng = random.Random(5)
for r in range(300):
    k = rng.randint(2, 7)
    blocks = []
    cells = list(range(k))
    rng.shuffle(cells)
    # random product of random relations
    T = {()}
    order = []
    while cells:
        m = rng.randint(1, len(cells))
        b, cells = cells[:m], cells[m:]
        R = {tuple(rng.randint(0, 3) for _ in b) for _ in range(rng.randint(1, 20))}
        T = {t + u for t in T for u in R}
        order += b
    inv = sorted(range(k), key=lambda i: order[i])
    T = {tuple(t[inv[i]] for i in range(k)) for t in T}
    spy([(i, (i,)) for i in range(k)], T)
print(json.dumps(dict(factorizations_compared=len(calls), largest_T=max(calls),
                      vectorized_used=sum(1 for n in calls if n >= 64))))
