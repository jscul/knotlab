"""Referee R1, PARITY-STAGE-20261208-001: an independent encoding and brute-force readers.

Nothing here imports the authors' parity_sat.py, search.py or orders.py. The only outside module used is the archived
gate growth.faithful (imported by gate_faithful below).

Encoding ("explicit solution set"): one variable k_T per three-name set T (knots inside S are NOT forbidden; the search
decides them) and one variable s_x per state x up to the global flip (x_0 = 0), with s_x <-> (no written knot is all-equal
on x). Then
  - faithfulness: for every T and every not-all-equal class p of T, OR of s_x over the states with class p on T;
    for the all-equal class, k_T OR (OR of s_x over the states all-equal on T);
  - the class on S: not s_x for every x whose word on S is not allowed; for every allowed word (x_0 = 0), OR of s_x.
This is exact: a model's k-part is a stage with the property and every such stage extends to exactly one model.
Optionally the authors' symmetry clause (a used outside name comes before an unused one), re-implemented from its
description, for the soundness check.
"""
from itertools import combinations, product
import time

import numpy as np

WORDS = [''.join(map(str, w)) for w in product((0, 1), repeat=4)]
CLASSES = {
    'odd': [w for w in WORDS if w.count('1') % 2 == 1],
    'even': [w for w in WORDS if w.count('1') % 2 == 0],
    'threematch': [w for w in WORDS if w.count('1') % 2 == 1 or w in ('0000', '1111')],
    'b394': [w for w in WORDS if w not in ('0000', '0011', '1100', '1111')],
}


# ----------------------------------------------------------------------------------------------------------------------
# brute-force readers (numpy, all states)

def states(n):
    """All 2^n states as an (2^n, n) uint8 array, row i = bits of i (name v = bit v)."""
    idx = np.arange(1 << n, dtype=np.int64)
    return ((idx[:, None] >> np.arange(n)) & 1).astype(np.uint8)


def solutions(n, knots, X=None):
    X = states(n) if X is None else X
    ok = np.ones(len(X), dtype=bool)
    for a, b, c in knots:
        ok &= ~((X[:, a] == X[:, b]) & (X[:, b] == X[:, c]))
    return X[ok]


def projection(sol, names):
    return sorted({''.join(str(int(v)) for v in row) for row in sol[:, list(names)]})


def faithful_brute(knots):
    """The gate by brute force on the names that occur in some knot: every unwritten triple has all 8 words,
    every written triple exactly the 6 not-all-equal words. Returns (verdict, list of failures)."""
    names = sorted({v for t in knots for v in t})
    ix = {v: i for i, v in enumerate(names)}
    ks = [tuple(sorted(ix[v] for v in t)) for t in knots]
    n = len(names)
    sol = solutions(n, ks)
    held = set(ks)
    bad = []
    if len(sol) == 0:
        return False, ['no solution']
    code = sol.astype(np.int64)
    for t in combinations(range(n), 3):
        w = set((code[:, t[0]] * 4 + code[:, t[1]] * 2 + code[:, t[2]]).tolist())
        need = set(range(8)) - ({0, 7} if t in held else set())
        if w != need:
            bad.append((tuple(names[v] for v in t), sorted(need - w), sorted(w - need)))
    return not bad, bad


def gate_faithful(knots):
    import sys
    from pathlib import Path
    root = Path(__file__).resolve().parents[3]
    p = str(root / 'experiments/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births')
    if p not in sys.path:
        sys.path.insert(0, p)
    import growth
    return bool(growth.faithful([tuple(t) for t in knots]))


# ----------------------------------------------------------------------------------------------------------------------
# the explicit-solution-set SAT encoding

