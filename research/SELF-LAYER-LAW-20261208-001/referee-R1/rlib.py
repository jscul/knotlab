"""Referee R1's own helpers for SELF-LAYER-LAW-20261208-001: faithfulness by brute force (small stages) and by SAT plus
state covers (large stages), the walk law's exact offer masses, and partner routes. Nothing here imports the study's code.
"""
from fractions import Fraction as F
from itertools import combinations
from collections import deque
import numpy as np

# ---------------------------------------------------------------- brute force (n <= ~16)

def all_states(knots, n):
    """Every assignment of n bits in which no knot is all equal, as an (S, n) uint8 array."""
    idx = np.arange(1 << n, dtype=np.int64)
    bits = ((idx[:, None] >> np.arange(n)) & 1).astype(np.uint8)
    ok = np.ones(len(idx), dtype=bool)
    for a, b, c in knots:
        s = bits[:, a].astype(np.int16) + bits[:, b] + bits[:, c]
        ok &= (s != 0) & (s != 3)
    return bits[ok]


_TRIPLES = {}


def triples(n):
    if n not in _TRIPLES:
        _TRIPLES[n] = np.array(list(combinations(range(n), 3)), dtype=np.int64).reshape(-1, 3)
    return _TRIPLES[n]


def faithful_bf(knots, n=None):
    """Exact: every written triple admits its six mixed words and every unwritten triple all eight."""
    knots = [tuple(sorted(k)) for k in knots]
    if n is None:
        n = max(max(k) for k in knots) + 1
    st = all_states(knots, n)
    if len(st) == 0:
        return False
    T = triples(n)
    codes = (st[:, T[:, 0]].astype(np.int64) << 2) | (st[:, T[:, 1]].astype(np.int64) << 1) | st[:, T[:, 2]]
    masks = np.bitwise_or.reduce(np.left_shift(1, codes), axis=0)
    written = set(knots)
    full, mixed = 0xFF, 0xFF & ~0x81
    for t, m in zip(map(tuple, T.tolist()), masks.tolist()):
        if m != (mixed if t in written else full):
            return False
    return True


# ---------------------------------------------------------------- SAT plus covers (large stages)

class Faith:
    """Exact faithfulness for large stages: a cover of allowed states, then a SAT call for every word it misses."""

    def __init__(self, seed=0, start_states=160):
        from pysat.solvers import Solver
        self.Solver = Solver
        self.rng = np.random.default_rng(seed)
        self.start_states = start_states

    def _solver(self, knots):
        s = self.Solver(name='cd15')
        for a, b, c in knots:
            s.add_clause([a + 1, b + 1, c + 1])
            s.add_clause([-(a + 1), -(b + 1), -(c + 1)])
        return s

    def _model(self, s, n):
        m = s.get_model()
        row = np.zeros(n, dtype=np.uint8)
        for lit in m:
            v = abs(lit) - 1
            if v < n and lit > 0:
                row[v] = 1
        return row

    def check(self, knots, n, states=None, want_states=False):
        """Return (faithful, states, sat_calls). States may seed the cover (rows violating a knot are dropped)."""
        knots = [tuple(sorted(k)) for k in knots]
        s = self._solver(knots)
        calls = 0
        try:
            rows = []
            if states is not None and len(states):
                st = np.asarray(states, dtype=np.uint8)
                if st.shape[1] < n:  # extend with random bits for new names, then keep valid rows only
                    st = np.concatenate([st, self.rng.integers(0, 2, (len(st), n - st.shape[1]), dtype=np.uint8)], 1)
                ok = np.ones(len(st), dtype=bool)
                for a, b, c in knots:
                    sm = st[:, a].astype(np.int16) + st[:, b] + st[:, c]
                    ok &= (sm != 0) & (sm != 3)
                rows = list(st[ok])
            if len(rows) < self.start_states:
                for _ in range(self.start_states - len(rows)):
                    phases = [(i + 1) if self.rng.random() < 0.5 else -(i + 1) for i in range(n)]
                    s.set_phases(phases)
                    calls += 1
                    if not s.solve():
                        return False, None, calls
                    rows.append(self._model(s, n))
            S = np.array(rows, dtype=np.uint8)
            written = set(knots)
            # classes per (a<b<c): (b xor a, c xor a) in {00,01,10,11}; with complement closure this is all 8 words
            missing = self._missing(S, n, written)
            extra = []
            while missing:
                a, b, c, wb, wc = missing.pop()
                # recheck against extra rows
                if any(((r[b] ^ r[a]) == wb and (r[c] ^ r[a]) == wc) for r in extra):
                    continue
                calls += 1
                if not s.solve(assumptions=[-(a + 1), (b + 1) if wb else -(b + 1), (c + 1) if wc else -(c + 1)]):
                    return False, None, calls
                extra.append(self._model(s, n))
            if extra:
                S = np.vstack([S, np.array(extra, dtype=np.uint8)])
            return True, (S if want_states else None), calls
        finally:
            s.delete()

    @staticmethod
    def _missing(S, n, written):
        """Every (a,b,c,wb,wc) with a<b<c, class not realised by any row of S and required by faithfulness."""
        out = []
        Sf = S.astype(np.float32)
        k = float(len(S))
        for a in range(n):
            if a > n - 3:
                break
            D = (Sf[:, a + 1:] != Sf[:, [a]]).astype(np.float32)  # D[:, v] = name a+1+v differs from a
            col = D.sum(0)
            c11 = D.T @ D
            c10 = col[:, None] - c11
            c01 = col[None, :] - c11
            c00 = k - col[:, None] - col[None, :] + c11
            for (wb, wc, C) in ((1, 1, c11), (1, 0, c10), (0, 1, c01), (0, 0, c00)):
                bs, cs = np.nonzero(C < 0.5)
                for bi, ci in zip(bs.tolist(), cs.tolist()):
                    b, c = bi + a + 1, ci + a + 1
                    if b >= c:
                        continue
                    if wb == 0 and wc == 0 and (a, b, c) in written:
                        continue
                    out.append((a, b, c, wb, wc))
        return out


