"""Do two histories with different block multigraphs (a ring of four rules, and a ring with a chord) have the same
missing table under a renaming of names?  Draws 3 and 4 of the link reply's bench, and the enumerated pair
(1,2),(3,9),(4,15) and (1,2),(9,10),(3,15).  Names of one rule are mapped to names of one rule, group by group."""
import sys, os, itertools, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'SHARING-LINKS-20261217-001', 'bench'))
from fflib import state, Tree, missing_bitmap
from order import witness_counts

def groups(T):
    return [[T.idx[x] for x in T.exposed[v]] for v in range(T.R)]

def relabel(bm, n, perm):
    # perm[k] = new index of old name index k
    W = np.arange(1 << n, dtype=np.int64)
    new = np.zeros_like(W)
    for k in range(n):
        new |= ((W >> k) & 1) << perm[k]
    out = np.zeros_like(bm)
    out[new] = bm
    return out

for pa, pb in [([(3, 6), (2, 12), (18, 4)], [(4, 2), (10, 11), (1, 16)]), ([(1, 2), (3, 9), (4, 15)], [(1, 2), (9, 10), (3, 15)])]:
    Ta, Tb = Tree(pa, state(pa)), Tree(pb, state(pb))
    ba, bb = missing_bitmap(state(pa), Ta.names), missing_bitmap(state(pb), Tb.names)
    ca, cb = witness_counts(pa, Ta.names), witness_counts(pb, Tb.names)
    ga, gb = groups(Ta), groups(Tb)
    n = Ta.n
    found_m, found_w = [], []
    for gp in itertools.permutations(range(len(gb))):
        if any(len(ga[i]) != len(gb[gp[i]]) for i in range(len(ga))):
            continue
        perm = [0] * n
        for i in range(len(ga)):
            for a, b in zip(ga[i], gb[gp[i]]):
                perm[a] = b
        if (relabel(ba, n, perm) == bb).all():
            found_m.append(gp)
        if (relabel(ca, n, perm) == cb).all():
            found_w.append(gp)
    print(json.dumps(dict(a=pa, b=pb, rule_maps_giving_equal_missing_tables=found_m, rule_maps_giving_equal_witness_counts=found_w)))
