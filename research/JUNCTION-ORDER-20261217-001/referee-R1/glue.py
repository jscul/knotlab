"""Referee R1, claim 1: block ranks of the glued matrix with the all-ones matrix at the block of four rules.

Two independent constructions of the glued matrix:
  (A) the study's own object, SHARING-LINKS bench/fflib.glued_matrix, with random rule-node matrices from NEW seeds
      (1 and 2, not the bench's 20261217), the block matrix replaced by the all-ones matrix in a chosen cyclic order;
  (B) the previous referee's construction (SHARING-LINKS referee-R1/rlib.coupled + schur_all, mod a prime), with the
      block-node matrix replaced the same way.
For every 20-name state with a block of four rules, every one of the 6 cyclic orders of the block's places (and hence
all 3 up to reversal), the rank of the glued matrix's block between the two sides of each pairing (own exact rank in
(A), own rank mod p in (B)), and a full check that the matrix's principal Pfaffians, read from the base word, vanish
exactly off the missing table (rlib.pf_all_vec, mod p).
"""
import sys, os, json, itertools, random
from fractions import Fraction as Fr
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
SL = os.path.join(HERE, '..', '..', 'SHARING-LINKS-20261217-001')
sys.path.insert(0, os.path.join(SL, 'bench'))
sys.path.insert(0, os.path.join(SL, 'referee-R1'))
import fflib  # noqa
import rlib  # noqa
from rlaw import System, rank_exact  # noqa

P = 2147483629
CUR = {'order': None}            # cyclic order of the block's places, as positions 0..3 (place a = a-th rule of block)


def ones_in_order(order):
    pos = {a: i for i, a in enumerate(order)}
    p = len(order)
    return [[0 if a == b else (1 if pos[a] < pos[b] else -1) for b in range(p)] for a in range(p)]


_orig = fflib.support_matrix


def patched(p, zeros, rng, tries=200):
    if not zeros and p == 4 and CUR['order'] is not None:
        return [[Fr(v) for v in row] for row in ones_in_order(CUR['order'])]
    return _orig(p, zeros, rng, tries)


fflib.support_matrix = patched


def rank_mod(M, p=P):
    A = [[int(v) % p for v in row] for row in M]
    if not A or not A[0]:
        return 0
    r = 0
    rows, cols = len(A), len(A[0])
    for c in range(cols):
        piv = next((i for i in range(r, rows) if A[i][c]), None)
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        inv = pow(A[r][c], p - 2, p)
        A[r] = [(v * inv) % p for v in A[r]]
        for i in range(rows):
            if i != r and A[i][c]:
                f = A[i][c]
                A[i] = [(a - f * b) % p for a, b in zip(A[i], A[r])]
        r += 1
    return r


def pf_support_ok(A, n, base, bm):
    Am = np.array([[int(v) % P for v in row] for row in A], dtype=np.int64)
    pf = rlib.pf_all_vec(Am, n, P)
    sup = np.zeros(1 << n, dtype=bool)
    sup[np.nonzero(pf)[0] ^ base] = True
    return bool((sup == bm).all())


def interleaved(order, rules):
    """The pairing whose sides interleave in the cyclic order (as a frozenset of two rule pairs)."""
    o = [rules[a] for a in order]
    return frozenset([frozenset((o[0], o[2])), frozenset((o[1], o[3]))])


def rlib_glued(pairs, order, rng):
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
    # copy of rlib.coupled with the block node replaced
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
    for kind, nid, pl in nodes:
        row = 0
        for a, g in enumerate(pl):
            t, ref = places[g]
            row |= (word0[ref] if t == 'x' else y0[ref]) << a
        if kind == 'b' and len(pl) == 4:
            # place a of this block <-> incidence net.inc_block[bi][a] <-> its rule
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
    brules = [net.inc[k][0] for k in net.inc_block[[bi for bi, B in enumerate(net.blocks) if len(B['rules']) == 4][0]]]
    return C, base, names, brules


STATES = [[(1, 2), (3, 4), (9, 15)], [(1, 2), (3, 9), (4, 10)], [(1, 2), (3, 9), (4, 15)], [(1, 2), (3, 9), (10, 15)],
          [(1, 2), (9, 10), (3, 15)], [(3, 6), (2, 12), (18, 4)], [(4, 2), (10, 11), (1, 16)]]
CYCLIC = [(0,) + p for p in itertools.permutations((1, 2, 3))]     # 6 cyclic orders (3 up to reversal)

if __name__ == '__main__':
    which = sys.argv[1]
    seed = int(sys.argv[2])
    for pairs in STATES:
        S = System(pairs)
        bm = S.missing_bitmap()
        n = len(S.names)
        out = dict(pairs=pairs, construction=which, seed=seed, orders=[])
        rng = random.Random(seed)
        for order in CYCLIC:
            if which == 'A':
                CUR['order'] = order
                T = fflib.Tree(pairs, fflib.state(pairs))
                Ai, base, _ = fflib.glued_matrix(T, rng)
                CUR['order'] = None
                bi = next(i for i, B in enumerate(T.blocks) if len(B['rules']) == 4)
                brules = [T.inc[k][0] for k in T.inc_of_block[bi]]
                names = T.names
                assert names == S.names
                rk = lambda M: rank_exact(M)
            else:
                Ai, base, names, brules = rlib_glued(pairs, order, rng)
                assert names == S.names
                rk = lambda M: rank_mod(M)
            pos = {x: k for k, x in enumerate(names)}
            res = {}
            for G in [(brules[0], brules[1]), (brules[0], brules[2]), (brules[0], brules[3])]:
                side = {pos[x] for v in G for x in S.living[v]}
                rows = sorted(side); cols = [k for k in range(n) if k not in side]
                Mb = [[int(Ai[i][j]) for j in cols] for i in rows]
                other = tuple(sorted(set(brules) - set(G)))
                res['%d%d|%d%d' % (G + other)] = rk(Mb)
            two = [k for k, v in res.items() if v >= 2]
            il = interleaved(order, brules)
            il_s = ['%d%d|%d%d' % (tuple(sorted(a)) + tuple(sorted(b))) for a, b in [sorted(il, key=min)]]
            ok = pf_support_ok(Ai, n, base, bm)
            out['orders'].append(dict(cyclic_order=[brules[a] for a in order], block_ranks=res,
                                      rank_two=two, interleaved=il_s[0], pfaffian_support_equals_missing=ok))
        print(json.dumps(out), flush=True)
