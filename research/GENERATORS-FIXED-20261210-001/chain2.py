"""Far making on repeating chains (faster): packed bitsets over states. Blocks of b names, a template of knots inside a
block and between consecutive blocks, L blocks with open ends. For a faithful chain, each unwritten triple t inside the
first two blocks: order-only iff every triple keeps each mixed word on some state where t is not one-colour; then t
makes every unwritten u with Mono(u) within Mono(t). Report the farthest block a made knot reaches."""
import json, random, sys, time
from itertools import combinations
import numpy as np

def all_states(K, n):
    S = np.arange(1 << n, dtype=np.int64)
    ok = np.ones(len(S), dtype=bool)
    for a, b, c in K:
        x = (S >> a) & 1; y = (S >> b) & 1; z = (S >> c) & 1
        ok &= ~((x == y) & (y == z))
    return S[ok]

def analyse(K, n, b, first_blocks=2):
    Ks = set(K)
    S = all_states(K, n)
    if len(S) == 0: return None
    bits = ((S[:, None] >> np.arange(n)) & 1).astype(np.uint8)
    T = list(combinations(range(n), 3))
    code = (bits[:, [t[0] for t in T]] | (bits[:, [t[1] for t in T]] << 1) | (bits[:, [t[2] for t in T]] << 2))
    knot = np.array([t in Ks for t in T])
    W = [np.packbits((code == c).T, axis=1) for c in range(8)]       # per word: triples x packed states
    has = np.stack([w.any(axis=1) for w in W])                        # 8 x triples
    if not has[1:7].all(): return {'faithful': False}
    if (has[0] | has[7])[knot].any(): return {'faithful': False}
    if not (has[0] & has[7])[~knot].all(): return {'faithful': False}
    mono = W[0] | W[7]
    unw = np.flatnonzero(~knot)
    Mu = mono[unw]
    out = {'faithful': True, 'states': int(len(S)), 'cands': 0, 'order_only': 0, 'far': -1, 'far_t': None, 'far_made': [], 'made_sizes': []}
    for j, i in enumerate(unw):
        t = T[i]
        if max(t) // b >= first_blocks: continue
        out['cands'] += 1
        notm = ~mono[i]
        if not all((W[c] & notm).any(axis=1).all() for c in range(1, 7)): continue
        out['order_only'] += 1
        inside = ~((Mu & notm).any(axis=1)); inside[j] = False
        made = [T[unw[k]] for k in np.flatnonzero(inside)]
        out['made_sizes'].append(len(made))
        if made:
            far = max(max(u) // b for u in made)
            if far > out['far']:
                out['far'], out['far_t'], out['far_made'] = far, t, made
    return out

def build(ti, tx, b, L):
    K = set()
    for i in range(L):
        for (x, y, z) in ti: K.add(tuple(sorted((i*b+x, i*b+y, i*b+z))))
        if i + 1 < L:
            for (x, y, z) in tx: K.add(tuple(sorted((i*b+x, i*b+y, i*b+z))))
    return sorted(K)

if __name__ == '__main__':
    seed = int(sys.argv[1]); trials = int(sys.argv[2]); L = int(sys.argv[3]); bs = [int(x) for x in sys.argv[4].split(',')]
    rng = random.Random(seed)
    res = []; t0 = time.time(); nf = 0; farh = {}
    for tr in range(trials):
        b = rng.choice(bs)
        inner = list(combinations(range(b), 3))
        cross = [t for t in combinations(range(2 * b), 3) if min(t) < b <= max(t)]
        ti = rng.sample(inner, rng.randint(0, min(2, len(inner))))
        tx = rng.sample(cross, rng.randint(1, 5))
        K = build(ti, tx, b, L)
        if len({v for k in K for v in k}) < b * L: continue
        r = analyse(K, b * L, b)
        if not r or not r['faithful']: continue
        nf += 1
        farh[r['far']] = farh.get(r['far'], 0) + 1
        if r['far'] >= 2:
            res.append({'b': b, 'L': L, 'in': ti, 'x': tx, 'far': r['far'], 't': r['far_t'], 'made': r['far_made'][:16], 'states': r['states']})
    print(json.dumps({'trials': trials, 'faithful': nf, 'farthest_block_hist': {str(k): v for k, v in sorted(farh.items())}, 'secs': round(time.time() - t0, 1)}))
    for x in sorted(res, key=lambda x: -x['far'])[:10]: print(json.dumps(x))
