"""strict_blocks.py: blocks.py with the strict control: a block may hold at most one place of any knot.
ONE-RULE-20261130-001 (after referee R1 and the coordinator's call).  Otherwise identical to blocks.py.

A block is three distinctions.  Its reading is its majority ('maj') or its parity ('par'); both flip when every
distinction flips.  A bound triple is three blocks on pairwise disjoint distinctions whose readings take, on the
stage's allowed states, exactly the six not-all-equal words (000 and 111 missing), with no reading read at a single
knot (a function of that knot's values).  For each bound triple: the laws needed (removing the law lets 000 or 111
occur) and whether a birth (a knot past the first n_start) is among them."""
import sys, itertools, collections
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'research' / 'RING-BOND-20261127-001'))
import ringbond as RB

NAE6 = {1, 2, 3, 4, 5, 6}


def block_values(st, B, states, rule):
    b = [st.bits(x, states).astype(np.int8) for x in B]
    s = b[0] + b[1] + b[2]
    return (s >= 2) if rule == 'maj' else (s % 2 == 1)


def bound_triples(sup, rule='maj', n_start=None, limit=None):
    st = RB.Stage(sup, 'nae'); A = st.A; nA = len(A)
    blocks = list(itertools.combinations(st.names, 3))
    blocks = [B for B in blocks if all(len(set(B) & set(r)) <= 1 for r in sup)]      # the strict control
    V = np.array([block_values(st, B, A, rule) for B in blocks], dtype=np.float32)   # blocks x allowed states
    keep = [k for k in range(len(blocks)) if 0 < V[k].sum() < nA]                     # nonconstant
    # read at a single knot
    def read_at_knot(v):
        for r in sup:
            key = np.zeros(nA, dtype=np.int64)
            for j, x in enumerate(r): key |= st.bits(x, A).astype(np.int64) << j
            if len(np.unique(key)) == len(np.unique(key * 2 + v.astype(np.int64))): return True
        return False
    keep = [k for k in keep if not read_at_knot(V[k] > 0)]
    blocks = [blocks[k] for k in keep]; V = V[keep]; N = len(blocks)
    mask = np.array([sum(1 << st.idx[x] for x in B) for B in blocks], dtype=object)
    rng = np.random.default_rng(0); KS = 128; cand = set()
    for i in range(N):
        js = np.array([j for j in range(i + 1, N) if not (mask[i] & mask[j])])
        if len(js) < 2: continue
        Si = np.flatnonzero(V[i] > 0)                        # the triple 111 must be absent: on M_i, no (j, k) both 1
        samp = Si if len(Si) <= KS else rng.choice(Si, KS, replace=False)
        T = V[js][:, samp]; g = T @ T.T
        for p, q in np.argwhere(np.triu(g == 0, 1)):
            j, k = int(js[p]), int(js[q])
            if not (mask[j] & mask[k]): cand.add((i, j, k))
    out = []
    Vi = (V > 0).astype(np.int8)
    for i, j, k in sorted(cand):
        words = set((4 * Vi[i] + 2 * Vi[j] + Vi[k]).tolist())
        if words != NAE6: continue
        rec = {'blocks': [list(blocks[t]) for t in (i, j, k)]}
        need = []
        for q in range(len(sup)):
            Sq = st.states[st.broken == q]
            if len(Sq) == 0: continue
            w = (4 * block_values(st, blocks[i], Sq, rule).astype(int) + 2 * block_values(st, blocks[j], Sq, rule) +
                 block_values(st, blocks[k], Sq, rule))
            if set(w.tolist()) & {0, 7}: need.append(q)
        rec['laws needed'] = need
        if n_start is not None: rec['a birth needed'] = any(q >= n_start for q in need)
        out.append(rec)
        if limit and len(out) >= limit: break
    return {'distinctions': st.n, 'allowed': nA, 'block readings': N, 'bound triples': out}
