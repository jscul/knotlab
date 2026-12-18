"""Trace the Jacobi rounds of propagation on a stored advisor miss; name every forcing and the contradiction site."""
import sys, json
sys.path.insert(0, '.')
from reflib import *
sys.argv += []
d = json.load(open(sys.argv[1]))
for m in d['advisor_misses'][:int(sys.argv[2])]:
    pairs = [tuple(p) for p in m['pairs']]
    living, links = net(pairs)
    T = Tree(living, links)
    print('state after', len(pairs), 'payments; pair', pairs[-1], 'law legal', m['legal'], 'advisor', m['r3'], 'exact count', exact_count(T), 'rounds', rounds_to_decide(T))
    rows = [list(ktable(T.living[v], T.mask[v]).keys()) for v in range(T.R)]
    dom = [frozenset({0, 1}) for _ in T.inc]
    desc = lambda i: 'knot %d (living %d, blocks %s) at block %s' % (T.inc[i][0], T.living[T.inc[i][0]],
               [(len(T.blocks[T.inc[j][1]]), T.inc[j][2]) for j in T.kinc[T.inc[i][0]]], sorted(T.blocks[T.inc[i][1]]))
    for rnd in range(1, 6):
        new = list(dom); events = []
        for v in range(T.R):
            vs = T.kinc[v]
            ok = [r for r in rows[v] if all(r[p] in dom[i] for p, i in enumerate(vs))]
            if not ok:
                events.append('CONTRADICTION at knot %d (living %d, blocks %s): fixed %s' % (v, T.living[v],
                              [(len(T.blocks[T.inc[j][1]]), T.inc[j][2]) for j in vs], [(sorted(T.blocks[T.inc[j][1]]), set(dom[j])) for j in vs if len(dom[j]) == 1]))
                continue
            for p, i in enumerate(vs):
                s = frozenset(r[p] for r in ok)
                if s != dom[i] and len(s) == 1:
                    events.append('knot forces %s = %d' % (desc(i), next(iter(s))))
                new[i] = new[i] & s
        for b in range(len(T.blocks)):
            vs = T.binc[b]; t = T.target[b]
            for i in vs:
                others = [dom[j] for j in vs if j != i]
                if any(len(x) != 1 for x in others):
                    continue
                need = (t - sum(next(iter(x)) for x in others)) % 2
                if need not in dom[i]:
                    events.append('CONTRADICTION at block %s' % sorted(T.blocks[b]))
                elif len(dom[i]) == 2:
                    events.append('block %s forces %s = %d' % (sorted(T.blocks[b]), desc(i), need))
                new[i] = new[i] & frozenset({need})
        print('  round', rnd); [print('    ', e) for e in events]
        if any('CONTRADICTION' in e for e in events) or new == dom:
            break
        dom = new
