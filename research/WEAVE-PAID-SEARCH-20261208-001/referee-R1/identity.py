"""Referee R1, claim 7: states = 2 x (choices of one agreeing pair per knot, a pair held by two knots agreeing for both
or for neither), tested by exact counting (variable elimination, Python integers) on A454 stages above 18 names, and on
one stage that is not simply connected (a ring of knots, not reachable under A454) where it must fail.
Run from the repository root:
  prlimit --as=8589934592 .venv/bin/python -B research/WEAVE-PAID-SEARCH-20261208-001/referee-R1/identity.py
"""
from itertools import product
from pathlib import Path
import json
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from ref_lib import load_base, pairs_of  # noqa: E402


def eliminate(factors, domains):
    """Sum over every variable of the product of factors; factors are (vars tuple, object ndarray)."""
    factors = list(factors)
    remaining = set(domains)
    while remaining:
        # min-degree variable
        nb = {v: set() for v in remaining}
        for vs, _ in factors:
            for v in vs:
                if v in nb:
                    nb[v].update(w for w in vs if w != v)
        v = min(remaining, key=lambda x: (len(nb[x]), str(x)))
        remaining.discard(v)
        touch = [f for f in factors if v in f[0]]
        rest = [f for f in factors if v not in f[0]]
        scope = sorted({w for vs, _ in touch for w in vs}, key=str)
        shape = [domains[w] for w in scope]
        acc = np.ones(shape, dtype=object)
        for vs, arr in touch:
            # align arr to scope
            perm = [vs.index(w) for w in scope if w in vs]
            a = np.transpose(arr, perm)
            idx = tuple(slice(None) if w in vs else np.newaxis for w in scope)
            acc = acc * a[idx]
        out = acc.sum(axis=scope.index(v))
        new_scope = tuple(w for w in scope if w != v)
        if not new_scope:
            out = np.array(out, dtype=object)
        rest.append((new_scope, out))
        factors = rest
    total = 1
    for vs, arr in factors:
        total *= arr.item() if hasattr(arr, 'item') else arr
    return total


def nae_count(knots):
    names = sorted({v for k in knots for v in k})
    dom = {v: 2 for v in names}
    f = np.ones((2, 2, 2), dtype=object)
    f[0, 0, 0] = 0
    f[1, 1, 1] = 0
    return eliminate([(tuple(k), f.copy()) for k in knots], dom)


def choice_count(knots):
    holders = {}
    for i, k in enumerate(knots):
        for j, p in enumerate(pairs_of(k)):
            holders.setdefault(p, []).append((i, j))
    assert all(len(h) <= 2 for h in holders.values())
    dom = {('k', i): 3 for i in range(len(knots))}
    factors = [((('k', i),), np.ones(3, dtype=object)) for i in range(len(knots))]
    for p, h in holders.items():
        if len(h) == 2:
            (i1, j1), (i2, j2) = h
            f = np.zeros((3, 3), dtype=object)
            for a, b in product(range(3), range(3)):
                f[a, b] = 1 if (a == j1) == (b == j2) else 0
            factors.append(((('k', i1), ('k', i2)), f))
    return eliminate(factors, dom)


def brute_nae(knots):
    names = sorted({v for k in knots for v in k})
    pos = {v: i for i, v in enumerate(names)}
    idx = np.arange(1 << len(names), dtype=np.int64)
    ok = np.ones(1 << len(names), dtype=bool)
    for k in knots:
        a, b, c = (((idx >> pos[v]) & 1) for v in k)
        ok &= ~((a == b) & (b == c))
    return int(ok.sum())


def euler(knots):
    names = {v for k in knots for v in k}
    pairs = {p for k in knots for p in pairs_of(k)}
    return len(names) - len(pairs) + len(knots)


def main():
    rows = []
    # sanity of the counter on a small stage against brute force
    small = load_base(3, 16)
    assert nae_count(small) == brute_nae(small), 'counter check'
    rows.append({'stage': 'sample 3 at 16 names (counter vs brute force)', 'names': 16, 'states': nae_count(small),
                 'brute': brute_nae(small)})
    for seed, names in ((0, 20), (0, 24), (1, 30), (2, 36), (0, 40), (5, 48), (0, 60), (1, 60), (7, 80), (9, 100)):
        st = load_base(seed, names)
        s, c = nae_count(st), choice_count(st)
        rows.append({'stage': f'sample {seed} at {names} names', 'names': names, 'knots': len(st), 'euler': euler(st),
                     'states': s, 'choices': c, 'holds': s == 2 * c})
    # base + one of the 32 rows' continuation and close (65 names)
    D = HERE.parent
    r = [x for x in json.loads((D / 'separate2.json').read_text())['rows'] if x.get('passes_de')][0]
    st = load_base(0, 60) + [tuple(k) for k in r['continuation']] + [tuple(r['close'])]
    s, c = nae_count(st), choice_count(st)
    rows.append({'stage': 'sample 0 base + first D-and-E\' row with its close', 'names': 65, 'knots': len(st),
                 'euler': euler(st), 'states': s, 'choices': c, 'holds': s == 2 * c})
    # not simply connected: a ring of six knots around a hole (names 0..5 inner/outer), not an A454 stage
    ring = [(0, 1, 3), (1, 3, 4), (1, 2, 4), (2, 4, 5), (0, 2, 5), (0, 3, 5)]
    ring = [tuple(sorted(k)) for k in ring]
    s, c = nae_count(ring), choice_count(ring)
    rows.append({'stage': 'ring of six knots around a hole (not A454)', 'names': 6, 'knots': 6, 'euler': euler(ring),
                 'states': s, 'brute': brute_nae(ring), 'choices': c, 'holds': s == 2 * c})
    for x in rows:
        print(x)
    (HERE / 'identity.json').write_text(json.dumps(rows, indent=1) + '\n')


if __name__ == '__main__':
    main()
