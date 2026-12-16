"""Claim 1, exhaustively: for every table with full one-letter erasures on N names
(N = 3, 4, 5), every pair of payers and q in {4, 6}:
  (a) the definitional payment (join with the incoming table, forget the payers)
      equals the two-filling identity (1);
  (b) the successor always has full one-letter erasures and some allowed word;
  (c) the payment passes K1-K3 exactly when two missing words differ on exactly
      that pair of names.
Also records the same comparisons for q = 2 (where (1) is stated with y in {01,10})."""
import json, sys, time
from itertools import combinations
import numpy as np
import rlaw

def batch_pay(Hb, n, ia, ib, IN):
    idx = rlaw.old_index(n, ia, ib)
    allowed_old = ~Hb[:, idx]                 # (R, S, 2, 2)
    q = IN.shape[2].bit_length() - 1
    R, S = Hb.shape[0], idx.shape[0]
    allowed_new = np.zeros((R, 1 << q, S), dtype=bool)
    for pa in (0, 1):
        for pb in (0, 1):
            allowed_new |= IN[pa, pb][None, :, None] & allowed_old[:, None, :, pa, pb]
    return (~allowed_new).reshape(R, -1)

def batch_formula(Hb, n, ia, ib, q):
    idx = rlaw.old_index(n, ia, ib)
    Hs = Hb[:, idx]
    ev = Hs[:, :, 0, 0] & Hs[:, :, 1, 1]
    od = Hs[:, :, 0, 1] & Hs[:, :, 1, 0]
    ys = np.arange(1 << q)
    py = np.array([bin(int(y)).count('1') & 1 for y in ys])
    mixed = (ys != 0) & (ys != (1 << q) - 1)
    new = np.where((py == 1)[None, :, None], ev[:, None, :], od[:, None, :]) & mixed[None, :, None]
    return new.reshape(Hb.shape[0], -1)

def batch_k2(Hb, n):
    ok = np.ones(Hb.shape[0], dtype=bool)
    w = np.arange(1 << n)
    for i in range(n):
        ok &= ~np.any(Hb & Hb[:, w ^ (1 << i)], axis=1)
    return ok

def run(N, q, tables):
    n = N
    Hb = np.array([[(h >> w) & 1 for w in range(1 << n)] for h in tables], dtype=bool)
    IN = rlaw.incoming(q)
    res = dict(N=N, q=q, tables=len(tables), pairs=0, formula_equal=0,
               successor_k2=0, successor_has_allowed=0, legal=0, legal_iff_two_words=0)
    for ia, ib in combinations(range(n), 2):
        new = batch_pay(Hb, n, ia, ib, IN)
        nn = n - 2 + q
        res['pairs'] += len(tables)
        if q % 2 == 0:
            f = batch_formula(Hb, n, ia, ib, q)
            res['formula_equal'] += int(np.sum(np.all(new == f, axis=1)))
        k2ok = batch_k2(new, nn)
        res['successor_k2'] += int(k2ok.sum())
        res['successor_has_allowed'] += int((~np.all(new, axis=1)).sum())
        legal = np.any(new, axis=1) & k2ok & ~np.all(new, axis=1)
        res['legal'] += int(legal.sum())
        idx = rlaw.old_index(n, ia, ib)
        Hs = Hb[:, idx]
        two = np.any((Hs[:, :, 0, 0] & Hs[:, :, 1, 1]) | (Hs[:, :, 0, 1] & Hs[:, :, 1, 0]), axis=1)
        res['legal_iff_two_words'] += int(np.sum(legal == two))
    return res

if __name__ == '__main__':
    out = []
    t0 = time.time()
    Ns = [3, 4] if '--pilot' in sys.argv else [3, 4, 5]
    for N in Ns:
        tables = rlaw.k2_tables(N)
        for q in (2, 4, 6):
            r = run(N, q, tables)
            r['seconds'] = round(time.time() - t0, 2)
            out.append(r)
            print(r, file=sys.stderr, flush=True)
    print(json.dumps(out, indent=1))
