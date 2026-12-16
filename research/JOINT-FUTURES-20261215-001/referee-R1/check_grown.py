"""The grown interchange of controls.md, recomputed on decision diagrams.
Seed: eight names, missing exactly the even words with two, four or six ones; q = 6.
Opening: pay (1,2), (3,4), (9,10).  A = 5-8, B = 11-14, U = 15-20, V = 21-26.
(a) the stated description of the missing set; (b) every single-group question, by
counts per birth (names within one birth are interchangeable: checked on a second
representative), compared with its image under U <-> V slot by slot; (c) the named
prices of the two four-payment tests."""
import json, sys, time
from fractions import Fraction as Fr
from itertools import product
from math import comb, prod
import blaw

A = [5, 6, 7, 8]; Bn = [11, 12, 13, 14]; U = list(range(15, 21)); V = list(range(21, 27))
BLOCKS = [A, Bn, U, V]

def opening(law):
    names = list(range(1, 9))
    W = [w for w in range(256) if bin(w).count('1') in (2, 4, 6)]
    f = law.from_words(names, W)
    r = blaw.Run(law, names, f, 9)
    prices = []
    for p in [(1, 2), (3, 4), (9, 10)]:
        pr, e, deg, offers = r.price(*p)
        prices.append(str(pr))
        assert r.step(*p)
    return r, prices

def description(law, r):
    """Missing exactly when: total odd; U and V mixed; A mixed or U even; B mixed or V even."""
    B = law.B
    def mixed(vs):
        return B.NOT(B.OR(B.constant(vs, 0), B.constant(vs, 1)))
    allv = A + Bn + U + V
    g = B.parity(allv, 1)
    g = B.AND(g, mixed(U)); g = B.AND(g, mixed(V))
    g = B.AND(g, B.OR(mixed(A), B.parity(U, 0)))
    g = B.AND(g, B.OR(mixed(Bn), B.parity(V, 0)))
    return g == r.f, B.count(r.f, sorted(r.names))

def answer(law, f, G, names):
    """Single-group question on G: (free answer, required-even answer)."""
    B = law.B
    rest = [x for x in names if x not in G]
    res = []
    for b in (0, 1):
        # for all words on G of parity b, missing:  not exists G [parity_b and not f]
        bad = B.AND(B.parity(G, b), B.NOT(f))
        allg = B.NOT(B.exists(bad, G))
        res.append(B.exists(allg, rest) != 0)
    return (res[0] or res[1]), res[0]

def rep(t, last=False):
    G = []
    for blk, k in zip(BLOCKS, t):
        G += (blk[len(blk) - k:] if last else blk[:k])
    return G

if __name__ == '__main__':
    t0 = time.time()
    law = blaw.Law(6)
    r, open_prices = opening(law)
    ok_desc, nmiss = description(law, r)
    out = dict(opening_prices=open_prices, living=len(r.names), description_matches=ok_desc, missing_words=nmiss)
    rows = {}
    for t in product(*(range(len(b) + 1) for b in BLOCKS)):
        if sum(t) < 2:
            continue
        rows[t] = answer(law, r.f, rep(t), r.names)
    # second representative check on every count vector
    second_ok = all(answer(law, r.f, rep(t, last=True), r.names) == rows[t] for t in rows)
    out['second_representative_agrees'] = second_ok
    by_size = {}
    tot_sets = 0; tot_free = 0; tot_even = 0
    first = None
    for t in sorted(rows, key=lambda x: (sum(x), x)):
        a, b, u, v = t
        img = rows[(a, b, v, u)]
        mult = prod(comb(len(bl), k) for bl, k in zip(BLOCKS, t))
        k = sum(t)
        row = by_size.setdefault(k, [0, 0, 0])
        row[0] += mult
        dfree = rows[t][0] != img[0]
        deven = (k % 2 == 0) and (rows[t][1] != img[1])
        row[1] += mult * dfree
        row[2] += mult * deven
        tot_sets += mult; tot_free += mult * dfree; tot_even += mult * deven
        if first is None and dfree:
            first = t
    out['by_size'] = {str(k): v for k, v in sorted(by_size.items())}
    out['candidate_sets'] = tot_sets
    out['free_differences'] = tot_free
    out['even_required_differences'] = tot_even
    out['first_free_difference_counts'] = first
    # (c) the two four-payment tests
    tests = {}
    for name, seq in (('V_marked', [(5, 11), (12, 13), (21, 27), (33, 39)]),
                      ('U_marked', [(5, 11), (12, 13), (15, 27), (33, 39)])):
        rr = r.copy()
        steps = []
        for p in seq:
            m = rr.menu()
            pr, e, deg, offers = rr.price(*p, menu=m)
            steps.append(dict(pair=p, price=str(pr), eligible=e, offers=offers))
            if pr == 0:
                break
            rr.step(*p)
        tests[name] = dict(steps=steps, product=str(prod(Fr(s['price']) for s in steps)))
    out['tests'] = tests
    out['seconds'] = round(time.time() - t0, 1)
    print(json.dumps(out, indent=1, default=str))