class Enc:
    def __init__(self, n, allowed, S=(0, 1, 2, 3), forbid_inside=False, symmetry=False, lex=False, lex_S=True):
        allowed = set(allowed)
        assert all(''.join('1' if c == '0' else '0' for c in w) in allowed for w in allowed), 'class not flip-closed'
        self.n = n
        self.T = list(combinations(range(n), 3))
        top = 0
        self.k = {}
        for t in self.T:
            top += 1; self.k[t] = top
        N = 1 << (n - 1)                       # states with x_0 = 0; x_v = bit (v-1) of i
        X = np.zeros((N, n), dtype=np.uint8)
        X[:, 1:] = (np.arange(N)[:, None] >> np.arange(n - 1)) & 1
        self.X = X
        self.s = list(range(top + 1, top + 1 + N)); top += N
        cl = []
        alleq_of = [[] for _ in range(N)]
        for t in self.T:
            a, b, c = t
            pat = (X[:, a] ^ X[:, b]) * 2 + (X[:, a] ^ X[:, c])
            for p in range(4):
                xs = np.flatnonzero(pat == p).tolist()
                lits = [self.s[i] for i in xs]
                if p == 0:
                    for i in xs:
                        alleq_of[i].append(t)
                    cl.append([self.k[t]] + lits)
                else:
                    cl.append(lits)
        for i in range(N):
            cl.append([self.s[i]] + [self.k[t] for t in alleq_of[i]])
            for t in alleq_of[i]:
                cl.append([-self.s[i], -self.k[t]])
        Sl = list(S)
        wordS = [''.join(str(int(v)) for v in row) for row in X[:, Sl]]
        for i, w in enumerate(wordS):
            if w not in allowed:
                cl.append([-self.s[i]])
        assert S[0] == 0
        for w in allowed:
            if w[0] == '0':                    # the flip covers words starting with 1
                cl.append([self.s[i] for i, ww in enumerate(wordS) if ww == w])
        if forbid_inside:
            for t in self.T:
                if set(t) <= set(S):
                    cl.append([-self.k[t]])
        if symmetry:
            used = {}
            for j in range(4, n):
                top += 1; used[j] = top
                cl.append([-used[j]] + [self.k[t] for t in self.T if j in t])
            for j in range(4, n - 1):
                for t in self.T:
                    if j + 1 in t:
                        cl.append([-self.k[t], used[j]])
        if lex:
            # my own symmetry breaking: k <=_lex (pi . k) for adjacent transpositions pi of the outside names and,
            # when the class is invariant under permutations of S, of the names of S (lex-leader; sound since the
            # lex-least stage of an orbit satisfies every such constraint)
            gens = [(j, j + 1) for j in range(4, n - 1)]
            if lex_S and all(''.join(w[p] for p in perm) in allowed for w in allowed
                             for perm in ((1, 0, 2, 3), (0, 2, 1, 3), (0, 1, 3, 2))):
                gens += [(0, 1), (1, 2), (2, 3)]
            index = {t: i for i, t in enumerate(self.T)}
            for (u, v) in gens:
                sw = lambda x: v if x == u else u if x == v else x
                img = [self.k[tuple(sorted(sw(x) for x in t))] for t in self.T]   # (pi . k)_t = k_{pi(t)}
                a = [self.k[t] for t in self.T]
                top += 1; e_prev = top
                cl.append([e_prev])
                for ai, bi in zip(a, img):
                    if ai == bi:
                        continue
                    cl.append([-e_prev, -ai, bi])
                    top += 1; e = top
                    cl.append([-e_prev, ai, bi, e])     # prefix equal and both 0 -> still equal
                    cl.append([-e_prev, -ai, -bi, e])   # prefix equal and both 1 -> still equal
                    e_prev = e
        self.top = top
        self.clauses = cl

    def stage(self, model):
        m = set(l for l in model if l > 0)
        return [t for t in self.T if self.k[t] in m]


def solve(n, cls, solver='glucose4', forbid_inside=False, symmetry=False, enumerate_all=False, limit=None, lex=False,
          lex_S=True):
    from pysat.solvers import Solver
    allowed = CLASSES[cls] if isinstance(cls, str) else cls
    e = Enc(n, allowed, forbid_inside=forbid_inside, symmetry=symmetry, lex=lex, lex_S=lex_S)
    t0 = time.time()
    out = []
    with Solver(name=solver, bootstrap_with=e.clauses) as s:
        while s.solve():
            st = e.stage(s.get_model())
            out.append(st)
            if not enumerate_all or (limit and len(out) >= limit):
                break
            s.add_clause([-e.k[t] if t in st else e.k[t] for t in e.T])
    return out, round(time.time() - t0, 3), len(e.clauses), e.top
