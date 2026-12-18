"""Does the labeled table difference of the depth-5 example reach growth?  Grow A and B by the same named knot pairs
(two more payments) under W, and compare the legal knot pairs and the chance data (partners per name, n) at every step."""
import sys, os, itertools
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from eng import St, SEED, legal, wmask, wset

A = [(0, 0), (0, 0), (0, 0), (0, 1), (0, 2)]
B = [(0, 0), (0, 0), (0, 0), (0, 2), (0, 1)]


def st_of(pairs):
    s = SEED
    for a, b in pairs:
        s = s.pay(a, b)
    return s


def pay_count(Mallow, l, a, b, W):
    """allowed table after paying one name of a and one of b (count level, incremental)."""
    R = len(l)
    nl = list(l); nl[a] -= 1; nl[b] -= 1
    out = np.zeros(tuple(x + 1 for x in nl) + (7,), dtype=bool)
    combos = [(s, s) for s in range(3)] if a == b else [(p, q) for p in (0, 1) for q in (0, 1)]
    for p, q in combos:
        sl = [slice(None)] * R
        if a == b:
            s = p; sl[a] = slice(s, s + l[a] - 1)
        else:
            s = p + q; sl[a] = slice(p, p + l[a]); sl[b] = slice(q, q + l[b])
        k = np.array([bool(W >> (f + s) & 1) for f in range(7)])
        out |= Mallow[tuple(sl)][..., None] & k
    return out, tuple(nl) + (6,)


def reading(allowed, l):
    m = ~allowed
    lg = legal(m, l)
    R = len(l)
    deg = tuple(sum(l[b] - (b == a) for b in range(R) if lg[a, b]) for a in range(R))
    n = sum(l[a] for a in range(R) if deg[a] > 0)
    return lg.tobytes(), deg, n, bool(m.any())


for Wl in ([0, 1, 3, 5, 7], [0, 1, 3, 5, 7, 8], [1, 3, 5, 7, 8], [0, 2, 4, 6, 7]):
    W = wmask(Wl)
    sA, sB = st_of(A), st_of(B)
    TA, TB = sA.allowed_direct(W), sB.allowed_direct(W)
    l = sA.l
    first_diff = []
    n1 = n2 = d1 = d2 = 0
    for a in range(len(l)):
        for b in range(a, len(l)):
            if l[a] < 1 or l[b] < 1 or (a == b and l[a] < 2):
                continue
            A1, l1 = pay_count(TA, l, a, b, W); B1, _ = pay_count(TB, l, a, b, W)
            n1 += 1
            if reading(A1, l1) != reading(B1, l1):
                d1 += 1; first_diff.append(((a, b), reading(A1, l1)[1:], reading(B1, l1)[1:]))
            for c in range(len(l1)):
                for d in range(c, len(l1)):
                    if l1[c] < 1 or l1[d] < 1 or (c == d and l1[c] < 2):
                        continue
                    A2, l2 = pay_count(A1, l1, c, d, W); B2, _ = pay_count(B1, l1, c, d, W)
                    n2 += 1
                    if reading(A2, l2) != reading(B2, l2):
                        d2 += 1
                        if len(first_diff) < 4:
                            first_diff.append(((a, b), (c, d), reading(A2, l2)[1:], reading(B2, l2)[1:]))
    print('W', Wl, '| one more payment: readings differ in', d1, 'of', n1, '| two more:', d2, 'of', n2)
    for x in first_diff[:4]:
        print('    ', x)