# ---------------------------------------------------------------- the partner graph

def partners(knots):
    nb = {}
    for k in knots:
        for a in k:
            nb.setdefault(a, set()).update(v for v in k if v != a)
    return nb


def held_pairs(knots):
    return sorted({p for k in knots for p in combinations(sorted(k), 2)})


def route(nb, pair, third, inside):
    """Shortest partner route v0 in pair, ..., v_l = third with v0..v_{l-1} in `inside`; None if none."""
    starts = [v for v in pair if v in inside]
    prev = {v: None for v in starts}
    q = deque(starts)
    while q:
        v = q.popleft()
        for w in sorted(nb.get(v, ())):
            if w == third:
                path = [w, v]
                while prev[path[-1]] is not None:
                    path.append(prev[path[-1]])
                return path[::-1]
            if w not in prev and w in inside:
                prev[w] = v
                q.append(w)
    return None


# ---------------------------------------------------------------- the walk law's exact masses

def solve_exact(A, B):
    """Solve A X = B over Fractions (A square list of lists, B list of lists)."""
    n = len(A)
    M = [list(map(F, A[i])) + list(map(F, B[i])) for i in range(n)]
    m = len(B[0])
    for col in range(n):
        piv = next(r for r in range(col, n) if M[r][col] != 0)
        M[col], M[piv] = M[piv], M[col]
        pv = M[col][col]
        M[col] = [x / pv for x in M[col]]
        for r in range(n):
            if r != col and M[r][col] != 0:
                f = M[r][col]
                M[r] = [x - f * y for x, y in zip(M[r], M[col])]
    return [row[n:n + m] for row in M]


def walk_end(knots, n, s):
    """E[v][z]: chance that a walk from v (at least one step to a uniform partner, stop after each step with chance s)
    ends at z. E = s M + (1-s) M E, so (I - (1-s) M) E = s M."""
    nb = partners(knots)
    Mx = [[F(0)] * n for _ in range(n)]
    for v in range(n):
        ps = sorted(nb.get(v, ()))
        for u in ps:
            Mx[v][u] = F(1, len(ps))
    A = [[(F(1) if i == j else F(0)) - (1 - s) * Mx[i][j] for j in range(n)] for i in range(n)]
    B = [[s * Mx[i][j] for j in range(n)] for i in range(n)]
    return solve_exact(A, B)


def offer_mass(knots, b, s):
    """Raw mass per raw draw of every distinct offer (sorted triple), before refusals. Fresh third = n."""
    knots = [tuple(sorted(k)) for k in knots]
    n = max(max(k) for k in knots) + 1
    pairs = held_pairs(knots)
    P = len(pairs)
    E = walk_end(knots, n, s)
    mass = {}
    for p in pairs:
        t = tuple(sorted((*p, n)))
        mass[t] = mass.get(t, F(0)) + F(1, P) * (1 - b)
        for v in p:
            for z in range(n):
                if E[v][z] == 0:
                    continue
                if z in p:
                    continue  # refused: third in pair
                t = tuple(sorted((*p, z)))
                mass[t] = mass.get(t, F(0)) + F(1, P) * b * F(1, 2) * E[v][z]
    return mass, n
