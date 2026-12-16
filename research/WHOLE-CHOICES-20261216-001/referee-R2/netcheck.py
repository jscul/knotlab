"""Independent referee: a third method for the witness histories of
witness.py.  It uses neither the payment-by-payment update nor the class
representation.  A word on the living names is allowed exactly when some
values of the spent names make every rule (the seed, and each payment's rule
on its two payers and six fresh names) allow its eight places: odd weight or
constant.  For a receivers' part made of intact issues, every place of a
receiver's rule other than its six fresh names is a spent payer, so the slice
of the allowed relation on the receivers at a fixed setting z of all other
living names is the union, over the reachable payer values, of products of
the rule's sections.  The missing slice is its complement.

For each witness: the slice is computed at several settings z (some inside
the missing table of the other parts as given by wlaw, some random) and
compared with the class table of the factored representation; the slice
must equal the table at every z in the rest's missing table and be empty
elsewhere (the product structure).

Usage: python -B netcheck.py witness11.json [--samples K]
"""
import sys, json, random
from itertools import product
import numpy as np
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import wlaw


def holders(paid):
    """list of (places, issued) for the seed and each payment, names issued
    in order from 9."""
    hs = [list(range(1, 9))]
    nxt = 9
    issued = []
    for (i, j) in paid:
        new = list(range(nxt, nxt + 6))
        hs.append([i, j] + new)
        issued.append(new)
        nxt += 6
    return hs, issued


def rule_ok(weight):
    return (weight % 2 == 1) | (weight == 0) | (weight == 8)


def slice_missing(paid, U_issues, z):
    """Missing slice on the receivers' names at setting z (dict name->bit of
    every living name outside the receivers)."""
    hs, issued = holders(paid)
    spent = sorted({x for (i, j) in paid for x in (i, j)})
    m = len(spent)
    pos = {x: k for k, x in enumerate(spent)}
    A = np.arange(1 << m, dtype=np.int64)
    bits = {x: ((A >> pos[x]) & 1).astype(np.int8) for x in spent}
    recv_holders = []
    ok = np.ones(1 << m, dtype=bool)
    Uset = {x for U in U_issues for x in U}
    for h in hs:
        if set(h[2:]) & Uset:
            assert set(h[2:]) <= Uset and h[0] in pos and h[1] in pos
            recv_holders.append(h)
            continue
        w = np.zeros(1 << m, dtype=np.int16)
        for x in h:
            if x in pos:
                w += bits[x]
            else:
                assert x not in Uset
                w += z[x]
        ok &= rule_ok(w)
    # reachable payer values of the receivers' rules, in the order of U_issues
    order = []
    for U in U_issues:
        h = next(h for h in recv_holders if h[2] == U[0])
        order.append(h)
    code = np.zeros(1 << m, dtype=np.int64)
    for h in order:
        code = code * 4 + bits[h[0]].astype(np.int64) * 2 + bits[h[1]]
    S = set(np.unique(code[ok]).tolist())
    # allowed words on each issue given its two payer values
    def section(pv):
        a, b = pv >> 1, pv & 1
        out = set()
        for y in product((0, 1), repeat=6):
            if rule_ok(np.int16(a + b + sum(y))):
                out.add(y)
        return out
    sec = {pv: section(pv) for pv in range(4)}
    k = len(U_issues)
    allowed = set()
    for c in S:
        pvs = [(c >> (2 * (k - 1 - t))) & 3 for t in range(k)]
        for ys in product(*[sorted(sec[pv]) for pv in pvs]):
            allowed.add(tuple(v for y in ys for v in y))
    allw = set(product((0, 1), repeat=6 * k))
    return allw - allowed


def table_words(G):
    names = G.names()
    out = set()
    for w in product((0, 1), repeat=len(names)):
        val = dict(zip(names, w))
        t = tuple(wlaw.class_of_word([val[x] for x in c[1]]) for c in G.cells)
        if t in G.T:
            out.add(w)
    return names, out


def rest_missing_word(s, G, rng):
    """A word on all other living names inside the missing table of the
    other factors (realize a random class tuple of each factor)."""
    z = {}
    for F in s.factors:
        if F is G:
            continue
        t = rng.choice(sorted(F.T))
        for (b, names), cls in zip(F.cells, t):
            n = len(names)
            if cls == wlaw.C0:
                w = [0] * n
            elif cls == wlaw.C1:
                w = [1] * n
            else:
                par = cls - 2
                while True:
                    w = [rng.randint(0, 1) for _ in range(n)]
                    if 0 < sum(w) < n and sum(w) % 2 == par:
                        break
            z.update(zip(names, w))
    return z


def main(path, samples):
    d = json.load(open(path))
    rng = random.Random(20261216)
    res = []
    for w in d['witnesses']:
        paid = [tuple(p) for p in w['paid']]
        s = wlaw.State.seed()
        for (i, j) in paid:
            s = s.pay(i, j)
        U = [r['issue'] for r in w['receivers']]
        G = s.factor_of(U[0][0])
        names, T = table_words(G)
        order = [x for u in U for x in u]
        perm = [names.index(x) for x in order]
        T = {tuple(t[p] for p in perm) for t in T}
        good = 0
        empty_ok = 0
        for k in range(samples):
            z = rest_missing_word(s, G, rng)
            sl = slice_missing(paid, U, z)
            assert sl == T, ('slice differs', w['tags'])
            good += 1
        # random settings: either the rest word is missing (slice = T) or empty
        rnd = 0
        for k in range(samples):
            others = [x for x in s.living() if x not in set(order)]
            z = {x: rng.randint(0, 1) for x in others}
            sl = slice_missing(paid, U, z)
            assert sl == set() or sl == T
            rnd += 1
            empty_ok += (sl == set())
        res.append(dict(tags=w['tags'], signs=w['signs'], payments=len(paid),
                        settings_in_rest_table=good, random_settings=rnd,
                        random_settings_empty=empty_ok, missing_words=len(T)))
    return res


if __name__ == '__main__':
    a = sys.argv
    k = int(a[a.index('--samples') + 1]) if '--samples' in a else 4
    print(json.dumps(main(a[1], k), indent=1))
