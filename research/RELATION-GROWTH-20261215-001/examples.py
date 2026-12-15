"""Finite proof witnesses for first.md. Run from the repository root."""
from collections import Counter
from fractions import Fraction
from functools import lru_cache, reduce
from itertools import product, combinations
from operator import xor
import json
import sys
sys.path.insert(0, "research/WHY-EIGHT-20261215-001/checks")
from start import verdict


@lru_cache(None)
def words(n):
    return tuple(product(range(2), repeat=n))


cases = {}


def record(name, n, H, knot=True):
    result = verdict(n, sorted(H))
    assert result['is_knot'] is knot
    cases[name] = dict(arity=n, excluded=len(H), **result)


def project(H, n, J):
    seen = {tuple(w[i] for i in J) for w in words(n) if w not in H}
    return set(words(len(J))) - seen


def bonds(H, n):
    out = []
    for k in range(3, n + 1):
        for J in combinations(range(n), k):
            h = project(H, n, J)
            if h and all(tuple(x ^ (i == j) for i, x in enumerate(w)) not in h
                         for j in range(k) for w in h):
                out.append(J)
    return out


L = {w for w in words(8) if sum(w) in (2, 4, 6)}
record('eight', 8, L)
record('odd', 8, {w for w in words(8) if sum(w) % 2 == 0})


def pay(H, n, i=0, j=1):
    """Independent literal join, no use of the section criterion."""
    order = (i, j) + tuple(k for k in range(n) if k not in (i, j))
    H = {tuple(w[k] for k in order) for w in H}
    return {r + u for r in words(n-2) for u in words(6)
            if all(p + r in H or p + u in L for p in words(2))}


T = {(0, 0, 0), (1, 1, 0)}
cases3 = [T, T | {(0, 1, 1)}, T | {(0, 1, 1), (1, 0, 1)}]
out = []
for k, h in enumerate(cases3):
    record(f'input{k}', 3, h)
    out.append(pay(h, 3))
    record(f'output{k}', 7, out[-1])
assert out[0] == out[1] != out[2] and list(map(len, out)) == [32, 32, 62]
record('failed erasure', 3, T | {(0, 0, 1)}, False)
record('renamed flipped input', 3, {(z, 1-x, y) for x, y, z in cases3[1]})
A = {w for w in words(4) if w[:3] == (0, 0, 0) or w[:2]+w[3:] == (1, 1, 0)}
B = {w for w in words(4) if sum(w) % 2 == 0}
assert bonds(A, 4) == [(0, 1, 2), (0, 1, 3)] and bonds(B, 4) == [(0, 1, 2, 3)]
record('A', 4, A, False)
for J in bonds(A, 4):
    record(str(J), 3, project(A, 4, J))
record('B', 4, B)
for name, H, size in [('A', A, 32), ('B', B, 124)]:
    h = pay(H, 4)
    record(name + ' after xy', 8, h)
    assert len(h) == size

for k in (3, 4):
    h = {w for w in words(4) if any(len({w[i] for i in J}) == 1
                                    for J in list(combinations(range(4), 3))[:k])}
    assert len(h) == (8 if k == 3 else 10) and len(bonds(h, 4)) == k
    assert len({pair for J in bonds(h, 4) for pair in combinations(J, 2)}) == 6
    for J in bonds(h, 4):
        assert project(h, 4, J) == {(0, 0, 0), (1, 1, 1)}
record('not all equal', 3, {(0, 0, 0), (1, 1, 1)})


def offers(H, n):
    return {(i, j) for i, j in combinations(range(n), 2)
            if any(tuple(x ^ (k in (i, j)) for k, x in enumerate(w)) in H for w in H)}


for C, count, ans in [([1]*4+[2]*2+[3]*2, 8, Fraction(3, 7)),
                       ([1]*4+[2]*4, 12, Fraction(5, 14))]:
    H = {w for w in words(8) if not reduce(xor, (x*c for x, c in zip(w, C)))}
    name = str(Counter(C).values())
    record(name, 8, H)
    assert len(H) == 64
    pairs = list(combinations(range(8), 2))
    assert all(sum(w[i] != w[j] for w in words(8) if w not in H) == 96 for i, j in pairs)
    P = offers(H, 8)
    assert P == {(i, j) for i, j in pairs if C[i] == C[j]} and len(P) == count
    total = Fraction()
    for i, j in sorted(P):
        h = pay(H, 8, i, j)
        q = offers(h, 12)
        g = C.count(C[i])
        assert all(len([p for p in q if a in p]) == g+3 for a in range(6, 12))
        assert all(p in q for p in combinations(range(6, 12), 2))
        total += Fraction(2, 8*(g-1))*Fraction(30, 12*(g+3))
    assert total == ans
    cases[name].update(offers=count, D=str(total))

for typ, pair, expect in [('within', (2, 3), 82), ('cross', (2, 8), 83)]:
    sets = [set(range(8)), {0, 1, *range(8, 14)}, {*pair, *range(14, 20)}]
    assert len({p for row in sets for p in combinations(sorted(row), 2)}) == expect
    assert min(len(reduce(set.symmetric_difference, chosen))
               for k in (2, 3) for chosen in combinations(sets, k)) >= 12
    cases[typ] = dict(distance_seven=expect)

print(json.dumps(cases, sort_keys=True, indent=2))
