"""Exact closure by streams instead of blocks: each kind is made on a tail of each course (L1), so the made set is the
first block of every made stream. A new or earlier first block of a stream is crossed with every made stream of each
kind it meets; a crossing on both tails makes the meeting's output there. Window: indices in [lo, hi)^2 (blocks outside
are dropped, as in fastclose.py). Streams are named (kind, course), course = b*i - a*j for direction (a, b)."""
import numpy as np
from collections import defaultdict, deque

def cid(d, i, j): return d[1] * i - d[0] * j

def close(dirs, meets, seeds, lo, hi):
    first = {T: {} for T in dirs}           # course -> first block (i, j)
    arr = {T: (np.zeros(0, np.int64), np.zeros(0, np.int64), np.zeros(0, np.int64)) for T in dirs}  # dirty cache
    dirty = set(dirs)
    partners = defaultdict(list)
    for a, b, c in (m[-3:] for m in meets):
        partners[a].append((b, c)); partners[b].append((a, c))
    q = deque()
    def before(T, p, r):                    # p strictly earlier than r along T
        d = dirs[T]; return (p[0] - r[0]) * d[0] + (p[1] - r[1]) * d[1] < 0
    def put(T, i, j):
        if not (lo <= i < hi and lo <= j < hi): return
        c = cid(dirs[T], i, j); f = first[T].get(c)
        if f is None or before(T, (i, j), f):
            first[T][c] = (i, j); dirty.add(T); q.append((T, c))
    for T, i, j in seeds: put(T, i, j)
    while q:
        A, alpha = q.popleft(); pa = first[A][alpha]; da = dirs[A]
        for B, C in partners[A]:
            if B in dirty:
                ks = list(first[B]); arr[B] = (np.array(ks, np.int64), np.array([first[B][k][0] for k in ks], np.int64),
                                               np.array([first[B][k][1] for k in ks], np.int64)); dirty.discard(B)
            beta, bi, bj = arr[B]
            if len(beta) == 0: continue
            db = dirs[B]; det = da[0] * db[1] - da[1] * db[0]
            if det == 0:
                # parallel kinds on one line: they share the common part of their tails, and a meeting fires on every
                # block of it (same direction: from the later first block on; opposite: between the two first blocks)
                on = (bi - pa[0]) * da[1] - (bj - pa[1]) * da[0] == 0
                for k in np.nonzero(on)[0].tolist():
                    pb = (int(bi[k]), int(bj[k]))
                    if tuple(db) == tuple(da):
                        i, j = pb if before(A, pa, pb) else pa
                        while lo <= i < hi and lo <= j < hi:
                            put(C, i, j); i += da[0]; j += da[1]
                    else:                       # db = -da: the blocks from pa to pb, when pb is not before pa
                        if before(A, pb, pa): continue
                        i, j = pa
                        while True:
                            if lo <= i < hi and lo <= j < hi: put(C, i, j)
                            if (i, j) == pb: break
                            i += da[0]; j += da[1]
                continue
            # crossing of course alpha (kind A) and course beta (kind B): a1 i - a0 j = alpha, b1 i - b0 j = beta
            ni = -db[0] * alpha + da[0] * beta; nj = da[1] * beta - db[1] * alpha
            dd = -da[1] * db[0] + da[0] * db[1]
            ok = (ni % dd == 0) & (nj % dd == 0)
            xi = ni // dd; xj = nj // dd
            ok &= ((xi - pa[0]) * da[0] + (xj - pa[1]) * da[1] >= 0)
            ok &= ((xi - bi) * db[0] + (xj - bj) * db[1] >= 0)
            ok &= (xi >= lo) & (xi < hi) & (xj >= lo) & (xj < hi)
            for i, j in zip(xi[ok].tolist(), xj[ok].tolist()): put(C, i, j)
    return first

def made(first, dirs, T, i, j):
    f = first[T].get(cid(dirs[T], i, j))
    if f is None: return False
    d = dirs[T]; return (i - f[0]) * d[0] + (j - f[1]) * d[1] >= 0

def children(first, dirs, meets, seeds):
    seedset = {tuple(s) for s in seeds}; ch = defaultdict(set)
    for a, b, c in (m[-3:] for m in meets):
        for gam, (i, j) in first[c].items():
            if (c, i, j) in seedset: continue
            if made(first, dirs, a, i, j) and made(first, dirs, b, i, j):
                kid = (c, gam)
                ch[(a, cid(dirs[a], i, j))].add(kid); ch[(b, cid(dirs[b], i, j))].add(kid)
    return ch
