"""Referee R1's own reader for FIX-RATE-20261210-001 (written from the definitions in instrument.md; imports none of
fixrate.py, analyze_fr.py, explain.py, windows.py). Only the copied frozen re-order code (reorder.py) is imported,
to regenerate re-readings by the stored seed rule.

Method (different from the authors'): Glucose 4 instead of CaDiCaL; the joint words of S and B are enumerated once
by depth-first splitting with model reuse (no blocking clauses), and R, B's words and each R(b) are read off that
one table.  C_k(R) is built from per-part lookup tables over all 2^16 words.

  S's bits = 16 - log2|R|;  H_k = log2|C_k(R)| - log2|R|;
  i(B)   = log2|R| + log2|R_B| - log2|J|   (J: joint words of S and B; support information);
  E_m(B) = log2|C_m(R)| - log2|union_b C_m(R(b))|   (the union form).
Names of S absent from a prefix are free; names of B absent from a prefix are dropped.
"""
from itertools import combinations
from math import log2
from pathlib import Path
import gzip
import json
import sys

import numpy as np
from pysat.solvers import Solver

S = list(range(100, 116))
M = 16
FULL = 1 << M
ALLW = np.arange(FULL, dtype=np.int64)
BITS = [((ALLW >> j) & 1).astype(np.int64) for j in range(M)]
_IDX = {}


def part_index(T):
    key = tuple(T)
    if key not in _IDX:
        v = np.zeros(FULL, dtype=np.int64)
        for i, t in enumerate(T):
            v |= BITS[t] << i
        _IDX[key] = v
    return _IDX[key]


def load(path):
    h = json.loads(gzip.open(path).read())
    return h, [tuple(sorted(k)) for k in h['start']], [tuple(sorted(k)) for k in h['accepted']]


def names_prefix(knots, N):
    """Longest leading run of `knots` with at most N names."""
    seen, out = set(), []
    for k in knots:
        if len(seen | set(k)) > N:
            break
        seen |= set(k)
        out.append(k)
    return out


class Stage:
    def __init__(self, knots):
        self.knots = list(knots)
        self.names = set(v for k in knots for v in k)
        self.s = Solver(name='glucose4')
        for a, b, c in knots:
            self.s.add_clause([a + 1, b + 1, c + 1])
            self.s.add_clause([-(a + 1), -(b + 1), -(c + 1)])
        self.Sp = [j for j in range(M) if S[j] in self.names]

    def close(self):
        self.s.delete()

    def project(self, vs, base=(), limit=None):
        """All value tuples of the variables vs (names) over the allowed states, by depth-first splitting with model
        reuse. Returns a list of tuples of 0/1 (or None past `limit`)."""
        out = []
        lits = [v + 1 for v in vs]
        stack = [list(base)]
        n = len(vs)
        while stack:
            asm = stack.pop()
            if not self.s.solve(assumptions=asm):
                continue
            m = self.s.get_model()
            val = tuple(1 if m[l - 1] > 0 else 0 for l in lits)
            out.append(val)
            if limit is not None and len(out) > limit:
                return None
            d = len(asm) - len(base)      # variables vs[0..d-1] fixed by asm
            for j in range(d, n):
                pre = [lits[q] if val[q] else -lits[q] for q in range(d, j)]
                flip = -lits[j] if val[j] else lits[j]
                stack.append(asm + pre + [flip])
        return out

    def R(self, limit=None):
        P = self.Sp
        tup = self.project([S[j] for j in P], limit=limit)
        if tup is None:
            return None
        w = np.array([sum(1 << P[q] for q in range(len(P)) if t[q]) for t in tup], dtype=np.int64)
        for j in range(M):
            if j not in P:
                w = np.concatenate([w, w | (1 << j)])
        return np.unique(w)

    def joint(self, B):
        """Joint words of S (present names) and B (present names): dict b -> array of S-words (absent S names free)."""
        P = self.Sp
        Bp = [v for v in B if v in self.names]
        vs = [S[j] for j in P] + Bp
        tup = self.project(vs)
        by = {}
        for t in tup:
            w = sum(1 << P[q] for q in range(len(P)) if t[q])
            by.setdefault(tuple(t[len(P):]), []).append(w)
        out = {}
        for b, ws in by.items():
            w = np.array(ws, dtype=np.int64)
            for j in range(M):
                if j not in P:
                    w = np.concatenate([w, w | (1 << j)])
            out[b] = np.unique(w)
        return Bp, out


def closure(R, k):
    """Boolean mask over all 2^16 words: agrees with R on every k-name part of S."""
    mask = np.ones(FULL, dtype=bool)
    for T in combinations(range(M), k):
        idx = part_index(T)
        tab = np.zeros(1 << k, dtype=bool)
        tab[idx[R]] = True
        if tab.all():
            continue
        mask &= tab[idx]
    return mask


def read(knots, B=None, ks=(2, 3, 4), ms=(4,)):
    st = Stage(knots)
    R = st.R()
    rec = {'knots': len(knots), 'names': len(st.names), 'words': int(len(R)), 'S_bits': M - log2(len(R))}
    C = {k: closure(R, k) for k in ks}
    rec['H'] = {k: log2(int(C[k].sum())) - log2(len(R)) for k in ks}
    if B is not None:
        Bp, J = st.joint(B)
        nJ = sum(len(v) for v in J.values())
        rec['B_present'] = Bp
        rec['words_of_B'] = len(J)
        rec['i'] = log2(len(R)) + log2(len(J)) - log2(nJ)
        rec['E'] = {}
        for m in ms:
            Cm = C[m] if m in C else closure(R, m)
            U = np.zeros(FULL, dtype=bool)
            for b, Rb in J.items():
                U |= closure(Rb, m)
            rec['E'][m] = log2(int(Cm.sum())) - log2(int(U.sum()))
        # sanity: union of R(b) is R
        allw = np.unique(np.concatenate(list(J.values())))
        rec['union_Rb_is_R'] = bool(len(allw) == len(R) and np.all(allw == R))
    st.close()
    return rec


def bits_of(knots):
    st = Stage(knots)
    R = st.R()
    st.close()
    return M - log2(len(R))


def single_i(knots, x):
    st = Stage(knots)
    R = st.R()
    Bp, J = st.joint([x])
    st.close()
    nJ = sum(len(v) for v in J.values())
    return log2(len(R)) + log2(len(J)) - log2(nJ)
