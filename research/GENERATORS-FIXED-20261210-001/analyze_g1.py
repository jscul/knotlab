"""Summarise census_tr outputs: carrying templates, and among them streams (the copies along the endless chain fall into
groups of bounded size: the largest group of the union of the far set over m shifts is the same at m = 6 and m = 12)
and fuses (one group growing with m); three-part or not (on four blocks)."""
import json, sys, collections
from tp_check import three_part
from chain2 import build

def groups(tr):
    sets = [set(u) for u in tr]; seen = [False] * len(sets); out = []
    for s in range(len(sets)):
        if seen[s]: continue
        seen[s] = True; st = [s]; c = 0
        while st:
            u = st.pop(); c += 1
            for v in range(len(sets)):
                if not seen[v] and sets[u] & sets[v]: seen[v] = True; st.append(v)
        out.append(c)
    return sorted(out, reverse=True)

def shifted_union(far, b, m):
    return sorted({tuple(x + b * k for x in u) for u in far for k in range(m + 1)})

def classify(c, b):
    g6 = groups(shifted_union(c['far'], b, 6)); g12 = groups(shifted_union(c['far'], b, 12))
    return 'stream' if g12[0] == g6[0] else 'fuse', g6[0], g12[0], len(g12)

if __name__ == '__main__':
    heads = []; rows = []
    for f in sys.argv[1:]:
        L = [json.loads(l) for l in open(f)]
        heads.append(L[0]); rows += L[1:]
    tot = collections.Counter()
    for h in heads:
        for k in ('distinct', 'extends', 'faithful', 'carrying'): tot[k] += h[k]
    kinds = collections.Counter(); out = []
    for r in rows:
        tp = three_part(build([tuple(x) for x in r['in']], [tuple(x) for x in r['x']], r['b'], 4), 4 * r['b'])
        ks = set()
        for c in r['carriers']:
            if c['far_count'] > 12: c_far = None
            k, g6, g12, ng = classify(c, r['b']); ks.add(k)
        kind = 'stream' if 'stream' in ks else 'fuse'
        kinds[(r['b'], kind, tp)] += 1
        out.append({'b': r['b'], 'x': r['x'], 'in': r['in'], 'kind': kind, 'three_part': tp,
                    'seeds': [(c['t'], c['far_count'], c['period']) for c in r['carriers']][:4]})
    print(json.dumps({'totals': dict(tot), 'by_block_kind_threepart': {str(k): v for k, v in sorted(kinds.items())}}))
    for o in out:
        if o['kind'] == 'stream': print(json.dumps(o))
