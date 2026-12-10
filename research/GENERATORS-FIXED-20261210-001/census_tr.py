"""Census of repeating chain templates read directly on the two-way endless chain (transfer windows of three blocks).
Per template: inner knots 0-2 in a block of b names, 1-6 knots between consecutive blocks, drawn uniformly (seeded).
Kept when every block state extends both ways and the medium is faithful on windows (non-knot triples all eight words,
knots six). Each unwritten triple t inside the window's first two blocks is a seed: R_k (windows reachable with t not
one-colour) followed until it repeats; t carries when some triple is implied in every window of the repeating part and
nothing is lost at any k; the far implied set is the union over the repeating part of triples that do not touch blocks
0-1's seed position... (triples implied at k >= 1 in window coordinates, i.e. at every distance)."""
import json, random, sys, time
from itertools import combinations, product
import numpy as np

def template_read(b, inner, cross, W=3):
    ok = lambda a, ks: all(not (a[x] == a[y] == a[z]) for x, y, z in ks)
    blocks = [a for a in product((0, 1), repeat=b) if ok(a, inner)]
    nb = len(blocks)
    if nb == 0: return None
    pair = np.array([[ok(a + c, cross) for c in blocks] for a in blocks])      # nb x nb
    if not pair.any(axis=1).all() or not pair.any(axis=0).all(): return {'extends': False}
    valid = pair[:, :, None] & pair[None, :, :]                                   # windows of three blocks
    idx = np.argwhere(valid)
    B = np.array(blocks, dtype=np.uint8)
    bits = np.concatenate([B[idx[:, 0]], B[idx[:, 1]], B[idx[:, 2]]], axis=1)   # windows x 3b
    n = W * b
    T = list(combinations(range(n), 3))
    code = bits[:, [t[0] for t in T]] | (bits[:, [t[1] for t in T]] << 1) | (bits[:, [t[2] for t in T]] << 2)
    knots = set()
    for i in range(W):
        for k in inner: knots.add(tuple(sorted(i * b + v for v in k)))
        if i + 1 < W:
            for k in cross: knots.add(tuple(sorted(i * b + v for v in k)))
    isk = np.array([t in knots for t in T])
    pres = np.stack([(code == c).any(axis=0) for c in range(8)])
    if not pres[1:7].all() or (pres[0] | pres[7])[isk].any() or not (pres[0] & pres[7])[~isk].all():
        return {'extends': True, 'faithful': False}
    mono = (code == 0) | (code == 7)
    # successor on window index: (i1,i2,i3) -> any (i2,i3,i4)
    pos = {tuple(w): j for j, w in enumerate(idx)}
    res = {'extends': True, 'faithful': True, 'windows': int(len(idx)), 'seeds': 0, 'order_only': 0, 'carriers': []}
    for si, t in enumerate(T):
        if isk[si] or max(t) >= 2 * b: continue
        res['seeds'] += 1
        R = np.zeros(valid.shape, dtype=bool); R[tuple(idx.T)] = ~mono[:, si]
        seen = {}; k = 0; steps = []
        while True:
            key = R.tobytes()
            if key in seen: break
            seen[key] = k
            m = R[tuple(idx.T)]
            lost = not all((code[m] == c).any(axis=0).all() for c in range(1, 7))
            impl = ~(mono[m].any(axis=0)) & ~isk
            impl[si] = False if k == 0 else impl[si]
            steps.append((lost, impl))
            nxt = valid & R.any(axis=0)[:, :, None]
            R = nxt; k += 1
        start = seen[R.tobytes()]
        if any(s[0] for s in steps): continue
        res['order_only'] += 1
        far = np.zeros(len(T), dtype=bool)
        for s in steps[start:]: far |= s[1]
        if start == 0: far &= np.array([not (u == t) for u in T])
        if far.any():
            res['carriers'].append({'t': t, 'far': [T[j] for j in np.flatnonzero(far)], 'period_from': start, 'period': k - start})
    return res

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

if __name__ == '__main__':
    seed, trials, bs, maxx = int(sys.argv[1]), int(sys.argv[2]), [int(x) for x in sys.argv[3].split(',')], int(sys.argv[4])
    rng = random.Random(seed); t0 = time.time(); seen = set(); tally = {'distinct': 0, 'extends': 0, 'faithful': 0, 'carrying': 0}
    out = []
    for tr in range(trials):
        b = rng.choice(bs)
        inner = sorted(rng.sample(list(combinations(range(b), 3)), rng.randint(0, min(2, len(list(combinations(range(b), 3)))))))
        cross = sorted(rng.sample([t for t in combinations(range(2 * b), 3) if min(t) < b <= max(t)], rng.randint(1, maxx)))
        key = (b, tuple(inner), tuple(cross))
        if key in seen: continue
        seen.add(key); tally['distinct'] += 1
        names = {v for k in inner for v in k} | {v % b for k in cross for v in k}
        r = template_read(b, inner, cross)
        if not r or not r.get('extends'): continue
        tally['extends'] += 1
        if not r.get('faithful'): continue
        tally['faithful'] += 1
        if r['carriers']:
            tally['carrying'] += 1
            out.append({'b': b, 'in': inner, 'x': cross, 'windows': r['windows'], 'order_only_seeds': r['order_only'], 'seeds': r['seeds'],
                        'carriers': [{'t': c['t'], 'far_count': len(c['far']), 'far_groups': groups(c['far']), 'far': c['far'][:12], 'period': c['period']} for c in r['carriers']]})
    print(json.dumps({'seed': seed, 'trials': trials, 'b': bs, 'max_cross': maxx, **tally, 'secs': round(time.time() - t0, 1)}))
    for o in out: print(json.dumps(o))
