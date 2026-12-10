"""What windows of three blocks miss: on a sample of the census's window-faithful templates (seed 101 draw rule), on a
stretch of 5 blocks (exact for the endless chain), each unwritten seed t inside blocks 1-2: implied triples spanning
four or more blocks (max block - min block >= 3), and lost mixed words on such triples. Own code."""
import json, random, sys, time
from itertools import combinations, product
import numpy as np
from census_ref import draw, read
from carriers_check import paths, build

def main(nsample, outf):
    tpls = draw(101, 20000, [3, 4], 6)
    rng = random.Random(2024); rng.shuffle(tpls)
    L = 5; res = {'templates': 0, 'seeds': 0, 'seeds_order_only_on_stretch': 0, 'seeds_with_long_implied': 0,
                  'seeds_with_long_lost': 0, 'examples': []}
    t0 = time.time()
    for tpl in tpls:
        if res['templates'] >= nsample: break
        r = read(tpl)
        if not r.get('faithful3'): continue
        res['templates'] += 1
        b, inner, cross = tpl
        allb = np.array(list(product((0, 1), repeat=b)), dtype=np.uint8)
        B = allb[[all(not (a[x] == a[y] == a[z]) for x, y, z in inner) for a in allb]]
        M = np.array([[all(not ((tuple(a) + tuple(c))[x] == (tuple(a) + tuple(c))[y] == (tuple(a) + tuple(c))[z]) for x, y, z in cross) for c in B] for a in B])
        X = paths(B, M, L); n = b * L
        K = build(b, inner, cross, L)
        T = list(combinations(range(n), 3)); Ta = np.array(T)
        codes = X[:, Ta[:, 0]] | (X[:, Ta[:, 1]] << 1) | (X[:, Ta[:, 2]] << 2)
        isk = np.array([u in K for u in T])
        span = np.array([max(u) // b - min(u) // b for u in T])
        longi = np.flatnonzero(span >= 3)
        mono = (codes == 0) | (codes == 7)
        CL = codes[:, longi]
        for si, t in enumerate(T):
            if isk[si] or min(t) // b < 1 or max(t) // b > 2: continue
            res['seeds'] += 1
            keep = ~mono[:, si]
            C = codes[keep]
            pres = np.stack([(C == w).any(axis=0) for w in range(8)])
            oo = bool(pres[1:7].all())
            res['seeds_order_only_on_stretch'] += oo
            pl = pres[:, longi]
            imp_long = [T[longi[j]] for j in np.flatnonzero(~(pl[0] | pl[7]))]
            lost_long = [T[longi[j]] for j in np.flatnonzero(~pl[1:7].all(axis=0))]
            if imp_long and oo:
                res['seeds_with_long_implied'] += 1
                if len(res['examples']) < 10: res['examples'].append({'tpl': tpl, 't': t, 'implied_long': imp_long[:5]})
            if lost_long: res['seeds_with_long_lost'] += 1
    res['secs'] = round(time.time() - t0, 1)
    json.dump(res, open(outf, 'w'), indent=1, default=list)
    print(json.dumps({k: v for k, v in res.items() if k != 'examples'}), res['examples'][:3])

if __name__ == '__main__':
    main(int(sys.argv[1]), sys.argv[2])
