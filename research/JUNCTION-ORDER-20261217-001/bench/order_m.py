"""Blocks of four or five rules (generalization of order.py): every grouping of the branches into two sides with at
least two branches each, its witness rank, whether it is an interval of the history's rings and of the listing order,
and its block rank under three listing orders.  No relabelling control (order.py has it).

Original docstring of order.py:
Does the law's own data fix the order a junction of four knots carries?

For each state with a block of four rules (a parity table with four branches):
  * the history's own rings: cyclic orders of the four rules that use links of the block (Hamiltonian rings of the
    block multigraph), and the pairing of non-neighbours in each;
  * the law's tables across the three pairings of the branches: missing words, allowed words, and witness counts (the
    number of settings of the spent names that satisfy every rule), each by exact rank over the rationals;
  * the glued free-fermion matrix with the all-ones matrix at blocks, under each of the three essentially different
    listing orders of the block's places: which pairing stays at block rank two;
  * a relabelling control: witness ranks recomputed with the names listed in reverse order.
Engine: the law's own words.py through SHARING-LINKS-20261217-001/bench (fflib, divisions).  Nothing is written.
"""
import sys, os, json, itertools, random
from fractions import Fraction as Fr
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'SHARING-LINKS-20261217-001', 'bench'))
import fflib
from fflib import state, Tree, missing_bitmap, law
from divisions import table, rank_exact

_orig = fflib.support_matrix
ORDER = {}                      # block-node place order override: tuple of positions


def ones(p):
    return [[Fr(1 if i < j else -1 if i > j else 0) for j in range(p)] for i in range(p)]


def patched_support(p, zeros, rng, tries=200):
    if not zeros:
        perm = ORDER.get(p)
        J = ones(p)
        if perm is None:
            return J
        # list the places in the order perm: entry (perm[a], perm[b]) gets sign of a < b
        A = [[Fr(0)] * p for _ in range(p)]
        for a in range(p):
            for b in range(p):
                A[perm[a]][perm[b]] = J[a][b]
        return A
    return _orig(p, zeros, rng, tries)


fflib.support_matrix = patched_support


def witness_counts(pairs, names):
    n = len(names)
    R = len(pairs) + 1
    members = [list(range(1, 9))] + [[x, y] + list(range(9 + 6 * (k - 1), 15 + 6 * (k - 1)))
                                     for k, (x, y) in enumerate(pairs, 1)]
    spent = sorted({z for pr in pairs for z in pr})
    pos = {x: k for k, x in enumerate(names)}
    W = np.arange(1 << n, dtype=np.int64)
    expw = []
    for v in range(R):
        m = sum(1 << pos[x] for x in members[v] if x in pos)
        expw.append(np.bitwise_count((W & m).astype(np.uint64)).astype(np.int64))
    cnt = np.zeros(1 << n, dtype=np.int64)
    for hv in range(1 << len(spent)):
        val = {z: (hv >> i) & 1 for i, z in enumerate(spent)}
        ok = np.ones(1 << n, dtype=bool)
        for v in range(R):
            wt = expw[v] + sum(val[z] for z in members[v] if z in val)
            ok &= (wt % 2 == 1) | (wt == 0) | (wt == 8)
        cnt += ok
    return cnt


def rank_table(arr, n, D):
    M = table(arr, n, D)
    return rank_exact(M.tolist())


def rings_of(rules, edges):
    es = {frozenset(e) for e in edges if e[0] != e[1]}
    m = len(rules)
    out = set()
    for perm in itertools.permutations(rules[1:]):
        cyc = (rules[0],) + perm
        if all(frozenset((cyc[i], cyc[(i + 1) % m])) in es for i in range(m)):
            out.add(cyc if cyc[1] < cyc[-1] else (cyc[0],) + tuple(reversed(cyc[1:])))
    return sorted(out)


def is_interval(G, cyc):
    m = len(cyc)
    pos = sorted(cyc.index(g) for g in G)
    k = len(pos)
    return any(all(((pos[0] + s + i) % m) in pos for i in range(k)) for s in range(-m, m)) and \
        any(set((st + i) % m for i in range(k)) == set(pos) for st in range(m))


def groupings(rules):
    m = len(rules)
    seen, out = set(), []
    for r in range(2, m - 1):
        for G in itertools.combinations(rules, r):
            key = frozenset([frozenset(G), frozenset(x for x in rules if x not in G)])
            if key not in seen:
                seen.add(key); out.append(tuple(G))
    return out


def survey(pairs, rng, out=sys.stdout):
    h = state(pairs)
    T = Tree(pairs, h)
    n, names = T.n, T.names
    bm = missing_bitmap(h, names)
    cnt = witness_counts(pairs, names)
    assert ((cnt == 0) == bm).all(), 'witness counts disagree with the missing table'
    allowed = (~bm).astype(np.uint8)
    res_blocks = []
    for bi, B in enumerate(T.blocks):
        m = len(B['rules'])
        if m < 4:
            continue
        ks = T.inc_of_block[bi]
        rules = [T.inc[k][0] for k in ks]
        branch = {}
        for k in ks:
            v = T.inc[k][0]
            away = set(range(T.R)) - set(T.side[k]) - {v}
            branch[v] = T.name_mask(sorted({v} | away))
        edges = [tuple(T.links[e][:2]) for e in B['links']]
        rings = rings_of(rules, edges)
        gs = groupings(rules)
        rows_out = []
        for G in gs:
            D = 0
            for g in G:
                D |= branch[g]
            rows_out.append(dict(side=sorted(G), missing=rank_table(bm.astype(np.uint8), n, D),
                                 witness=rank_table(cnt, n, D),
                                 interval_in_rings=[is_interval(G, c) for c in rings]))
        orders = [tuple(range(m)), (0, 2, 1) + tuple(range(3, m)), (0, 1, 3, 2) + tuple(range(4, m))]
        listing = []
        for order in orders:
            ORDER.clear(); ORDER[m] = order
            A, base, _ = fflib.glued_matrix(T, rng)
            ORDER.clear()
            listed = [rules[i] for i in order]
            rk = []
            for G in gs:
                D = 0
                for g in G:
                    D |= branch[g]
                rws = [k for k in range(n) if D >> k & 1]
                cls = [k for k in range(n) if not D >> k & 1]
                rk.append(dict(side=sorted(G), block_rank=rank_exact([[Fr(A[i][j]) for j in cls] for i in rws]),
                               interval_in_listing=is_interval(G, tuple(listed))))
            listing.append(dict(listed=listed, groupings=rk))
        res_blocks.append(dict(rules=rules, block_links=sorted(tuple(sorted(e)) for e in edges),
                               branch_sizes={r: bin(branch[r]).count('1') for r in rules},
                               rings=[list(c) for c in rings], groupings=rows_out, listing_orders=listing))
    rec = dict(pairs=pairs, n=n, words=int(bm.sum()), max_witnesses=int(cnt.max()), blocks=res_blocks)
    print(json.dumps(rec), file=out, flush=True)
    return rec


if __name__ == '__main__':
    rng = random.Random(20261217)
    cases = json.loads(sys.argv[1])
    for pairs in cases:
        survey([tuple(p) for p in pairs], rng)
