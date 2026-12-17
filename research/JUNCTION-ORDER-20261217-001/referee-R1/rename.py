"""Referee R1, claim 2 and "the table forgets the order".

(1) Draws 3/4 and the enumerated pair: an explicit renaming of names (rule group to rule group) under which the missing
    tables agree, verified word by word on all 2^20 words (own bitmaps from words.py's diagram); and the histogram of
    witness counts over all words, which is invariant under EVERY bijection of words (renamings, value flips, anything).
(2) For every state with a block of four rules at 20 and 24 names: the rule permutations that preserve the missing
    table (compressed, exact), their orbits on the three pairings, the names on each side of each pairing, and the
    history's ring pairing; and the classes of states with one missing table up to renaming, with their ring pairings.
"""
import sys, json, itertools
from math import comb
import numpy as np
from rlaw import System
from survey import histories, DRAWS


def hist_counts(S, c):
    h = {}
    for idx in itertools.product(*[range(l + 1) for l in S.ell]):
        m = 1
        for v, w in enumerate(idx):
            m *= comb(S.ell[v], w)
        h[int(c[idx])] = h.get(int(c[idx]), 0) + m
    return dict(sorted(h.items()))


def table_maps(Sa, ca, Sb, cb):
    """Rule bijections s (a-rule v -> b-rule s[v]) with equal living counts and missing_a(w) = missing_b(w o s^-1)."""
    out = []
    ma, mb = (ca == 0), (cb == 0)
    for s in itertools.permutations(range(Sa.R)):
        if any(Sa.ell[v] != Sb.ell[s[v]] for v in range(Sa.R)):
            continue
        inv = [s.index(u) for u in range(Sa.R)]
        if (np.transpose(ma, inv) == mb).all():
            out.append(s)
    return out


def count_maps(Sa, ca, Sb, cb):
    out = []
    for s in itertools.permutations(range(Sa.R)):
        if any(Sa.ell[v] != Sb.ell[s[v]] for v in range(Sa.R)):
            continue
        inv = [s.index(u) for u in range(Sa.R)]
        if (np.transpose(ca, inv) == cb).all():
            out.append(s)
    return out


def full_check(Sa, Sb, s):
    """Build the name renaming from s and compare full bitmaps."""
    ba, bb = Sa.missing_bitmap(), Sb.missing_bitmap()
    pa = {x: k for k, x in enumerate(Sa.names)}
    pb = {x: k for k, x in enumerate(Sb.names)}
    n = len(Sa.names)
    perm = [0] * n
    for v in range(Sa.R):
        for x, y in zip(Sa.living[v], Sb.living[s[v]]):
            perm[pa[x]] = pb[y]
    W = np.arange(1 << n, dtype=np.int64)
    new = np.zeros_like(W)
    for k in range(n):
        new |= ((W >> k) & 1) << perm[k]
    out = np.zeros_like(ba)
    out[new] = ba
    return bool((out == bb).all())


def block4(S):
    for B in S.blocks():
        if len(B['rules']) == 4:
            return B
    return None


def ring_pairing(S, B):
    from rlaw import rings
    mult = {}
    for e in B['links']:
        a, b, _ = S.links[e]
        mult[tuple(sorted((a, b)))] = 1
    rg = rings(B['rules'], list(mult))
    assert len(rg) == 1
    c = rg[0]
    return frozenset([frozenset((c[0], c[2])), frozenset((c[1], c[3]))])


def pairings(rules):
    a = rules[0]
    return [frozenset([frozenset((a, b)), frozenset(set(rules) - {a, b})]) for b in rules[1:]]


def show(p):
    x, y = sorted([tuple(sorted(s)) for s in p])
    return '%d%d|%d%d' % (x + y)


if __name__ == '__main__':
    print('== (1) the two pairs of claim 2')
    for pa, pb in [(DRAWS[2], DRAWS[3]), ([(1, 2), (3, 9), (4, 15)], [(1, 2), (9, 10), (3, 15)])]:
        Sa, Sb = System(pa), System(pb)
        ca, cb = Sa.counts(), Sb.counts()
        tm = table_maps(Sa, ca, Sb, cb)
        cm = count_maps(Sa, ca, Sb, cb)
        fc = [full_check(Sa, Sb, s) for s in tm]
        ha, hb = hist_counts(Sa, ca), hist_counts(Sb, cb)
        Ba, Bb = block4(Sa), block4(Sb)
        ra, rb = ring_pairing(Sa, Ba), ring_pairing(Sb, Bb)
        img = [show(frozenset(frozenset(s[v] for v in part) for part in ra)) for s in tm]
        print(json.dumps(dict(a=pa, b=pb, rule_maps_equal_missing=tm, verified_on_all_words=fc,
                              rule_maps_equal_counts=cm, count_histogram_a=ha, count_histogram_b=hb,
                              histograms_equal=ha == hb, ring_pairing_a=show(ra), ring_pairing_b=show(rb),
                              image_of_a_ring_pairing_under_each_map=img)))
    print('== (2) automorphisms of the missing table, sizes, and table classes')
    for depth in (3, 4):
        cases = histories(depth) + (DRAWS if depth == 3 else [])
        classes = {}
        for pairs in cases:
            S = System(pairs)
            B = block4(S)
            if B is None:
                continue
            c = S.counts()
            miss = (c == 0)
            auts = table_maps(S, c, S, c)
            prs = pairings(B['rules'])
            br = {v: S.branch(B, v) for v in B['rules']}
            sizes = {}
            for p in prs:
                a, b = sorted(p, key=min)
                na = sum(S.ell[v] for g in a for v in br[g])
                sizes[show(p)] = (na, len(S.names) - na)
            orbits = []
            left = list(prs)
            while left:
                p = left.pop(0)
                orb = {p}
                for s in auts:
                    q = frozenset(frozenset(s[v] for v in part) for part in p)
                    orb.add(q)
                orbits.append(sorted(show(q) for q in orb))
                left = [q for q in left if q not in orb]
            rp = ring_pairing(S, B)
            # canonical form of the missing table up to rule permutation
            best = None
            for s in itertools.permutations(range(S.R)):
                inv = [s.index(u) for u in range(S.R)]
                key = (tuple(S.ell[inv[u]] for u in range(S.R)), np.transpose(miss, inv).tobytes())
                if best is None or key < best[0]:
                    best = (key, s)
            s = best[1]
            canon_ring = show(frozenset(frozenset(s[v] for v in part) for part in rp))
            classes.setdefault(best[0], []).append((pairs, canon_ring))
            print(json.dumps(dict(n=len(S.names), pairs=pairs, ring_pairing=show(rp), sizes=sizes,
                                  table_orbits_on_pairings=orbits, automorphisms=len(auts))))
        print('# depth', depth, 'missing-table classes', len(classes))
        for key, v in classes.items():
            rings_seen = sorted({r for _, r in v})
            print('#   class with', len(v), 'histories; ring pairing (in the canonical renaming):', rings_seen,
                  'example', v[0][0])
