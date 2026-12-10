"""Referee's own census of repeating-chain templates (same drawing rule as census_tr.py, re-typed; own reading).
For each distinct template: extends both ways; faithful on windows of three blocks; faithful at every span (gap classes
of boolean transfer powers); for every unwritten seed t inside blocks 0-1 the forward reachable block-state sets r_k,
implied triples per window until r_k repeats; carrying = no lost mixed word at any step and some triple implied in a
window of the periodic part."""
import json, random, sys, time
from itertools import combinations, product
from multiprocessing import Pool
import numpy as np

def draw(seed, trials, bs, maxx):
    rng = random.Random(seed); seen = set(); out = []
    for tr in range(trials):
        b = rng.choice(bs)
        inner = sorted(rng.sample(list(combinations(range(b), 3)), rng.randint(0, min(2, len(list(combinations(range(b), 3)))))))
        cross = sorted(rng.sample([t for t in combinations(range(2 * b), 3) if min(t) < b <= max(t)], rng.randint(1, maxx)))
        key = (b, tuple(inner), tuple(cross))
        if key in seen: continue
        seen.add(key); out.append(key)
    return out

def nae_mask(states_bits, knots):
    ok = np.ones(len(states_bits), dtype=bool)
    for x, y, z in knots:
        ok &= ~((states_bits[:, x] == states_bits[:, y]) & (states_bits[:, y] == states_bits[:, z]))
    return ok

def bool_powers(M):
    P = [np.eye(len(M), dtype=bool)]; seen = {P[0].tobytes(): 0}
    while True:
        nx = (P[-1].astype(np.int32) @ M.astype(np.int32)) > 0
        k = nx.tobytes()
        if k in seen: return P, seen[k], len(P) - seen[k]
        seen[k] = len(P); P.append(nx)

def presence(codes):
    """codes: (rows x cols) uint8 in 0..7 -> (8 x cols) bool"""
    return np.stack([(codes == c).any(axis=0) for c in range(8)]) if len(codes) else np.zeros((8, codes.shape[1]), bool)

