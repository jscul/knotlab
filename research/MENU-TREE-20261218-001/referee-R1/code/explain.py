"""Explain an advisor miss: list small knots, their forced bits and the block where the forced bits meet."""
import sys, json
sys.path.insert(0, '.')
from reflib import *
d = json.load(open(sys.argv[1]))
for m in d['advisor_misses'][:int(sys.argv[2]) if len(sys.argv) > 2 else 1]:
    pairs = [tuple(p) for p in m['pairs']]
    living, links = net(pairs)
    T = Tree(living, links)
    print('pair', pairs[-1], 'law legal', m['legal'], 'advisor', m['r3'], 'exact count', exact_count(T))
    forced = {}
    for v in range(T.R):
        rows = list(ktable(T.living[v], T.mask[v]).keys())
        for p, i in enumerate(T.kinc[v]):
            vals = {r[p] for r in rows}
            if len(vals) == 1:
                forced[i] = vals.pop()
    for b in range(len(T.blocks)):
        if all(i in forced for i in T.binc[b]):
            print('  block', sorted(T.blocks[b]), 'target', T.target[b], 'all incidences forced:')
            for i in T.binc[b]:
                v = T.inc[i][0]
                print('    knot', v, 'living', T.living[v], 'blocks (size, m):', [(len(T.blocks[T.inc[j][1]]), T.inc[j][2]) for j in T.kinc[v]], 'forced', forced[i])
