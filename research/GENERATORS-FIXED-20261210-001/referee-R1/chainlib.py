"""Referee R1: own tools for repeating chains (no code of the authors imported).

A template: b names per block, inner knots (local 0..b-1), cross knots (local 0..2b-1, spanning block i and i+1).
Names of the endless chain: (block, local). A query fixes values on a few names and asks whether some state of the
two-way endless chain has those values. When every block state extends both ways, a query on blocks i1 < ... < im is
decided by filters f_i (block states consistent with the fixed values) and boolean powers M^d of the transfer matrix:
f_i1 M^d1 f_i2 ... nonzero. Boolean powers are eventually periodic, so every gap can be reduced to a canonical gap.
"""
from itertools import product, combinations
import numpy as np


class Chain:
    def __init__(self, b, inner, cross):
        self.b = b
        self.inner = [tuple(k) for k in inner]
        self.cross = [tuple(k) for k in cross]
        nae = lambda a, ks: all(not (a[x] == a[y] == a[z]) for x, y, z in ks)
        self.blocks = [a for a in product((0, 1), repeat=b) if nae(a, self.inner)]
        self.nb = len(self.blocks)
        B = self.blocks
        self.M = np.array([[nae(a + c, self.cross) for c in B] for a in B], dtype=bool)
        self.Barr = np.array(B, dtype=np.uint8)
        self.extends = bool(self.M.any(axis=1).all() and self.M.any(axis=0).all())
        # boolean powers and their eventual period
        P = [np.eye(self.nb, dtype=bool)]
        seen = {P[0].tobytes(): 0}
        while True:
            nxt = (P[-1].astype(np.int64) @ self.M.astype(np.int64)) > 0
            key = nxt.tobytes()
            if key in seen:
                self.index = seen[key]
                self.period = len(P) - seen[key]
                break
            seen[key] = len(P)
            P.append(nxt)
        self.P = P  # P[d] = M^d for d < index + period

    def power(self, d):
        if d < len(self.P):
            return self.P[d]
        return self.P[self.index + (d - self.index) % self.period]

    def canon_gap(self, d):
        if d < len(self.P):
            return d
        return self.index + (d - self.index) % self.period

    def filt(self, fixed_local):
        """fixed_local: dict local name -> value. Mask over block states."""
        m = np.ones(self.nb, dtype=bool)
        for v, val in fixed_local.items():
            m &= (self.Barr[:, v] == val)
        return m

    def feasible(self, fixed):
        """fixed: dict (block, local) -> value. Exists an endless state? (requires self.extends)"""
        byb = {}
        for (blk, loc), val in fixed.items():
            d = byb.setdefault(blk, {})
            if loc in d and d[loc] != val:
                return False
            d[loc] = val
        bl = sorted(byb)
        v = self.filt(byb[bl[0]])
        for i in range(1, len(bl)):
            if not v.any():
                return False
            v = (v.astype(np.int64) @ self.power(bl[i] - bl[i - 1]).astype(np.int64) > 0) & self.filt(byb[bl[i]])
        return bool(v.any())


MIXED = [w for w in product((0, 1), repeat=3) if len(set(w)) > 1]
MONO = [(0, 0, 0), (1, 1, 1)]
ALLW = list(product((0, 1), repeat=3))


def words_of(ch, u, extra_forbid_mono=()):
    """Set of words triple u (names (block, local)) takes on endless states on which every triple in extra_forbid_mono
    is not one-colour."""
    out = set()
    for w in ALLW:
        fx = {}
        ok = True
        for nm, val in zip(u, w):
            if nm in fx and fx[nm] != val:
                ok = False
            fx[nm] = val
        if not ok:
            continue
        # enumerate non-mono words of the forbidden triples
        names_t = []
        for t in extra_forbid_mono:
            names_t.append(t)
        found = False
        for combo in product(*[MIXED for _ in names_t]):
            f2 = dict(fx)
            good = True
            for t, wt in zip(names_t, combo):
                for nm, val in zip(t, wt):
                    if nm in f2 and f2[nm] != val:
                        good = False
                        break
                    f2[nm] = val
                if not good:
                    break
            if good and ch.feasible(f2):
                found = True
                break
        if found:
            out.add(w)
    return out


def name(b, g):
    """global index g = block*b + local -> (block, local) (block may be negative)."""
    return (g // b, g % b)


def knots_on(ch, lo, hi):
    """Set of knots (as sorted tuples of (block, local)) with all names in blocks lo..hi."""
    K = set()
    b = ch.b
    for i in range(lo, hi + 1):
        for k in ch.inner:
            K.add(tuple(sorted((i, v) for v in k)))
        if i + 1 <= hi:
            for k in ch.cross:
                K.add(tuple(sorted((i + v // b, v % b) for v in k)))
    return K
