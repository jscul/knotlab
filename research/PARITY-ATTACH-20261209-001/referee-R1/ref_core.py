"""Referee R1's own tools for PARITY-ATTACH-20261209-001 (written independently of the study's code).

Small stages (at most 13 names): every state is enumerated (2^n), and faithfulness is read off all C(n,3) triples.
Large stages: solutions by SAT (Glucose 4 with random phases), faithfulness by a packed word scan with SAT checks for
uncovered words, and the forced exclusive-ors as the orthogonal complement of the span of solution differences, each
complement vector confirmed forced by a SAT call asking for a state that breaks it.
A knot N(a,b,c) excludes 000 and 111 on (a,b,c). A stage is faithful when each written triple admits its six mixed words
and each unwritten triple all eight.
"""
from itertools import combinations
import random

import numpy as np
from pysat.solvers import Solver


# ---------------------------------------------------------------- small stages, all states enumerated

class Small:
    def __init__(self, n):
        self.n = n
        s = np.arange(1 << n, dtype=np.int64)
        self.X = [((s >> i) & 1).astype(bool) for i in range(n)]
        self.triples = list(combinations(range(n), 3))
        self.tidx = {t: i for i, t in enumerate(self.triples)}
        # word bit per triple per state: 1 << (4 x_i + 2 x_j + x_k)
        W = np.zeros((len(self.triples), 1 << n), dtype=np.uint8)
        for r, (i, j, k) in enumerate(self.triples):
            W[r] = np.left_shift(1, 4 * self.X[i] + 2 * self.X[j] + self.X[k]).astype(np.uint8)
        self.W = W
        self.mask_cache = {}

    def knot_mask(self, t):
        if t not in self.mask_cache:
            a, b, c = t
            self.mask_cache[t] = ~((self.X[a] == self.X[b]) & (self.X[b] == self.X[c]))
        return self.mask_cache[t]

    def allowed(self, knots):
        A = np.ones(1 << self.n, dtype=bool)
        for t in knots:
            A &= self.knot_mask(tuple(sorted(t)))
        return A

    def faithful_mask(self, A, knots):
        """A: allowed states of the stage `knots`. Faithful on all n names (absent names are free)."""
        if not A.any():
            return False
        present = np.bitwise_or.reduce(self.W[:, A], axis=1)
        want = np.full(len(self.triples), 0xFF, dtype=np.uint8)
        for t in knots:
            want[self.tidx[tuple(sorted(t))]] = 0x7E
        return bool((present == want).all())

    def faithful(self, knots):
        return self.faithful_mask(self.allowed(knots), knots)

    def projection(self, A, names):
        words = set()
        idx = np.flatnonzero(A)
        for s in idx:
            words.add(tuple(int(s >> v & 1) for v in names))
        return sorted(words)

    def forced_xors(self, A):
        """Basis (RREF, as name tuples) of the vectors v with v.x constant on the allowed states."""
        idx = np.flatnonzero(A)
        s0 = int(idx[0])
        rows = gf2_rref([int(s) ^ s0 for s in idx])
        return [tuple(i for i in range(self.n) if v >> i & 1) for v in gf2_rref(gf2_complement(rows, self.n))]


# ---------------------------------------------------------------- GF(2)

def gf2_rref(vectors):
    """Reduced row echelon basis of the span (python ints); pivot = highest bit."""
    piv = {}
    for v in vectors:
        for p in sorted(piv, reverse=True):
            if v >> p & 1:
                v ^= piv[p]
        if v:
            p = v.bit_length() - 1
            for q in list(piv):
                if piv[q] >> p & 1:
                    piv[q] ^= v
            piv[p] = v
    return [piv[p] for p in sorted(piv)]


def gf2_complement(rref_rows, n):
    """Basis of {v : v.r = 0 for every row r} in F_2^n, for rows in reduced row echelon form."""
    pivots = {r.bit_length() - 1: r for r in rref_rows}
    out = []
    for f in range(n):
        if f in pivots:
            continue
        v = 1 << f
        for p, r in pivots.items():
            if r >> f & 1:
                v |= 1 << p
        out.append(v)
    return out


def in_span(v, rref_rows):
    for r in sorted(rref_rows, key=lambda r: -r.bit_length()):
        if v >> (r.bit_length() - 1) & 1:
            v ^= r
    return v == 0


# ---------------------------------------------------------------- large stages, by SAT

