"""Ticket A, referee's own route: EVERY division of the living names (no symmetry reduction), exact rank over Q
capped at 5, distinct-row counts, pairings of four names at thresholds 2, 3, 4.

Rank certificate: rank mod a prime of a random 24x24 submatrix is a lower bound for the rank over Q; a division whose
certificate reaches 5 is rank >= 5.  Every other division gets the full table, deduplicated, and an exact
fraction-free (Bareiss) elimination in integers, capped at 5 pivots (entries stay minors of size <= 6 of a 0/1 matrix).
"""
import sys, json, time, itertools, random
import numpy as np
from rlib import law, replay, living, bitmap, law_net

PS = 32749
INV = np.zeros(PS, dtype=np.int64)
INV[1:] = [pow(a, PS - 2, PS) for a in range(1, PS)]


def batched_rank_ge5(Mb):
    """Mb: (B,K,L) int64 0/1.  True where rank mod PS >= 5."""
    A = Mb.astype(np.int64) % PS
    B, K, L = A.shape
    found = np.ones(B, dtype=bool)
    ar = np.arange(B)
    for t in range(5):
        nz = (A != 0).reshape(B, -1)
        has = nz.any(axis=1)
        found &= has
        flat = nz.argmax(axis=1)
        r, c = flat // L, flat % L
        piv = A[ar, r, c]
        inv = INV[piv]
        prow = A[ar, r, :]                                  # (B,L)
        f = (A[:, :, c][ar, :, ar] if False else A[ar[:, None], np.arange(K)[None, :], c[:, None]])  # (B,K)
        f = (f * inv[:, None]) % PS
        A = (A - (f[:, :, None] * prow[:, None, :]) % PS) % PS
        A[ar, r, :] = 0
    return found


def bareiss_rank(M, cap=5):
    A = M.astype(np.int64).copy()
    R, C = A.shape
    prev = 1
    rank = 0
    rows = np.arange(R)
    for k in range(min(R, C)):
        sub = A[k:, k:]
        nz = np.argwhere(sub != 0)
        if len(nz) == 0:
            break
        i, j = nz[0][0] + k, nz[0][1] + k
        A[[k, i]] = A[[i, k]]
        A[:, [k, j]] = A[:, [j, k]]
        piv = A[k, k]
        rest = A[k + 1:, k + 1:]
        num = piv * rest - np.outer(A[k + 1:, k], A[k, k + 1:])
        assert (num % prev == 0).all()
        A[k + 1:, k + 1:] = num // prev
        A[k + 1:, k] = 0
        prev = piv
        rank += 1
        if rank > cap - 1 and rank >= cap:
            return cap
    return rank


def full_table(bm, n, D):
    inD = [k for k in range(n) if D >> k & 1]
    out = [k for k in range(n) if not D >> k & 1]
    t = bm.reshape((2,) * n).transpose([n - 1 - k for k in reversed(inD)] + [n - 1 - k for k in reversed(out)])
    return np.ascontiguousarray(t).reshape(1 << len(inD), 1 << len(out))


def dedupe(M):
    M = np.unique(M, axis=0)
    M = np.unique(M, axis=1)
    return M


def survey(bm, n, rng, batch=4096, K=24, L=24, cap=5, allowed=False):
    if allowed:
        bm = (1 - bm).astype(np.uint8)
    full = (1 << n) - 1
    Ds = np.arange(1, 1 << (n - 1), dtype=np.int64)          # side not containing name n-1
    cert = np.zeros(len(Ds), dtype=bool)
    for s in range(0, len(Ds), batch):
        Db = Ds[s:s + batch]
        B = len(Db)
        r = rng.integers(0, 1 << n, size=(B, K), dtype=np.int64) & Db[:, None]
        c = rng.integers(0, 1 << n, size=(B, L), dtype=np.int64) & (full ^ Db)[:, None]
        Mb = bm[r[:, :, None] | c[:, None, :]]
        cert[s:s + B] = batched_rank_ge5(Mb)
    ranks = {}
    rows_info = {}
    for D in Ds[~cert]:
        D = int(D)
        M = full_table(bm, n, D)
        Md = dedupe(M)
        rk = bareiss_rank(Md, cap)
        ranks[D] = rk
        if rk <= 2:
            nzr = Md[Md.any(axis=1)]
            nzc = Md[:, Md.any(axis=0)]
            rows_info[D] = (np.unique(nzr, axis=0).shape[0], np.unique(nzc, axis=1).shape[1])  # (distinct nonzero rows, distinct nonzero columns); fixed after the first runs, which printed the row count twice
    hist = {}
    for rk in ranks.values():
        hist[rk] = hist.get(rk, 0) + 1
    hist[5] = hist.get(5, 0) + int(cert.sum())
    return ranks, rows_info, dict(sorted(hist.items())), int((~cert).sum())


def pairings(ranks, n, thr):
    splits = [D for D, rk in ranks.items() if rk <= thr]
    h = {0: 0, 1: 0, 2: 0, 3: 0}
    ex2 = []
    for quad in itertools.combinations(range(n), 4):
        got = set()
        qm = sum(1 << k for k in quad)
        for D in splits:
            s = D & qm
            if bin(s).count('1') == 2:
                a = quad[0]
                side = s if (s >> a & 1) else qm ^ s
                got.add(side)
        h[len(got)] += 1
        if len(got) == 2 and len(ex2) < 3:
            ex2.append(quad)
    return h, ex2


if __name__ == '__main__':
    import ast
    pairs = ast.literal_eval(sys.argv[1])
    allowed = len(sys.argv) > 2 and sys.argv[2] == 'allowed'
    t0 = time.time()
    h = replay(pairs)
    names = living(h); n = len(names)
    bm = bitmap(h, names)
    rng = np.random.default_rng(20261217)
    ranks, rows_info, hist, full_count = survey(bm, n, rng, allowed=allowed)
    full = (1 << n) - 1
    show = lambda D: [names[k] for k in range(n) if D >> k & 1]
    two = sorted((show(D), rows_info[D]) for D, rk in ranks.items() if rk <= 2 and 1 < bin(D).count('1') < n - 1)
    crosses = lambda a, b: bool(a & b) and bool(a & ~b & full) and bool(b & ~a & full) and bool(full & ~(a | b))
    tw = [D for D, rk in ranks.items() if rk <= 2 and 1 < bin(D).count('1') < n - 1]
    cp = sum(1 for a, b in itertools.combinations(tw, 2) if crosses(a, b))
    singles_rank = sorted({ranks.get(1 << k, ranks.get(full ^ (1 << k), 5)) for k in range(n)})
    res = dict(pairs=pairs, reading='allowed' if allowed else 'missing', n=n, words=int(bm.sum()),
               divisions=(1 << (n - 1)) - 1, fully_computed=full_count, rank_hist=hist,
               singles_rank=singles_rank, rank_two_beyond_singles=two, crossing_pairs=cp)
    for thr in (2, 3, 4):
        hh, ex = pairings(ranks, n, thr)
        res['pairings_rank_le_%d' % thr] = hh
        res['two_pairing_examples_%d' % thr] = [[names[k] for k in q] for q in ex]
    res['seconds'] = round(time.time() - t0, 1)
    print(json.dumps(res), flush=True)
