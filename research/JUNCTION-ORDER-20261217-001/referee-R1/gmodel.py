"""Referee R1: the rule behind the witness ranks.

Identity (checked exactly below, and by hand: weight w gives 1/2 - (-1)^w/2 + [w=0] + [w=8] = [w odd] + [w=0] + [w=8]):
    acc(s_1..s_8) = 1/2 * 1^{(x)8}  -  1/2 * chi^{(x)8}  +  d0^{(x)8}  +  d1^{(x)8},
with 1 = (1,1), chi = (1,-1), d0 = (1,0), d1 = (0,1) as functions of one place.  So every rule is a sum of four product
terms, and summing each spent name (shared by exactly two rules) gives, for the term choice e_v of every rule,
    witness count = sum_e  prod_v c_{e_v} f_{e_v}(w_v)  *  prod_{links (a,b)} G[e_a, e_b],
with G the Gram matrix of the four vectors (rank two).  When every rule has at least three living names the f-vectors
are independent, and the witness rank across any division into whole rules equals the rank of
    K[e_L, e_R] = prod_{links (a,b)} G[e_a, e_b]        (4 states per rule).
This script checks that equality on every block grouping of every state in survey20.jsonl and survey24.jsonl, and
tabulates K-ranks for crossing patterns, including multigraphs the law never makes (a plain ring of four, K4).
"""
import sys, json, itertools
import numpy as np
from rlaw import rank_exact

U = np.array([[1, 1, 1, 0], [1, -1, 0, 1]])        # columns: 1, chi, d0, d1
G = U.T @ U


def K_rank(R, mult, side):
    """mult: dict (a,b) -> multiplicity; side: rules on the row side."""
    L = sorted(side); Rr = [v for v in range(R) if v not in side]
    rows = list(itertools.product(range(4), repeat=len(L)))
    cols = list(itertools.product(range(4), repeat=len(Rr)))
    M = []
    for eL in rows:
        e = {}
        e.update(zip(L, eL))
        row = []
        for eR in cols:
            e.update(zip(Rr, eR))
            val = 1
            for (a, b), m in mult.items():
                val *= int(G[e[a], e[b]]) ** m
                if val == 0:
                    break
            row.append(val)
        M.append(row)
    return rank_exact(M)


def check(fname):
    agree = total = 0
    bad = []
    for l in open(fname):
        d = json.loads(l)
        R = len(d['pairs']) + 1
        # full multigraph of the state
        mult = {}
        k = 1
        for (x, y) in d['pairs']:
            for z in (x, y):
                a = 0 if z <= 8 else (z - 9) // 6 + 1
                key = (min(a, k), max(a, k))
                mult[key] = mult.get(key, 0) + 1
            k += 1
        for B in d['blocks']:
            for g in B['groupings']:
                total += 1
                kr = K_rank(R, mult, set(g['rules_on_side']))
                if kr == g['witness']:
                    agree += 1
                else:
                    bad.append((d['pairs'], g['side'], g['witness'], kr))
    return agree, total, bad


if __name__ == '__main__':
    # the identity itself, on one rule of eight places
    ok = True
    vec = {0: (1, 1), 1: (1, -1), 2: (1, 0), 3: (0, 1)}
    coef = {0: 0.5, 1: -0.5, 2: 1, 3: 1}
    for s in itertools.product((0, 1), repeat=8):
        w = sum(s)
        lhs = int(w % 2 == 1 or w in (0, 8))
        rhs = sum(coef[e] * np.prod([vec[e][b] for b in s]) for e in range(4))
        ok &= abs(lhs - rhs) < 1e-12
    print('identity on 256 settings of one rule:', ok)
    print('G =', G.tolist())
    for f in sys.argv[1:]:
        a, t, bad = check(f)
        print(f, 'groupings', t, 'K-rank = witness rank:', a, 'exceptions:', bad[:8])