class Big:
    """A stage on arbitrary names, compacted to 0..n-1."""

    def __init__(self, knots, seed=0, solver='g4'):
        self.knots = [tuple(sorted(k)) for k in knots]
        self.names = sorted({v for k in self.knots for v in k})
        self.idx = {v: i for i, v in enumerate(self.names)}
        self.n = len(self.names)
        self.ck = [tuple(self.idx[v] for v in k) for k in self.knots]
        self.rng = random.Random(seed)
        self.S = Solver(name=solver)
        for a, b, c in self.ck:
            self.S.add_clause([a + 1, b + 1, c + 1]); self.S.add_clause([-(a + 1), -(b + 1), -(c + 1)])
        self.top = self.n + 1
        self.sols = []

    def close(self):
        self.S.delete()

    def _vec(self, model):
        v = 0
        for lit in model[:self.n]:
            if lit > 0:
                v |= 1 << (lit - 1)
        return v

    def solve(self, assumptions=()):
        if not self.S.solve(assumptions=list(assumptions)):
            return None
        v = self._vec(self.S.get_model())
        self.sols.append(v)
        return v

    def sample(self, m):
        for _ in range(m):
            self.S.set_phases([(i + 1) if self.rng.random() < 0.5 else -(i + 1) for i in range(self.n)])
            if self.solve() is None:
                return False
        return True

    # ---- faithfulness: every unwritten triple all 8 words, every written triple its 6 mixed words
    def faithful(self, m=128):
        if not self.sample(m):
            return False, 'unsatisfiable'
        written = set(self.ck)
        n = self.n
        while True:
            sols = self.sols + [v ^ ((1 << n) - 1) for v in self.sols]   # the complement of a state is a state
            L = len(sols)
            # columns: name i -> bool array over states
            M = np.array([[(v >> i) & 1 for v in sols] for i in range(n)], dtype=bool)   # n x L
            missing = []
            for i in range(n):
                for j in range(i + 1, n):
                    for bi in (0, 1):
                        for bj in (0, 1):
                            ab = (M[i] == bi) & (M[j] == bj)
                            if not ab.any():
                                # no state with these values: every triple (i,j,k) misses its words
                                for k in range(j + 1, n):
                                    for bk in (0, 1):
                                        missing.append((i, j, k, bi, bj, bk))
                                continue
                            sub = M[j + 1:, ab]
                            has1 = sub.any(axis=1); has0 = (~sub).any(axis=1)
                            for off in np.flatnonzero(~has1):
                                missing.append((i, j, j + 1 + off, bi, bj, 1))
                            for off in np.flatnonzero(~has0):
                                missing.append((i, j, j + 1 + off, bi, bj, 0))
            new = False
            for (i, j, k, bi, bj, bk) in missing:
                i, j, k = int(i), int(j), int(k)
                if (i, j, k) in written and bi == bj == bk:
                    continue
                if new:
                    # re-check cheaply against solutions found in this pass
                    if any(((v >> i & 1) == bi and (v >> j & 1) == bj and (v >> k & 1) == bk) or
                           ((v >> i & 1) != bi and (v >> j & 1) != bj and (v >> k & 1) != bk) for v in self.sols[L // 2:]):
                        continue
                lits = [(i + 1) if bi else -(i + 1), (j + 1) if bj else -(j + 1), (k + 1) if bk else -(k + 1)]
                if self.solve(lits) is None:
                    return False, ('lost word', tuple(self.names[x] for x in (i, j, k)), (bi, bj, bk))
                new = True
            if not new:
                return True, None

    # ---- forced exclusive-ors
    def xor_breaker(self, v, value):
        """A state x with v.x = value, or None. The chain is guarded by an activation literal."""
        bits = [i for i in range(self.n) if v >> i & 1]
        prev = bits[0] + 1
        for u in bits[1:]:
            z = self.top; self.top += 1
            for cl in ([-z, prev, u + 1], [-z, -prev, -(u + 1)], [z, -prev, u + 1], [z, prev, -(u + 1)]):
                self.S.add_clause(cl)
            prev = z
        act = self.top; self.top += 1
        self.S.add_clause([-act, prev] if value else [-act, -prev])
        r = self.solve([act])
        self.S.add_clause([-act])
        return r

    def forced_xors(self, m=64):
        if not self.sols:
            if not self.sample(m):
                return None
        s0 = self.sols[0]
        confirmed = []
        calls = 0
        while True:
            rows = gf2_rref([v ^ s0 for v in self.sols])
            comp = gf2_complement(rows, self.n)
            todo = [v for v in comp if not in_span(v, gf2_rref(confirmed))] if confirmed else comp
            if not todo:
                break
            v = todo[0]
            c = bin(v & s0).count('1') & 1
            calls += 1
            if self.xor_breaker(v, 1 - c) is None:
                confirmed.append(v)
        basis = gf2_rref(confirmed)
        self.xor_calls = calls
        return [tuple(self.names[i] for i in range(self.n) if v >> i & 1) for v in basis]


# ---------------------------------------------------------------- the walk's end, exactly

def walk_end(nb, start, s):
    """P(the walk ends at each name), from `start`: one step at least, stop with chance s after each step.
    nb: name -> set of partners. Returns dict. Exact by a linear solve: e_start M (s I) (I - (1-s) M)^-1."""
    names = sorted(nb)
    ix = {v: i for i, v in enumerate(names)}
    N = len(names)
    M = np.zeros((N, N))
    for v in names:
        ps = sorted(nb[v])
        for w in ps:
            M[ix[v], ix[w]] = 1.0 / len(ps)
    e = np.zeros(N); e[ix[start]] = 1.0
    # row vector r = e M s (I - (1-s) M)^{-1}  =>  r (I - (1-s) M) = s e M
    rhs = s * (e @ M)
    r = np.linalg.solve((np.eye(N) - (1 - s) * M).T, rhs)
    return {v: r[ix[v]] for v in names}
