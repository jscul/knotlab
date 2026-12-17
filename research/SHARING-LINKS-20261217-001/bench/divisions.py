"""Direction A: every division of the living names, its rank over the rationals, and the pairings it gives on four names.

Names issued by one rule are interchangeable in the law (the rule is symmetric in its places and the rule network does
not see which of its names is which); this is checked exactly on each table before divisions are reduced to their
counts per issuing rule.  Rank: of the 0/1 table (rows: the D-part, columns: the rest-part), computed modulo two primes
after removing repeated rows and columns; a modular rank of at least three certifies rank over the rationals of at
least three, and every division of modular rank at most two is rechecked with exact fractions.
"""
import sys, itertools, json, time
from fractions import Fraction as Fr
import numpy as np
sys.path.insert(0, '.')
from fflib import state, Tree, missing_bitmap, law

PRIMES = (2147483629, 2147483587)


def swap_invariant(bm, n, a, b):
    t = bm.reshape((2,) * n)
    return bool((t == np.swapaxes(t, n - 1 - a, n - 1 - b)).all())


def table(bm, n, D):
    inD = [k for k in range(n) if D >> k & 1]
    out = [k for k in range(n) if not D >> k & 1]
    t = bm.reshape((2,) * n).transpose([n - 1 - k for k in reversed(inD)] + [n - 1 - k for k in reversed(out)])
    M = np.ascontiguousarray(t).reshape(1 << len(inD), 1 << len(out))
    M = M[M.any(axis=1)]
    M = M[:, M.any(axis=0)]
    M = np.unique(M, axis=0)
    M = np.unique(M, axis=1)
    return M


def rank_mod(M, p, cap=None):
    A = (M.astype(np.int64) % p).copy()
    r, rows, cols = 0, A.shape[0], A.shape[1]
    for c in range(cols):
        piv = None
        for i in range(r, rows):
            if A[i, c] % p:
                piv = i; break
        if piv is None:
            continue
        A[[r, piv]] = A[[piv, r]]
        inv = pow(int(A[r, c]), p - 2, p)
        A[r] = (A[r] * inv) % p
        for i in range(rows):
            if i != r and A[i, c]:
                A[i] = (A[i] - A[i, c] * A[r]) % p
        r += 1
        if cap is not None and r > cap:
            return r
        if r == rows:
            break
    return r


def rank_exact(M):
    A = [[Fr(int(v)) for v in row] for row in M]
    r, rows, cols = 0, len(A), len(A[0]) if A else 0
    for c in range(cols):
        piv = next((i for i in range(r, rows) if A[i][c] != 0), None)
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        for i in range(rows):
            if i != r and A[i][c] != 0:
                f = A[i][c] / A[r][c]
                A[i] = [a - f * b for a, b in zip(A[i], A[r])]
        r += 1
    return r


def rank_of(M, cap=4):
    """Exact rank if at most cap, else cap+1 (certified lower bound)."""
    rk = max(rank_mod(M, p, cap) for p in PRIMES)
    if rk <= cap:
        rk = rank_exact(M)
    return min(rk, cap + 1)


