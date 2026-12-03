"""exchange.py: every exchange of one knot at height 2.  TIED-COPIES-20261203-001.

From the plain stage R^2, remove one knot and add one triple (one distinction per group) not already a knot: every such
exchange.  The added triple lies on the losing copy's own blocks ("same copy"), on another copy's blocks ("other copy")
or on no copy's blocks ("no copy").  Each stage is read: top bound, the losing copy's crossing bound, strict; for the
strict ones the registered gate and the work graph's groups.
Usage: exchange.py PATTERN"""
import sys, itertools, json, collections, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tied, controls

if __name__ == '__main__':
    name = sys.argv[1]
    T = tied.PATTERNS[name]; h = 2; nT = len(T)
    laws, n = controls.stage(T, h); side = 3 ** h
    cr = tied.plain_crossings(T, h); L = set(laws)
    def blocks(t):
        return tuple(x // 3 for x in t)
    copy_blocks = {blocks(laws[c * nT]): c for c in range(nT)}
    stats = collections.Counter(); strict = []; t0 = time.time()
    for i, rem in enumerate(laws):
        base = [l for l in laws if l != rem]
        for add in itertools.product(range(side), range(side, 2 * side), range(2 * side, 3 * side)):
            if add in L:
                continue
            kind = 'same copy' if blocks(add) == blocks(rem) else ('other copy' if blocks(add) in copy_blocks else 'no copy')
            tw = tied.Tower(base + [add], h, cr); r = tw.read()
            own = tw.bound(tw.lits(1, cr[1][i // nT]), tw.sel)
            stats[(kind, r['top bound'], own, r['strict'])] += 1
            if r['strict']:
                ns = tw.need_sets()
                strict.append({'removed': rem, 'added': add, 'kind': kind, 'faithful': tied.faithful(base + [add], n),
                               'groups': sorted(len(c) for c in tied.components(len(laws), [N for _, N in ns if N]))})
    rows = [{'kind': k[0], 'top bound': k[1], "losing copy's crossing bound": k[2], 'strict': k[3], 'exchanges': v}
            for k, v in sorted(stats.items())]
    for r in rows:
        print(r)
    print('strict:', collections.Counter((s['kind'], s['faithful'], tuple(s['groups'])) for s in strict))
    print(round(time.time() - t0, 1), 's')
    json.dump({'pattern': name, 'counts': rows, 'strict exchanges': strict}, open(HERE / f'out/exchange_{name}.json', 'w'), indent=1)
