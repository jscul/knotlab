"""Classify each unwritten triple t of a faithful stage S by Lemma 3: structural (S + t leaves no state or removes a
mixed word somewhere) or order-only (S + t only forces some unwritten triples' six words; S + t + those is faithful).
For order-only t, the made set = unwritten triples u (u != t) whose one-colour states all have t one-colour.
Also: whether the made set (with t) is a three-part set of the stage's split."""
import json, sys, time
from itertools import combinations
import numpy as np
from making import states_sat

NAE = [1, 2, 3, 4, 5, 6]

def classify(K, n, split=None):
    K = [tuple(sorted(k)) for k in K]; Ks = set(K)
    S, capped = states_sat(K, n)
    S = np.concatenate([S, S ^ ((1 << n) - 1)])
    bits = ((S[:, None] >> np.arange(n)) & 1).astype(np.uint8)
    T = list(combinations(range(n), 3)); Ti = {t: i for i, t in enumerate(T)}
    code = (bits[:, [t[0] for t in T]] | (bits[:, [t[1] for t in T]] << 1) | (bits[:, [t[2] for t in T]] << 2))
    mono = (code == 0) | (code == 7)
    knot = np.array([t in Ks for t in T])
    unw = np.flatnonzero(~knot)
    res = []
    for i in unw:
        keep = ~mono[:, i]
        if not keep.any():
            res.append((T[i], 'no state', 0)); continue
        C = code[keep]
        pres = np.zeros((8, len(T)), dtype=bool)
        for c in range(8):
            pres[c] = (C == c).any(axis=0)
        mixed_ok = pres[NAE].all(axis=0)
        if not mixed_ok.all():
            res.append((T[i], 'structural', 0)); continue
        madeu = ~(pres[0] | pres[7]) & ~knot
        madeu[i] = False
        res.append((T[i], 'order-only', int(madeu.sum())))
    return res, int(len(S)), capped

def crossing(t, split):
    return len({split[v] for v in t}) == 3

if __name__ == '__main__':
    d = json.load(open(sys.argv[1])); n = d['n']
    sp = json.load(open(sys.argv[2]))['splits'] if len(sys.argv) > 2 and sys.argv[2] != '-' else None
    lim = int(sys.argv[3]) if len(sys.argv) > 3 else 25
    out = []
    for j, K in enumerate(d['stages'][:lim]):
        t0 = time.time()
        res, ns, capped = classify(K, n)
        split = sp[j]['split'] if sp and sp[j]['missing_knots'] == 0 else None
        rec = {'n': n, 'member': j, 'knots': len(K), 'states': ns, 'three_part': split is not None,
               'structural': sum(1 for r in res if r[1] != 'order-only'),
               'order_only': sum(1 for r in res if r[1] == 'order-only')}
        oo = [r for r in res if r[1] == 'order-only']
        if split:
            rec['order_only_crossing'] = sum(1 for r in oo if crossing(r[0], split))
            rec['structural_crossing'] = sum(1 for r in res if r[1] != 'order-only' and crossing(r[0], split))
        sizes = [r[2] for r in oo]
        rec['made_hist'] = {str(k): int(v) for k, v in zip(*np.unique(sizes, return_counts=True))} if sizes else {}
        rec['made_max'] = max(sizes) if sizes else None
        rec['secs'] = round(time.time() - t0, 2)
        out.append(rec); print(json.dumps(rec), flush=True)
