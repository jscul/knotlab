"""above.py: the law checks one layer up.  CHECK-ABOVE-20261203-001.

A stage of height h is a set of knots (three distinctions each, read under not-all-equal) on 3 * 3^h distinctions;
its readings at layer h - 1 are block majorities (`tied.Tower`).  The **layer above** is a stage U on the 3 * 3^(h-1)
distinctions of layer h - 1 (at height 2, P6 itself); it **allows** the states of its distinctions that break none of
its knots.  A state of the layer above is **realised below** when some state the lower stage allows has exactly those
readings.  The check from above refuses a birth when some state the layer above allows would no longer be realised
below.  A layer is **finished** when the states its readings take are exactly the states the layer above allows: every
one realised (kept by the check), and no other (every knot of U bound in the lower stage, since U's states are those
breaking none of its knots).

`Above` keeps one realising lower state for every state of the layer above and re-solves only the states whose kept
lower state a new knot breaks, so a check costs a few SAT calls.  `missing(K)` is the exact list of unrealised states.
"""
import sys, itertools
from pathlib import Path
import numpy as np
from pysat.solvers import Solver
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/TIED-COPIES-20261203-001'))
_argv = sys.argv[:]
import tied
sys.argv = _argv

P6 = tied.PATTERNS['P6']


def nae_states(n, knots):
    """every state of n distinctions breaking no knot, as an (m, n) bool array (by SAT with blocking clauses)"""
    cl = []
    for t in knots:
        a, b, c = (x + 1 for x in t); cl.append([a, b, c]); cl.append([-a, -b, -c])
    held = sorted({x for k in knots for x in k}); free = [v for v in range(n) if v not in set(held)]
    out = []
    with Solver(name='g4', bootstrap_with=cl) as s:
        while s.solve():
            m = s.get_model(); row = [m[v] > 0 for v in held]
            out.append(row); s.add_clause([-(v + 1) if m[v] > 0 else (v + 1) for v in held])
    H = np.array(out, dtype=bool).reshape(-1, len(held))
    full = []
    for bits in itertools.product((False, True), repeat=len(free)):
        F = np.zeros((len(H), n), dtype=bool); F[:, held] = H
        if free:
            F[:, free] = np.array(bits, dtype=bool)
        full.append(F)
    return np.concatenate(full) if full else H


def cross_blocks(upper, h):
    """the block triples (as sorted triples of layer h-1 distinctions) of the upper knots"""
    return {tuple(sorted(k)) for k in upper}


