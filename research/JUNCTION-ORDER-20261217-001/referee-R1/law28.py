"""Stress test one size up (28 names, five payments): at every block of four rules, is the witness rank (brute force,
compressed) the four-state K-rank, and does the ring pairing come out strictly highest exactly when the block's doubled
link is on the ring (patterns A, B) and strictly lowest when the doubled link is the chord (pattern C)?
Usage: law28.py [limit]"""
import sys, json, time, collections
import numpy as np
from rlaw import System, rings, side_rank
from survey import histories
from gmodel import K_rank

limit = int(sys.argv[1]) if len(sys.argv) > 1 else None
t0 = time.time()
stat = collections.Counter()
bad = []
done = 0
for pairs in histories(5):
    S = System(pairs)
    B4 = [B for B in S.blocks() if len(B['rules']) == 4]
    if not B4:
        continue
    c = S.counts()
    mult_all = {}
    for (a, b, _) in S.links:
        k = (min(a, b), max(a, b)); mult_all[k] = mult_all.get(k, 0) + 1
    for B in B4:
        rules = B['rules']
        mult = {}
        for e in B['links']:
            a, b, _ = S.links[e]
            k = (min(a, b), max(a, b)); mult[k] = mult.get(k, 0) + 1
        rg = rings(rules, list(mult))
        assert len(rg) == 1
        cyc = rg[0]
        ringp = frozenset([frozenset((cyc[0], cyc[2])), frozenset((cyc[1], cyc[3]))])
        dbl = [k for k, v in mult.items() if v == 2]
        on_ring = all(any(frozenset(k) == frozenset((cyc[i], cyc[(i + 1) % 4])) for i in range(4)) for k in dbl)
        pattern = 'A' if len(mult) == 4 else ('B' if on_ring else 'C')
        br = {v: S.branch(B, v) for v in rules}
        W = {}
        for b in rules[1:]:
            G = (rules[0], b)
            side = sorted(set(br[G[0]]) | set(br[G[1]]))
            w = side_rank(c, side, S.R)
            kr = K_rank(S.R, mult_all, set(side))
            if w != kr:
                bad.append((pairs, G, w, kr))
            p = frozenset([frozenset(G), frozenset(set(rules) - set(G))])
            W[p] = w
        wr = W[ringp]
        oth = [v for p, v in W.items() if p != ringp]
        verdict = 'highest' if wr > max(oth) else ('lowest' if wr < min(oth) else 'neither')
        stat[(pattern, verdict, tuple(sorted(W.values())), 'min living %d' % min(S.ell))] += 1
    done += 1
    if limit and done >= limit:
        break
print(json.dumps(dict(states=done, seconds=round(time.time() - t0, 1), k_rank_mismatches=len(bad), first_mismatches=bad[:5],
                      verdicts={' '.join(map(str, k)): v for k, v in sorted(stat.items())})))
