"""Reader-free, order-free conditions that every close `search.py` would grade paid must meet, computed exactly.

Upper knots name only the stretch's originals and new names, so a complete original reaches the new names only through
its values on the stretch (its pattern). The base is checked once per pattern (allowed or not, by a solver); for a stage
the states of the new names are listed for every pattern at once (at most 2^(6+k) assignments for k new names).

A close t paid at depth two under `search.py` needs (reasons in brackets; s = 0 suffices, since reversing every name maps
allowed patterns and states to allowed patterns and states):
  0. all three names of t upper-born and two earlier closes in the continuation [the reader's free name is upper-born,
     condition 4 of closings_snapshot.py; each operand must be the free name of an earlier credited closing,
     search.py's per-operand cuts];
  for some choice of free name f with operands p, q:
  A. four-to-three: an allowed pattern at which, with f = s, (p, q) take all four values before t [readout.four_to_three;
     the condition after t holds by itself, since t forbids only p = q = f];
  B. fixed operands: an allowed pattern at which every state before t has p = q = s and f takes both values [the
     credited word (S, f = s) has S force p = q = s by sound one-step forcing, so at a complete original holding S every
     state has p = q = s; the sibling needs the word before and f = not s after at one complete original];
  C. a returning cut for each operand: an earlier close k holding the operand and an allowed pattern at which every state
     before t has p = q = s, some state before t has f = s, and some state of the stage with t written and k omitted has
     f = s [search.py's cut needs the word at one complete original before t and with k omitted].
Zero closes meeting 0, A, B and C means no paid close within the reach, for any reading order and any reader that
credits only closings meeting conditions 1 and 4 of the reader.
"""
from functools import lru_cache
import numpy as np
from pysat.solvers import Solver


def nae_cnf(knots):
    out = []
    for a, b, c in knots:
        out.append([a + 1, b + 1, c + 1])
        out.append([-(a + 1), -(b + 1), -(c + 1)])
    return out


def allowed_patterns(base, touched):
    """Boolean array over the 2^T assignments of the touched originals (bit i = touched[i]): does the base allow it?"""
    T = len(touched)
    out = np.zeros(1 << T, dtype=bool)
    with Solver(name='cadical195', bootstrap_with=nae_cnf(base)) as s:
        for m in range(1 << T):
            out[m] = s.solve(assumptions=[(v + 1) if m >> i & 1 else -(v + 1) for i, v in enumerate(touched)])
    return out


@lru_cache(maxsize=None)
def bits(M):
    idx = np.arange(1 << M, dtype=np.int64)
    return [((idx >> i) & 1).astype(bool) for i in range(M)]


class Stage:
    """States of the upper knots over (touched originals, new names), indexed pattern + 2^T * (new assignment)."""

    def __init__(self, touched, new, allowed):
        self.T, self.pos = len(touched), {v: i for i, v in enumerate(list(touched) + list(new))}
        self.M = self.T + len(new)
        self.allowed = allowed

    def table(self, knots):
        b = bits(self.M)
        ok = np.ones(1 << self.M, dtype=bool)
        for k in knots:
            x, y, z = (b[self.pos[v]] for v in k)
            ok &= ~((x == y) & (y == z))
        return ok.reshape(-1, 1 << self.T)          # rows: new assignment; columns: pattern

    def bit(self, v):
        return bits(self.M)[self.pos[v]].reshape(-1, 1 << self.T)


def conditions(stage, upper_before, t, closes_before):
    """Conditions A, B, C for each choice of free name in t (all names upper-born). Returns {f: (A, B, C)}."""
    V = stage.table(upper_before)
    out = {}
    for f in t:
        p, q = [v for v in t if v != f]
        P, Q, F = stage.bit(p), stage.bit(q), stage.bit(f)
        f0 = V & ~F
        A = stage.allowed.copy()
        for a in (False, True):
            for b in (False, True):
                A &= (f0 & (P == a) & (Q == b)).any(axis=0)
        same = ~(V & (P | Q)).any(axis=0)            # every state has p = q = 0
        B = (stage.allowed & same & f0.any(axis=0) & (V & F).any(axis=0)).any()
        base_c = stage.allowed & same & f0.any(axis=0)
        C = True
        for op in (p, q):
            ok = False
            if base_c.any():
                for k in closes_before:
                    if op in k:
                        Vk = stage.table([x for x in upper_before if x != k] + [t])
                        if (base_c & (Vk & ~F).any(axis=0)).any():
                            ok = True
                            break
            C &= ok
        out[f] = (bool(A.any()), bool(B), bool(C))
    return out


def conditions2(stage, upper_before, t):
    """Second version, after the advisor's close review: {f: (A, B, C', E')} for closes meeting A and B with f.

    C' (replaces C): as C, but the cut may be at any earlier upper knot holding the operand. C tried only the closes of the
       one kept order, and which knot births a name is not a function of the stage (a name born on (a,b) and closed by
       (a,c,x) is also born on (a,c) and closed by (a,b,x)), so C could refuse a close that another order pays; C' holds
       in every order.
    E' (prime and separate readings): an allowed pattern at which every state has q = s and some state has p = not s and
       f = s, and one with p and q exchanged [the reader credits only operand readings neither inside the other
       (closings_snapshot.py line 207) and only prime words (condition 2); dropping a letter of p's reading that q's lacks
       must leave the word allowed after the close, at a complete original where q's reading still forces q = s, so after
       the close p = not s there].
    C' and E' are computed only where A and B hold for the same free name; otherwise the entry is None."""
    V = stage.table(upper_before)
    out = {}
    for f in t:
        p, q = [v for v in t if v != f]
        P, Q, F = stage.bit(p), stage.bit(q), stage.bit(f)
        f0 = V & ~F
        A = stage.allowed.copy()
        for a in (False, True):
            for b in (False, True):
                A &= (f0 & (P == a) & (Q == b)).any(axis=0)
        same = ~(V & (P | Q)).any(axis=0)
        B = bool((stage.allowed & same & f0.any(axis=0) & (V & F).any(axis=0)).any())
        A = bool(A.any())
        if not (A and B):
            out[f] = (A, B, None, None)
            continue
        base_c = stage.allowed & same & f0.any(axis=0)
        C = True
        for op in (p, q):
            ok = False
            for k in upper_before:
                if op in k:
                    Vk = stage.table([x for x in upper_before if x != k] + [t])
                    if (base_c & (Vk & ~F).any(axis=0)).any():
                        ok = True
                        break
            C &= ok
        qfix, pfix = ~(V & Q).any(axis=0), ~(V & P).any(axis=0)
        E = bool((stage.allowed & qfix & (V & P & ~F).any(axis=0)).any()) and \
            bool((stage.allowed & pfix & (V & Q & ~F).any(axis=0)).any())
        out[f] = (A, B, C, E)
    return out
