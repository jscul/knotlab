"""Fast closure of a medium of streams and meetings on a window, with numpy, and the level reading.
Blocks are indexed by (i, j) in [-O, N - O)^2. Each kind is made on a tail of every course it is made on (links pass
forward along its direction); a meeting (IN1, IN2 -> OUT) at an index makes OUT there when both inputs are made there.
By the meeting study's exactness theorem this equals what the seeds imply when the medium has a consistent sign
(for the closure the two inputs play the same part). Stream = (kind, course): at most one first block per course (L1)."""
import numpy as np
from collections import defaultdict

def shift(X, di, dj):
    """Y[i + di, j + dj] = X[i, j] (blocks pushed out of the window are dropped)"""
    Y = np.zeros_like(X); n0, n1 = X.shape
    if abs(di) >= n0 or abs(dj) >= n1: return Y
    si = slice(max(0, di), n0 + min(0, di)); ti = slice(max(0, -di), n0 + min(0, -di))
    sj = slice(max(0, dj), n1 + min(0, dj)); tj = slice(max(0, -dj), n1 + min(0, -dj))
    Y[si, sj] = X[ti, tj]
    return Y

def fill(X, d):
    k = 1
    while k < max(X.shape):
        X = X | shift(X, k * d[0], k * d[1]); k *= 2
    return X

def close(dirs, meets, seeds, N, O=0, max_rounds=100000):
    F = {T: np.zeros((N, N), bool) for T in dirs}
    for T, i, j in seeds: F[T][i + O, j + O] = True
    for r in range(max_rounds):
        before = sum(int(F[T].sum()) for T in F)
        for T in F: F[T] = fill(F[T], dirs[T])
        for m in meets:
            a, b, c = m[-3:]
            F[c] |= F[a] & F[b]
        after = sum(int(F[T].sum()) for T in F)
        if after == before:
            for T in F: F[T] = fill(F[T], dirs[T])
            if sum(int(F[T].sum()) for T in F) == before: return F, r
    raise RuntimeError('no fixed point')

def course(d, i, j):
    """course id of index (i, j) for direction d = (a, b): b*i - a*j"""
    return d[1] * i - d[0] * j

def children(F, dirs, meets, seeds, O=0):
    """stream -> set of child streams whose first block rests on it; streams named (kind, course)"""
    seedset = {(T, i + O, j + O) for T, i, j in seeds}
    ch = defaultdict(set); first = {}
    for T in dirs:
        di, dj = dirs[T]
        fb = F[T] & ~shift(F[T], di, dj)
        first[T] = fb
    for m in meets:
        a, b, c = m[-3:]
        P = first[c] & F[a] & F[b]
        for i, j in zip(*np.nonzero(P)):
            if (c, i, j) in seedset: continue
            kid = (c, course(dirs[c], i - O, j - O))
            ch[(a, course(dirs[a], i - O, j - O))].add(kid)
            ch[(b, course(dirs[b], i - O, j - O))].add(kid)
    return ch, first

def proxy_levels(ch, r):
    """level-k proxies with threshold r: L1 = every stream; L(k+1) = streams with >= r children in Lk (on the window)"""
    streams = set(ch) | {x for s in ch.values() for x in s}
    L = [streams]; 
    while True:
        nxt = {s for s in L[-1] if sum(1 for c in ch.get(s, ()) if c in L[-1]) >= r}
        if not nxt or nxt == L[-1]: 
            if nxt == L[-1] and nxt: L.append(nxt)
            break
        L.append(nxt)
    return [len(x) for x in L]
