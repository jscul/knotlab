"""Exact endless-chain checks for the stream and the line, at every distance (gaps reduced by the eventual period of
the transfer matrix's boolean powers). Own code."""
import json, sys, itertools
import numpy as np
from chainlib import Chain, MIXED, MONO, ALLW, knots_on

def words_with_filters(ch, u, f0=None):
    """words of u (names (blk,loc)) over endless states; f0 = (block, mask) extra filter at one block."""
    out = set()
    for w in ALLW:
        fx = {}; ok = True
        for nm, val in zip(u, w):
            if nm in fx and fx[nm] != val: ok = False
            fx[nm] = val
        if not ok: continue
        byb = {}
        for (blk, loc), val in fx.items(): byb.setdefault(blk, {})[loc] = val
        if f0 is not None: byb.setdefault(f0[0], {})
        bl = sorted(byb)
        def fl(i):
            m = ch.filt(byb[i])
            if f0 is not None and i == f0[0]: m = m & f0[1]
            return m
        v = fl(bl[0])
        for i in range(1, len(bl)):
            v = (v.astype(np.int64) @ ch.power(bl[i]-bl[i-1]).astype(np.int64) > 0) & fl(bl[i])
            if not v.any(): break
        if v.any(): out.add(w)
    return out

def triples_gap_bounded(b, anchor_lo, anchor_hi, G, lo, hi):
    """all triples of names (blk, loc) with blocks in [lo, hi] such that the sorted set of blocks of the triple together
    with [anchor_lo..anchor_hi] (if given) has consecutive gaps <= G."""
    names = [(i, l) for i in range(lo, hi+1) for l in range(b)]
    for u in itertools.combinations(names, 3):
        bl = sorted({x[0] for x in u} | (set(range(anchor_lo, anchor_hi+1)) if anchor_lo is not None else set()))
        if all(bl[i+1]-bl[i] <= G for i in range(len(bl)-1)):
            yield u

def check(chname, ch, seed_local, G):
    b = ch.b
    rep = {'chain': chname, 'nb': ch.nb, 'extends': ch.extends, 'power_index': ch.index, 'power_period': ch.period, 'G': G}
    # 1. bare chain faithful at every distance: triples starting in block 0, gaps <= G (covers every gap class)
    bad = []; n_tr = 0
    K = knots_on(ch, -1, 3*G+2)
    for u in triples_gap_bounded(b, None, None, G, 0, 2*G):
        if min(x[0] for x in u) != 0: continue
        n_tr += 1
        w = words_with_filters(ch, u)
        isk = tuple(sorted(u)) in K
        if isk and w != set(MIXED): bad.append((u, 'knot', sorted(w)))
        if not isk and len(w) != 8: bad.append((u, 'nonknot', sorted(w)))
    rep['bare_triples_checked'] = n_tr; rep['bare_faithful_every_distance'] = not bad; rep['bare_bad'] = [str(x) for x in bad[:10]]
    # 2. seed t in block 0 (all names in block 0): filter = t not one-colour
    t = tuple((0, v) for v in seed_local)
    f = np.array([not (s[seed_local[0]] == s[seed_local[1]] == s[seed_local[2]]) for s in ch.blocks])
    implied = []; lost = []; n2 = 0
    Kb = knots_on(ch, -3*G-2, 3*G+2)
    for u in triples_gap_bounded(b, 0, 0, G, -3*G, 3*G):
        if tuple(sorted(u)) == tuple(sorted(t)): continue
        n2 += 1
        w = words_with_filters(ch, u, (0, f))
        isk = tuple(sorted(u)) in Kb
        if not set(MIXED) <= w: lost.append((u, sorted(set(MIXED) - w)))
        if not isk and not (w & set(MONO)): implied.append(u)
    rep['seed'] = [list(x) for x in t]
    rep['seed_triples_checked'] = n2
    rep['lost_any'] = [str(x) for x in lost[:10]]; rep['lost_count'] = len(lost)
    rep['implied'] = sorted([[list(x) for x in u] for u in implied])
    return rep

if __name__ == '__main__':
    out = []
    stream = Chain(4, [], [(0,2,5),(0,5,6),(1,5,7),(2,4,7),(3,6,7)])
    G = len(stream.P) + 2*stream.period + 1
    out.append(check('stream', stream, (0,2,3), G))
    line = Chain(3, [], [(1,4,5),(2,3,5),(0,3,4)])
    G = len(line.P) + 2*line.period + 1
    out.append(check('line', line, (0,1,2), G))
    json.dump(out, open('chains_check.json','w'), indent=1)
    for r in out:
        print(r['chain'], {k: v for k, v in r.items() if k not in ('implied',)})
        print(' implied count', len(r['implied']))
        print(' implied', r['implied'][:60])
