"""Fast closure on the grid (no names): forbidden blocks of each kind at each index; links pass forbidden along each
kind's direction (middle blocks pass it too), a meeting (IN1, IN2 -> OUT) at an index passes it when both inputs there
are forbidden. Window [0, W)^2."""
from collections import deque

def close(dirs, meets, seeds, W):
    F = {T: set() for T in dirs}
    q = deque()
    def add(T, i, j):
        if 0 <= i < W and 0 <= j < W and (i, j) not in F[T]:
            F[T].add((i, j)); q.append((T, i, j))
    by_in = {}
    for g, a, b, c in meets:
        by_in.setdefault(a, []).append((b, c)); by_in.setdefault(b, []).append((a, c))
    for T, i, j in seeds: add(T, i, j)
    while q:
        T, i, j = q.popleft()
        di, dj = dirs[T]; add(T, i + di, j + dj)
        for other, out in by_in.get(T, []):
            if (i, j) in F[other]: add(out, i, j)
    return F

def starts(F, dirs):
    out = {}
    for T, blk in F.items():
        di, dj = dirs[T]
        out[T] = sorted(b for b in blk if (b[0] - di, b[1] - dj) not in blk)
    return out
