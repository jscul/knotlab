"""Own state enumeration and implication reading for the count's draws (G3)."""
from itertools import combinations
import numpy as np

def enumerate_states(K, n):
    """All NAE states (both flips) by name-by-name extension with pruning. Returns int64 array of bitmasks."""
    K = [tuple(k) for k in K]
    # order: greedy, pick next the name closing most knots, ties by degree
    deg = [0] * n
    for k in K:
        for v in k: deg[v] += 1
    order = []; placed = set()
    rem = set(range(n))
    while rem:
        best = max(rem, key=lambda v: (sum(1 for k in K if v in k and all(x in placed or x == v for x in k)), deg[v], -v))
        order.append(best); placed.add(best); rem.remove(best)
    pos = {v: i for i, v in enumerate(order)}
    closing = [[] for _ in range(n)]
    for k in K:
        last = max(k, key=lambda v: pos[v]); closing[pos[last]].append(k)
    # first name fixed to 0 (flip symmetry), then flips added at the end
    S = np.zeros(1, dtype=np.int64)
    for i, v in enumerate(order):
        if i == 0:
            S = np.zeros(1, dtype=np.int64)
        else:
            S = np.concatenate([S, S | (1 << v)])
        ok = np.ones(len(S), bool)
        for a, b, c in closing[i]:
            x = (S >> a) & 1; y = (S >> b) & 1; z = (S >> c) & 1
            ok &= ~((x == y) & (y == z))
        S = S[ok]
    full = (1 << n) - 1
    return np.concatenate([S, S ^ full])

def codes_matrix(S, n):
    T = list(combinations(range(n), 3)); Ta = np.array(T)
    bits = ((S[:, None] >> np.arange(n)) & 1).astype(np.uint8)
    codes = bits[:, Ta[:, 0]] | (bits[:, Ta[:, 1]] << 1) | (bits[:, Ta[:, 2]] << 2)
    return T, codes

def read_stage(K, n, rng, chunk=48):
    """For every unwritten t: structural or order-only, and for order-only t the number of unwritten u != t with
    Mono(u) within Mono(t). Exact (candidate filtering on a random chunk, then full verification)."""
    S = enumerate_states(K, n)
    T, codes = codes_matrix(S, n)
    Ks = {tuple(sorted(k)) for k in K}
    isk = np.array([t in Ks for t in T])
    mono = (codes == 0) | (codes == 7)                 # states x triples
    nT = len(T)
    # faithfulness check
    pres = np.stack([(codes == c).any(axis=0) for c in range(8)])
    faithful = bool(pres[1:7].all() and not (pres[0] | pres[7])[isk].any() and (pres[0] & pres[7])[~isk].all())
    structural = np.zeros(nT, bool)
    # (u, w): states where u shows mixed word w; t structural iff some W(u,w) within Mono(t)
    for ui in range(nT):
        cu = codes[:, ui]
        for w in range(1, 7):
            rows = np.flatnonzero(cu == w)
            if len(rows) == 0: continue
            pick = rows if len(rows) <= chunk else rng.choice(rows, chunk, replace=False)
            cand = np.flatnonzero(mono[pick].all(axis=0))
            if len(cand) == 0: continue
            cand = cand[mono[np.ix_(rows, cand)].all(axis=0)]
            structural[cand] = True
    # implied: for unwritten u, sup(u) = {t : Mono(u) within Mono(t)}
    implied_count = np.zeros(nT, np.int64)
    for ui in np.flatnonzero(~isk):
        rows = np.flatnonzero(mono[:, ui])
        if len(rows) == 0: continue  # u never mono: would be implied by S itself (not faithful)
        pick = rows if len(rows) <= chunk else rng.choice(rows, chunk, replace=False)
        cand = np.flatnonzero(mono[pick].all(axis=0))
        cand = cand[mono[np.ix_(rows, cand)].all(axis=0)]
        for t in cand:
            if t != ui and not isk[t]: implied_count[t] += 1
    unw = np.flatnonzero(~isk)
    return {'states': int(len(S)), 'faithful': faithful, 'T': T, 'isk': isk, 'structural': structural,
            'implied_count': implied_count, 'unw': unw, 'mono': mono}
