"""Brute force over all words and all spent assignments (tiny systems only)."""
import numpy as np
from eng import W0

def brute(knots, spent, W=W0):
    names = sorted({n for k in knots for n in k})
    avail = [n for n in names if n not in spent]
    sp = [n for n in names if n in spent]
    ai = {n: i for i, n in enumerate(avail)}
    si = {n: i for i, n in enumerate(sp)}
    nw = 2 ** len(avail)
    words = (np.arange(nw)[:, None] >> np.arange(len(avail))[None, :]) & 1
    allowed = np.zeros(nw, dtype=bool)
    for s in range(2 ** len(sp)):
        sb = [(s >> i) & 1 for i in range(len(sp))]
        ok = np.ones(nw, dtype=bool)
        for k in knots:
            cnt = np.zeros(nw, dtype=np.int64)
            for n in k:
                if n in ai:
                    cnt += words[:, ai[n]]
                else:
                    cnt += sb[si[n]]
            ok &= np.isin(cnt, list(W))
        allowed |= ok
    M = ~allowed
    return avail, M

def brute_menu(avail, M):
    nw = M.shape[0]
    idx = np.arange(nw)
    res = {}
    for i in range(len(avail)):
        for j in range(i + 1, len(avail)):
            f = idx ^ ((1 << i) | (1 << j))
            res[(avail[i], avail[j])] = bool(np.any(M & M[f]))
    return res

def brute_one_letter(avail, M):
    idx = np.arange(M.shape[0])
    return any(np.any(M & M[idx ^ (1 << i)]) for i in range(len(avail)))