def blocks_of(t):
    return tuple(sorted(x // 3 for x in t))


class Above:
    """the check from above for stages of height h beneath the upper stage `upper` (knots on layer h - 1)"""

    def __init__(self, upper, h, pool):
        self.h = h; self.upper = [tuple(sorted(k)) for k in upper]
        self.pool = [tuple(sorted(k)) for k in pool]; self.idx = {t: i for i, t in enumerate(self.pool)}
        self.n_up = 3 * 3 ** (h - 1); self.n = 3 * 3 ** h
        self.S = nae_states(self.n_up, self.upper)                       # states the layer above allows
        self.tw = tied.Tower(self.pool, h, {h - 1: self.upper})
        self.read_lits = self.tw.layers[h - 1]                           # layer h-1 readings, as solver literals
        self.wit = [None] * len(self.S)                                   # a realising lower state per upper state
        self.calls = 0
        self.crossing_blocks = cross_blocks(self.upper, h)

    def assume(self, i):
        return [l if v else -l for l, v in zip(self.read_lits, self.S[i])]

    def act(self, K):
        return [self.tw.sel[self.idx[tuple(sorted(t))]] for t in K]

    def _solve(self, i, act):
        self.calls += 1
        if self.tw.s.solve(assumptions=act + self.assume(i)):
            m = self.tw.s.get_model()
            return np.array([m[v] > 0 for v in range(self.n)], dtype=bool)
        return None

    def missing(self, K, update=True):
        """the indices of the upper states not realised by stage K (exact); keeps witnesses when update"""
        act = self.act(K); out = []
        Karr = np.array([tuple(sorted(t)) for t in K], dtype=int).reshape(-1, 3)
        for i in range(len(self.S)):
            w = self.wit[i]
            if w is not None and len(Karr):
                v = w[Karr]
                if not (v.all(axis=1) | (~v).all(axis=1)).any():
                    continue
            elif w is not None:
                continue
            w = self._solve(i, act)
            if w is None:
                out.append(i)
            elif update:
                self.wit[i] = w
        return out

    def admits(self, K, batch):
        """True when every upper state stays realised after adding batch to K (K is assumed to realise every one)"""
        new = K + list(batch); act = self.act(new)
        B = np.array([tuple(sorted(t)) for t in batch], dtype=int).reshape(-1, 3)
        redo = []
        for i in range(len(self.S)):
            w = self.wit[i]
            if w is None:
                redo.append(i); continue
            v = w[B]
            if (v.all(axis=1) | (~v).all(axis=1)).any():
                redo.append(i)
        got = {}
        for i in redo:
            w = self._solve(i, act)
            if w is None:
                return False
            got[i] = w
        for i, w in got.items():                                           # keep the new witnesses only on success
            self.wit[i] = w
        return True

    def bound(self, K):
        """the number of upper knots bound in stage K (no lower state with that knot's three readings all equal)"""
        act = self.act(K)
        return sum(self.tw.bound(self.tw.lits(self.h - 1, u), act) for u in self.upper)

    def finished(self, K):
        return self.bound(K) == len(self.upper) and not self.missing(K)

    def top_bound(self, K):
        return self.tw.bound(self.tw.top, self.act(K))

    def on_crossing(self, t):
        return blocks_of(t) in self.crossing_blocks


def certificate(K, pool):
    """(dead by the certificate, admissible knots C, crossings K + C binds) at height 2 beneath P6, or None when K
    already fails to realise a state.  A finished stage containing K lies inside K + C (`dead.py`)."""
    ab = Above(P6, 2, pool)
    if ab.missing(K):
        return None
    held = set(tuple(sorted(t)) for t in K)
    C = [t for t in pool if t not in held and ab.admits(list(K), [t])]
    b = ab.bound(list(K) + C)
    return b < len(P6), len(C), b


class Bounded(Above):
    """the check from above read with bounded lifts: a state of P6 counts as realised only by a lower state with at
    most k minority members (blocks not constant).  k = 9 is the check itself (`Above`); k = 0 keeps only the lifts with
    every block constant, so it refuses exactly the knots off the crossings' blocks.  Exact, by listing the lifts."""

    def __init__(self, upper, h, pool, k):
        super().__init__(upper, h, pool)
        assert h == 2
        self.k = k; codes = []; owner = []
        for i, s in enumerate(self.S):
            base = 0
            for j, v in enumerate(s):
                if v:
                    base |= 7 << (3 * j)
            for r in range(k + 1):
                for blks in itertools.combinations(range(9), r):
                    for pos in itertools.product(range(3), repeat=r):
                        c = base
                        for bj, m in zip(blks, pos):
                            c ^= 1 << (3 * bj + m)
                        codes.append(c); owner.append(i)
        self.codes = np.array(codes, dtype=np.uint32); self.owner = np.array(owner, dtype=np.int32)
        self.alive = np.ones(len(codes), bool)

    def _kill(self, knots, idx):
        c = self.codes[idx]; dead = np.zeros(len(idx), bool)
        for t in knots:
            x, y, z = ((c >> np.uint32(v)) & np.uint32(1) for v in t)
            dead |= (x == y) & (y == z)
        return dead

    def admits(self, K, batch, commit=True):
        idx = np.nonzero(self.alive)[0]
        dead = self._kill([tuple(sorted(t)) for t in batch], idx)
        left = np.bincount(self.owner[idx[~dead]], minlength=len(self.S))
        if (left == 0).any():
            return False
        if commit:
            self.alive[idx[dead]] = False
        return True

    def missing(self, K, update=True):
        alive = ~self._kill([tuple(sorted(t)) for t in K], np.arange(len(self.codes)))
        if update:
            self.alive = alive
        left = np.bincount(self.owner[alive], minlength=len(self.S))
        return [i for i in range(len(self.S)) if left[i] == 0]
