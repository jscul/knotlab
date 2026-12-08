"""Exact search: is there a faithful not-all-equal stage on n names (every unwritten three-name set free, every written one
exactly not-all-equal) whose projection on S = {0,1,2,3} is a given set of allowed words, with no knot inside S?

Encoding: one variable k_T per three-name set T (written or not). For every T and every word w on T with first bit 0 (the
complement follows by the global flip), a witness state x^{T,w} (n variables) with x_T = w that satisfies every written knot;
for the all-equal word on T the witness is required only when T is unwritten. For every word e on S that must be missing,
every state x with x_S = e violates some written knot: a clause over the k_U with x_U all equal. For every allowed word on S
(first bit 0), a witness. Unused names are free names.
"""
from itertools import combinations, product
import sys
import time

from pysat.solvers import Cadical195
from pysat.formula import IDPool


def build(n, allowed_S, S=(0, 1, 2, 3)):
    pool = IDPool()
    T = list(combinations(range(n), 3))
    k = {t: pool.id(('k', t)) for t in T}
    cls = []
    inside = [t for t in T if set(t) <= set(S)]
    for t in inside:
        cls.append([-k[t]])

    def witness(tag, fixed, guard=None):
        x = {v: pool.id(('x', tag, v)) for v in range(n)}
        g = [] if guard is None else [guard]
        for v, b in fixed.items():
            cls.append(g + [x[v] if b else -x[v]])
        for u in T:
            cls.append(g + [-k[u], x[u[0]], x[u[1]], x[u[2]]])
            cls.append(g + [-k[u], -x[u[0]], -x[u[1]], -x[u[2]]])
    for t in T:
        for w in product((0, 1), repeat=3):
            if w[0] != 0:
                continue
            allequal = w == (0, 0, 0)
            witness(('t', t, w), dict(zip(t, w)), guard=(k[t] if allequal else None))
    words = [tuple(int(c) for c in a) for a in allowed_S]
    for w in words:
        if w[0] == 0:
            witness(('s', w), dict(zip(S, w)))
    others = [v for v in range(n) if v not in S]
    for e in product((0, 1), repeat=4):
        if e in words:
            continue
        for rest in product((0, 1), repeat=len(others)):
            x = dict(zip(S, e)); x.update(zip(others, rest))
            cls.append([k[u] for u in T if x[u[0]] == x[u[1]] == x[u[2]]])
    return cls, k


def solve(n, allowed_S):
    cls, k = build(n, allowed_S)
    t0 = time.time()
    with Cadical195(bootstrap_with=cls) as s:
        ok = s.solve()
        knots = None
        if ok:
            m = set(l for l in s.get_model() if l > 0)
            knots = [t for t, v in k.items() if v in m]
    return ok, knots, round(time.time() - t0, 2), len(cls)


if __name__ == '__main__':
    n = int(sys.argv[1]); which = sys.argv[2]
    ODD = [''.join(map(str, w)) for w in product((0, 1), repeat=4) if sum(w) % 2 == 1]
    B394 = [''.join(map(str, w)) for w in product((0, 1), repeat=4) if ''.join(map(str, w)) not in ('0000', '1111', '0011', '1100')]
    print(n, which, solve(n, ODD if which == 'odd' else B394))
