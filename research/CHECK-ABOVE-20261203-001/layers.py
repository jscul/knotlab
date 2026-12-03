"""layers.py: what the finished layers are.  CHECK-ABOVE-20261203-001.

For every thinned finished stage in the given outputs (and the plain stage P6^2 for comparison), exact:
- beneath each crossing: its knots, its cover class (up to exchanging members inside each block), whether those knots
  bind the crossing alone, and whether every one of them is needed for that;
- which crossings are bound only jointly (by knots beneath two or more crossings sharing blocks);
- copies the rest never restricts (A348's one-way reading, `apart.split`; a copy is the knots on one crossing's blocks);
- unions of the two copies on a pair of crossings sharing two blocks, the same reading;
- shared-pair components and work groups (knots joined when they lie in one need set of a crossing);
- whether any two finished layers are the same up to exchanging members inside blocks (same cover classes in the
  same places is necessary; by name is read exactly).
Usage: layers.py FILE.json [FILE.json ...]"""
import sys, json, itertools, collections
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
_argv = sys.argv[:]
import above as A, grow as G
import tied, apart
import heldtie as H
sys.argv = _argv
CB = [tuple(sorted(u)) for u in A.P6]


def binds_alone(K, u):
    S = [t for t in K if A.blocks_of(t) == u]
    if not S:
        return False, []
    tw = tied.Tower(S, 2, {1: A.P6}); act = tw.sel
    if not tw.bound(tw.lits(1, u), act):
        return False, []
    need = [not tw.bound(tw.lits(1, u), act[:i] + act[i + 1:]) for i in range(len(S))]
    return True, need


def describe(K):
    K = [tuple(k) for k in K]; out = {'knots': len(K)}
    rows = []
    for u in CB:
        S_idx = [i for i, t in enumerate(K) if A.blocks_of(t) == u]
        alone, need = binds_alone(K, u)
        sp = apart.split(K, S_idx) if S_idx and len(S_idx) < len(K) else {}
        rows.append({'crossing': u, 'knots': len(S_idx), 'class': str(G.cover_class(K, u)), 'binds alone': alone,
                     'every knot needed alone': bool(alone and all(need)),
                     'rest never restricts it': sp.get('T does not reach S'), 'it never restricts the rest':
                     sp.get('S does not reach T'), 'shared': sp.get('shared')})
    out['crossings'] = rows
    pairs = []
    for a, b in [(0, 3), (1, 4), (2, 5)]:
        S_idx = [i for i, t in enumerate(K) if A.blocks_of(t) in (CB[a], CB[b])]
        sp = apart.split(K, S_idx) if S_idx and len(S_idx) < len(K) else {}
        pairs.append({'crossings': (CB[a], CB[b]), 'rest never restricts it': sp.get('T does not reach S'),
                      'shared': sp.get('shared')})
    out['pairs of copies'] = pairs
    out['shared-pair components'] = H.components(K)
    tw = tied.Tower(K, 2, {1: A.P6}); ns = tw.need_sets()
    out['work groups'] = sorted(len(c) for c in tied.components(len(K), [M for _, M in ns if M]))
    return out


if __name__ == '__main__':
    res = {'plain': describe(H.LAWS)}; seen = {}
    print('plain', [(r['knots'], r['binds alone'], r['rest never restricts it']) for r in res['plain']['crossings']])
    for f in sys.argv[1:]:
        d = json.load(open(f))
        for r in d['rows']:
            if r['stop'] not in ('finished', 'bound') or not r.get('thinned', {}).get('strict'):
                continue
            key = f'{Path(f).stem}#{r["run"]}'; T = r['thinned list']
            res[key] = describe(T)
            name = tuple(sorted(tuple(k) for k in T))
            res[key]['same by name as'] = seen.get(name); seen.setdefault(name, key)
            c = res[key]['crossings']
            print(key, len(T), 'alone', sum(x['binds alone'] for x in c), 'copies unrestricted',
                  sum(bool(x['rest never restricts it']) for x in c), 'pairs unrestricted',
                  sum(bool(x['rest never restricts it']) for x in res[key]['pairs of copies']),
                  'components', res[key]['shared-pair components'], 'work', res[key]['work groups'], flush=True)
    (HERE / 'out' / 'layers.json').write_text(json.dumps(res, indent=1, default=str))
