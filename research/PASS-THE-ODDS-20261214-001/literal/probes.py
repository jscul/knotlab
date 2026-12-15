"""Small direct checks using complete projections onto surviving names."""
from functools import cache
from itertools import product
import json
from pathlib import Path
import sys

R = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(R / "TOUCH-THE-CHANGE-20261214-001/replay"))
from equal import BASE, STEMS
from fixed import Decisions, seed, pay, menu, status, step

F = tuple(range(27, 33))
X = tuple(range(93, 99))
Y = tuple(range(99, 105))


def fixed_word(d, node, assignment):
    @cache
    def walk(i):
        if i in (0, 1):
            return i
        x, lo, hi = d.nodes[i]
        if x in assignment:
            return walk(hi if assignment[x] else lo)
        return d.node(x, walk(lo), walk(hi))
    return walk(node)


def same(d, s, a, b):
    # Each group consists solely of unspent names of one issuer. Its
    # own permutations are automorphisms. Test every two weights.
    assert len(a) == len(b) == 6 and set(a + b) <= set(s.live)
    assert all(any(set(group) <= set(k.issued) for k in s.knots) for group in [a, b])
    def row(i, j):
        bits = {x: k < i for k, x in enumerate(a)}
        bits.update({x: k < j for k, x in enumerate(b)})
        return fixed_word(d, s.allowed, bits)
    return all(row(i, j) == row(j, i) for i, j in product(range(7), repeat=2))


def observe(d, s, before, payer, watches):
    a, m, rec = step(d, s, before, tuple(sorted(payer)))
    assert a is not None
    rec["watch"] = {str(w): (status(before, w), status(m, w)) for w in watches}
    return a, m, rec


def case(i, opening, partner):
    d = Decisions()
    s = seed(d)
    for p in BASE + STEMS[i]:
        s = pay(d, s, p)
    watches = [(6, (25, 19)[i]), (28, 37)]
    a, m, prefix = observe(d, s, menu(d, s), opening, watches)
    twin = tuple(range(75, 81)) if i == 0 else tuple(range(51, 57))
    twin_match = same(d, a, X, twin)
    if opening == (35, 41):
        assert twin_match == bool(i)
    assert same(d, a, X, F) == (not i and opening == (35, 41))
    trials = []
    for z in (93, 27, twin[0]):
        h, _, rec = observe(d, a, m, (z, partner), watches)
        if z == 93:
            rec["Y_equal_F"] = same(d, h, Y, F)
            assert rec["Y_equal_F"]
        trials.append(rec)
    return dict(history=i, initial=prefix, at_X=dict(twin=twin_match, reserve=same(d, a, X, F)),
                trials=trials)


if __name__ == "__main__":
    configurations = [((35, 41), 87), ((35, 36), 82), ((35, 41), 82)]
    if "--pilot" in sys.argv:
        configurations = configurations[:1]
    print(json.dumps([case(i, o, z) for o, z in configurations for i in range(2)], indent=2))
