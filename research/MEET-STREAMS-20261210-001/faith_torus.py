"""M3 on tori (indices mod W, W even): a torus state lifts to an endless state (repeat it), so what the endless medium
forbids, the torus forbids too; a torus with no implied unwritten crossing triple bounds the endless medium.
Usage: faith_torus.py W NRANDOM"""
import sys, random, time
from itertools import product
from medium import Medium, solver_for
from faithcheck import split

if __name__ == '__main__':
    W, R = int(sys.argv[1]), int(sys.argv[2])
    M = Medium(W, torus=True); K = sorted(M.K); n = len(M.names)
    part = split(K, n); print('torus', W, 'names', n, 'knots', len(K), 'three-part', part is not None, 'balanced', M.balanced(), flush=True)
    P = [[v for v in range(n) if part[v] == c] for c in range(3)]
    Ks = set(K); s = solver_for(K); rng = random.Random(1); t0 = time.time()
    vals = []
    for r in range(R):
        s.set_phases([v + 1 if rng.random() < 0.5 else -(v + 1) for v in range(n)])
        assert s.solve(); m = s.get_model(); vals.append([1 if m[v] > 0 else 0 for v in range(n)])
    # a crossing triple is cleared when some sampled state makes it one-colour
    import numpy as np
    V = np.array(vals, dtype=np.uint8)                      # R x n
    left = 0; implied = []; total = 0
    A, B, C = (np.array(p) for p in P)
    for a in A:
        va = V[:, a]
        eqAB = (V[:, B] == va[:, None])                       # R x |B|
        for bi, b in enumerate(B):
            m_ab = eqAB[:, bi]
            if not m_ab.any():
                cand = [(a, b, c) for c in C]
            else:
                same = (V[:, C] == va[:, None]) & m_ab[:, None]  # R x |C|
                cand = [(a, b, C[ci]) for ci in np.flatnonzero(~same.any(axis=0))]
            for t in cand:
                tt = tuple(sorted(int(x) for x in t))
                if tt in Ks: continue
                left += 1
                if not (s.solve(assumptions=[tt[0]+1, tt[1]+1, tt[2]+1]) or s.solve(assumptions=[-(tt[0]+1), -(tt[1]+1), -(tt[2]+1)])):
                    implied.append(tt)
            total += len(C)
    print('crossing triples', total, 'left after random states', left, 'implied unwritten', len(implied), implied[:5], round(time.time() - t0, 1))
