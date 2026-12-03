"""joined.py: a strict height-2 stage with knots joining two pairs, read closely and grown one height.  TIED-COPIES-20261203-001.

For a sample of near.py that is strict (and, if asked, passes the gate): the registered gate replayed; the bound triples
of layer-1 readings (one per group, 27); the allowed-state readings for every copy and every pair against the rest
(apart.py's split, |shared| <= 14); then height 3 by the copying law and by the written substitution (height3.py),
each read for strictness, groups and the gate.
Usage: joined.py NEAR_JSON ROW [ROW ...]"""
import sys, itertools, json
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tied, controls, height3, apart

if __name__ == '__main__':
    src = sys.argv[1]; rows_ = [int(a) for a in sys.argv[2:]]
    d = json.load(open(src)); T = tied.PATTERNS[d['pattern']]; nT = len(T)
    laws, n = controls.stage(T, 2)
    out = []
    for ri in rows_:
        K = [tuple(k) for k in d['rows'][ri]['knots list']]
        res = {'row': ri, 'knots': len(K)}
        res['gate'] = tied.faithful(K, 27)
        tw = tied.Tower(K, 2, tied.plain_crossings(T, 2)); r = tw.read(); res['strict'] = r['strict']
        trip = [(a, b, c) for a in range(3) for b in range(3, 6) for c in range(6, 9)]
        res['bound reading triples at layer 1'] = [list(t) for t in trip if tw.bound(tw.lits(1, t), tw.sel)]
        def blocks(t):
            return tuple(sorted(x // 3 for x in t))
        cb = [blocks(laws[c * nT]) for c in range(nT)]
        res['knots on no copy'] = [list(k) for k in K if blocks(k) not in cb]
        sp = {}
        for c in range(nT):
            S = [i for i, k in enumerate(K) if blocks(k) == cb[c]]
            sp[f'copy {list(T[c])}'] = apart.split(K, S)
        prs = [(i, j) for i, j in itertools.combinations(range(nT), 2) if T[i][:2] == T[j][:2]]
        for (a, b) in prs:
            S = [i for i, k in enumerate(K) if blocks(k) in (cb[a], cb[b])]
            sp[f'pair {list(T[a])} {list(T[b])}'] = apart.split(K, S)
        res['splits'] = sp
        for how in ('copy', 'write'):
            K3 = height3.grow(T, K, how)
            res[f'height 3, {how}'] = height3.read3(T, K, K3, True)
            res[f'height 3, {how}'].pop('crossings', None)
        out.append(res)
        print(json.dumps({k: v for k, v in res.items() if k != 'splits'}))
        for k, v in sp.items():
            print('  ', k, v)
    json.dump(out, open(HERE / f'out/joined_{Path(src).stem}.json', 'w'), indent=1)
