"""Referee R1, claim 4 (block ranks at 24 names): the previous referee's glued construction (rlib, mod p, random rule-node
matrices from seed 3) with the all-ones matrix in a chosen cyclic order at the block of four or five rules.  For every
24-name history with such a block and every cyclic order of its places (up to reversal): the block rank at every
grouping into two sides of at least two branches, against the prediction "rank one exactly at the groupings that are
intervals of the cyclic order".  A full Pfaffian-support check on the first three states (2^24 subsets)."""
import sys, os, json, itertools, random
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
SL = os.path.join(HERE, '..', '..', 'SHARING-LINKS-20261217-001')
sys.path.insert(0, os.path.join(SL, 'referee-R1'))
import rlib  # noqa
from rlaw import System  # noqa
from survey import histories  # noqa
from glue import rank_mod, ones_in_order, P  # noqa


def build(pairs, big, order, rng):
    h = rlib.replay(pairs)
    names = rlib.living(h)
    net = rlib.law_net(pairs, h)
    word0 = {}
    node = h
    while node > 1:
        i, a, b = rlib.law.nodes[node]
        c = rng.randrange(2) if (a and b) else (0 if a else 1)
        word0[i] = c
        node = b if c else a
    y0 = net.filling(word0)
    places, nodes = [], []
    for v in range(net.R):
        ps = [('x', x) for x in net.exposed[v]] + [('yr', k) for k in net.inc_rule[v]]
        nodes.append(('r', v, list(range(len(places), len(places) + len(ps))))); places += ps
    for bi in range(len(net.blocks)):
        ps = [('yb', k) for k in net.inc_block[bi]]
        nodes.append(('b', bi, list(range(len(places), len(places) + len(ps))))); places += ps
    N = len(places)
    M = np.zeros((N, N), dtype=np.int64)
    bigbi = [bi for bi, B in enumerate(net.blocks) if B['rules'] == big][0]
    for kind, nid, pl in nodes:
        row = 0
        for a, g in enumerate(pl):
            t, ref = places[g]
            row |= (word0[ref] if t == 'x' else y0[ref]) << a
        if kind == 'b' and nid == bigbi:
            Bm = np.array(ones_in_order(order), dtype=np.int64) % P
        else:
            zeros = set()
            if kind == 'r':
                mask = 0
                for a, g in enumerate(pl):
                    t, ref = places[g]
                    mask |= (1 if t == 'x' else net.inc[ref][2] % 2) << a
                zeros = {row, row ^ mask}
            Bm = rlib.node_matrix(len(pl), zeros, rng, P)
        for a in range(len(pl)):
            for b in range(len(pl)):
                M[pl[a], pl[b]] = Bm[a, b]
    where = {pl: g for g, pl in enumerate(places)}
    for k in range(len(net.inc)):
        u, w = where[('yr', k)], where[('yb', k)]
        M[u, w] = 1; M[w, u] = P - 1
    ext = [where[('x', x)] for x in net.ext]
    internal = [g for g in range(N) if places[g][0] != 'x']
    C = rlib.schur_all(M, ext, internal, P)
    ordr = [net.ext.index(x) for x in names]
    C = C[np.ix_(ordr, ordr)]
    base = sum(word0[x] << k for k, x in enumerate(names))
    brules = [net.inc[k][0] for k in net.inc_block[bigbi]]
    return C, base, names, brules


def is_interval(G, cyc):
    m = len(cyc)
    for s in range(m):
        for L in (len(G), m - len(G)):
            seg = {cyc[(s + i) % m] for i in range(L)}
            if seg == set(G) or seg == set(cyc) - set(G):
                return True
    return False


if __name__ == '__main__':
    rng = random.Random(3)
    tot = good = 0
    pfdone = 0
    summary = {}
    for pairs in histories(4):
        S = System(pairs)
        bigs = [B for B in S.blocks() if len(B['rules']) >= 4]
        if not bigs:
            continue
        B = bigs[0]
        m = len(B['rules'])
        br = {v: S.branch(B, v) for v in B['rules']}
        pos = {x: k for k, x in enumerate(S.names)}
        n = len(S.names)
        cycs = set()
        for perm in itertools.permutations(range(1, m)):
            c = (0,) + perm
            if c[1] > c[-1]:
                continue
            cycs.add(c)
        for order in sorted(cycs):
            C, base, names, brules = build(pairs, B['rules'], order, rng)
            assert names == S.names and brules == B['rules']
            cyc = [brules[a] for a in order]
            seen = set()
            for r in range(2, m - 1):
                for G in itertools.combinations(brules, r):
                    key = frozenset([frozenset(G), frozenset(set(brules) - set(G))])
                    if key in seen:
                        continue
                    seen.add(key)
                    side = {pos[x] for g in G for v in br[g] for x in S.living[v]}
                    rows = sorted(side); cols = [k for k in range(n) if k not in side]
                    rk = rank_mod([[int(C[i][j]) for j in cols] for i in rows])
                    want = 1 if is_interval(G, cyc) else 2
                    tot += 1
                    good += (rk == want)
                    summary.setdefault(m, [0, 0])
                    summary[m][0] += 1; summary[m][1] += (rk == want)
            if pfdone < 3 and order == sorted(cycs)[0]:
                bm = S.missing_bitmap()
                pf = rlib.pf_all_vec(C, n, P)
                sup = np.zeros(1 << n, dtype=bool)
                sup[np.nonzero(pf)[0] ^ base] = True
                print(json.dumps(dict(pairs=pairs, block=m, pfaffian_support_equals_missing=bool((sup == bm).all()))),
                      flush=True)
                pfdone += 1
    print(json.dumps(dict(groupings_checked=tot, matching_interval_prediction=good,
                          by_block_size={str(k): v for k, v in summary.items()})))