def survey(pairs, cap=4, out=sys.stdout):
    t0 = time.time()
    h = state(pairs)
    T = Tree(pairs, h)
    n, names = T.n, T.names
    bm = missing_bitmap(h, names)
    groups = [[T.idx[x] for x in T.exposed[v]] for v in range(T.R)]
    groups = [g for g in groups if g]
    sym = all(swap_invariant(bm, n, g[0], g[j]) for g in groups for j in range(1, len(g)))
    assert sym, 'names of one rule not interchangeable'
    full = (1 << n) - 1
    rank_by_type = {}
    for counts in itertools.product(*[range(len(g) + 1) for g in groups]):
        D = 0
        for g, c in zip(groups, counts):
            for k in g[:c]:
                D |= 1 << k
        if D == 0 or D == full:
            continue
        comp = tuple(len(g) - c for g, c in zip(groups, counts))
        if comp in rank_by_type:
            rank_by_type[counts] = rank_by_type[comp]
            continue
        rank_by_type[counts] = rank_of(table(bm, n, D), cap)
    # expand: every division (as the side not containing name index n-1) with its rank
    divisions = {}
    for counts, rk in rank_by_type.items():
        for choice in itertools.product(*[itertools.combinations(g, c) for g, c in zip(groups, counts)]):
            D = 0
            for ks in choice:
                for k in ks:
                    D |= 1 << k
            if D >> (n - 1) & 1:
                D = full ^ D
            divisions[D] = rk
    hist = {}
    for rk in divisions.values():
        hist[rk] = hist.get(rk, 0) + 1
    two = [D for D, rk in divisions.items() if rk <= 2 and 1 < bin(D).count('1') < n - 1]
    crosses = lambda a, b: bool(a & b) and bool(a & ~b & full) and bool(b & ~a & full) and bool(full & ~(a | b))
    cross_pairs = [(a, b) for a, b in itertools.combinations(two, 2) if crosses(a, b)]
    # predicted list from the unreduced tree: incidence divisions and groupings at blocks of >= 4 rules
    pred = set()
    for k, (v, bi, m) in enumerate(T.inc):
        D = T.name_mask(T.side[k])
        if D and D != full:
            pred.add(D if not D >> (n - 1) & 1 else full ^ D)
    for bi, B in enumerate(T.blocks):
        ks = T.inc_of_block[bi]
        if len(ks) < 4:
            continue
        for r in range(2, len(ks) - 1):
            for G in itertools.combinations(ks, r):
                rules = set()
                for k in G:
                    v = T.inc[k][0]
                    rules |= {v} | (set(range(T.R)) - set(T.side[k]) - {v})
                D = T.name_mask(sorted(rules))
                if D and D != full:
                    pred.add(D if not D >> (n - 1) & 1 else full ^ D)
    pred = {D for D in pred if 1 < bin(D).count('1') < n - 1}
    # pairings on four names, for thresholds 2, 3, 4
    pairing_hist = {}
    for thr in (2, 3, 4):
        splits = [D for D, rk in divisions.items() if rk <= thr]
        hist4 = {0: 0, 1: 0, 2: 0, 3: 0}
        two_examples = []
        for quad in itertools.combinations(range(n), 4):
            a, b, c, d = quad
            got = set()
            for D in splits:
                s = tuple(D >> k & 1 for k in quad)
                if sum(s) == 2:
                    got.add(frozenset(k for k, bit in zip(quad, s) if bit == s[0]))
            hist4[len(got)] += 1
            if len(got) == 2 and len(two_examples) < 3:
                two_examples.append([names[k] for k in quad])
        pairing_hist[thr] = dict(hist=hist4, two_examples=two_examples)
    show = lambda D: [names[k] for k in range(n) if D >> k & 1]
    res = dict(pairs=pairs, n=n, words=int(bm.sum()), blocks=[len(B['rules']) for B in T.blocks],
               types=len(rank_by_type), rank_hist=dict(sorted(hist.items())),
               rank_two=sorted(show(D) for D in two), crossing_pairs=len(cross_pairs),
               rank_two_equals_predicted=set(two) == pred,
               unpredicted=[show(D) for D in two if D not in pred], predicted_missing=[show(D) for D in pred if D not in two],
               pairings=pairing_hist, seconds=round(time.time() - t0, 1))
    print(json.dumps(res), file=out, flush=True)
    return res


if __name__ == '__main__':
    from histories import histories, DRAWS
    which = sys.argv[1]
    if which == '16':
        cases = [h for h in histories(2) if len(h) == 2] + [[(1, 2)]]
    elif which == '20':
        cases = [h for h in histories(3) if len(h) == 3] + DRAWS
    else:
        cases = [json.loads(which)]
    for pairs in cases:
        survey(pairs)