def read(tpl):
    b, inner, cross = tpl
    allb = np.array(list(product((0, 1), repeat=b)), dtype=np.uint8)
    B = allb[nae_mask(allb, inner)]
    nb = len(B)
    res = {'tpl': [b, [list(k) for k in inner], [list(k) for k in cross]], 'nb': nb}
    if nb == 0: res['extends'] = False; return res
    pairs = np.concatenate([np.repeat(B, nb, axis=0), np.tile(B, (nb, 1))], axis=1)
    M = nae_mask(pairs, cross).reshape(nb, nb)
    res['extends'] = bool(M.any(axis=1).all() and M.any(axis=0).all())
    if not res['extends']: return res
    # windows of three blocks
    ia, ic, id_ = np.nonzero(M[:, :, None] & M[None, :, :])
    Wb = np.concatenate([B[ia], B[ic], B[id_]], axis=1)          # nw x 3b
    n = 3 * b
    T = list(combinations(range(n), 3)); Ta = np.array(T)
    codes = Wb[:, Ta[:, 0]] | (Wb[:, Ta[:, 1]] << 1) | (Wb[:, Ta[:, 2]] << 2)
    K = set()
    for i in range(3):
        for k in inner: K.add(tuple(sorted(i * b + v for v in k)))
    for i in range(2):
        for k in cross: K.add(tuple(sorted(i * b + v for v in k)))
    isk = np.array([t in K for t in T])
    pr = presence(codes)
    mixed_all = pr[1:7].all(axis=0)
    mono_any = pr[0] | pr[7]; mono_both = pr[0] & pr[7]
    f3 = bool(mixed_all.all() and not mono_any[isk].any() and mono_both[~isk].all())
    res['faithful3'] = f3
    if not f3: return res
    # faithful at every span: two-block triples at gap d and three-block triples at gaps (d1, d2), d classes
    P, idx, per = bool_powers(M)
    def pw(d): return P[d] if d < len(P) else P[idx + (d - idx) % per]
    Dset = set(range(1, len(P) + 2 * per + 1))
    bad_far = []
    for d in sorted(Dset):
        if d <= 2: continue  # inside windows of three blocks
        ia2, ic2 = np.nonzero(pw(d))
        for side in (0, 1):
            for pair in combinations(range(b), 2):
                for l in range(b):
                    if side == 0:
                        c = B[ia2][:, pair[0]] | (B[ia2][:, pair[1]] << 1) | (B[ic2][:, l] << 2)
                    else:
                        c = B[ia2][:, l] | (B[ic2][:, pair[0]] << 1) | (B[ic2][:, pair[1]] << 2)
                    if len(np.unique(c)) != 8: bad_far.append(('2blk', d, side, pair, l))
    for d1 in sorted(Dset):
        for d2 in sorted(Dset):
            if d1 + d2 <= 2: continue
            m = pw(d1)[:, :, None] & pw(d2)[None, :, :]
            a1, c1, e1 = np.nonzero(m)
            X, Y, Z = B[a1], B[c1], B[e1]
            for l1, l2, l3 in product(range(b), repeat=3):
                if d1 == 1 and d2 == 1: continue
                c = X[:, l1] | (Y[:, l2] << 1) | (Z[:, l3] << 2)
                if len(np.unique(c)) != 8: bad_far.append(('3blk', d1, d2, l1, l2, l3)); break
            if len(bad_far) > 5: break
        if len(bad_far) > 5: break
    res['faithful_every_span'] = not bad_far
    res['far_bad_examples'] = [str(x) for x in bad_far[:3]]
    res['power_index'] = idx; res['power_period'] = per
    # seeds
    carriers = []
    nseeds = 0; noo = 0
    for si, t in enumerate(T):
        if isk[si] or max(t) >= 2 * b: continue
        nseeds += 1
        notm = ~((codes[:, si] == 0) | (codes[:, si] == 7))
        # step 0: windows (blocks 0..2) with t not mono
        steps = []
        def step_read(sel, k):
            pr0 = presence(codes[sel])
            lost = not pr0[1:7].all()
            imp = ~(pr0[0] | pr0[7]) & ~isk
            return lost, imp
        lost0, imp0 = step_read(notm, 0)
        imp0 = imp0.copy(); imp0[si] = False
        # r_1: states of block 1 in windows with t not mono (all windows' middle states) -> forward
        r = np.zeros(nb, bool); r[np.unique(ic[notm])] = True
        seen = {}; k = 1; seq = []
        while True:
            key = r.tobytes()
            if key in seen: break
            seen[key] = k
            sel = r[ia]
            seq.append(step_read(sel, k))
            r = (r.astype(np.int32) @ M.astype(np.int32)) > 0
            k += 1
        start = seen[r.tobytes()]
        if lost0 or any(s[0] for s in seq): continue
        noo += 1
        far = np.zeros(len(T), bool)
        for s in seq[start - 1:]: far |= s[1]
        if far.any():
            carriers.append({'t': list(t), 'far': [list(T[j]) for j in np.flatnonzero(far)], 'r_from': start, 'r_period': k - start})
    res['seeds'] = nseeds; res['order_only_seeds'] = noo; res['carriers'] = carriers
    return res

if __name__ == '__main__':
    seed, trials, bs, maxx = int(sys.argv[1]), int(sys.argv[2]), [int(x) for x in sys.argv[3].split(',')], int(sys.argv[4])
    outf = sys.argv[5]; procs = int(sys.argv[6]) if len(sys.argv) > 6 else 2
    t0 = time.time()
    tpls = draw(seed, trials, bs, maxx)
    with Pool(procs) as pool:
        rows = pool.map(read, tpls, chunksize=50)
    tally = {'distinct': len(rows), 'extends': sum(1 for r in rows if r.get('extends')),
             'faithful3': sum(1 for r in rows if r.get('faithful3')),
             'faithful_every_span': sum(1 for r in rows if r.get('faithful_every_span')),
             'carrying': sum(1 for r in rows if r.get('carriers')),
             'carrying_and_faithful_every_span': sum(1 for r in rows if r.get('carriers') and r.get('faithful_every_span'))}
    with open(outf, 'w') as f:
        f.write(json.dumps({'seed': seed, 'trials': trials, **tally, 'secs': round(time.time() - t0, 1)}) + '\n')
        for r in rows:
            if r.get('carriers') or (r.get('faithful3') and not r.get('faithful_every_span')):
                f.write(json.dumps(r) + '\n')
    print(json.dumps(tally), round(time.time() - t0, 1))
