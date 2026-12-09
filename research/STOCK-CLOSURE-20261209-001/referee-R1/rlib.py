"""Referee R1's own helpers for STOCK-CLOSURE-20261209-001 (written independently of closure.py and attach.py).

Encoding: a knot (a, b, c) is the not-all-equal law on three names, i.e. the clauses (a or b or c) and (not a or not b or not c).
Name v is SAT variable v + 1. A five-bit word w on S means name S[i] is true exactly when w[i] == '1'.
Solver: Minisat 2.2 (the study used CaDiCaL 1.9.5 for its cores and Glucose 4 inside the archived reader).
"""
from itertools import combinations, product
from pathlib import Path
import gzip
import json
import random

from pysat.solvers import Minisat22

ROOT = Path(__file__).resolve().parents[3]
SETS = ROOT / 'research/PINNED-PARITY-20261209-001/referee-R1/check1_sets_all.json'
OUT = ROOT / 'research/STOCK-CLOSURE-20261209-001/out'


def history_path(h):
    law, seed = h.split('_s')
    if law == 'A':
        return ROOT / f'research/ONE-HISTORY-DEPTH-20261207-001/histories/A_s{seed}_b3000.json.gz'
    return ROOT / f'research/SELF-LAYER-LAW-20261208-001/histories/W0.5_c0.9_s{seed}_b1600.json.gz'


def stage(h, read=200):
    """The stage at name `read`: every write before the first write that holds a name >= read."""
    d = json.loads(gzip.decompress(history_path(h).read_bytes()))
    writes = [tuple(sorted(t)) for t in d['start']] + [tuple(sorted(t)) for t in d['accepted']]
    out = []
    for t in writes:
        if max(t) >= read:
            break
        out.append(t)
    assert len(set(out)) == len(out)
    return out


def L(v, bit):
    return v + 1 if bit else -(v + 1)


class Sel:
    """Minisat with one selector variable per knot."""
    def __init__(self, knots):
        self.knots = list(knots)
        top = max(v for t in self.knots for v in t) + 1
        self.sel = [top + 1 + i for i in range(len(self.knots))]
        self.s = Minisat22()
        for (a, b, c), x in zip(self.knots, self.sel):
            self.s.add_clause([-x, a + 1, b + 1, c + 1])
            self.s.add_clause([-x, -(a + 1), -(b + 1), -(c + 1)])

    def sat(self, on, lits):
        return self.s.solve(assumptions=[self.sel[i] for i in on] + list(lits))

    def close(self):
        self.s.delete()


def plain(knots):
    s = Minisat22()
    for a, b, c in knots:
        s.add_clause([a + 1, b + 1, c + 1]); s.add_clause([-(a + 1), -(b + 1), -(c + 1)])
    return s


def allowed_words(knots, S):
    s = plain(knots)
    ok = {''.join(map(str, w)) for w in product((0, 1), repeat=len(S)) if s.solve(assumptions=[L(v, b) for v, b in zip(S, w)])}
    s.delete()
    return ok


def missing_words(knots, S):
    a = allowed_words(knots, S)
    return sorted(''.join(map(str, w)) for w in product((0, 1), repeat=len(S)) if ''.join(map(str, w)) not in a)


def parts_free(knots, S):
    a = allowed_words(knots, S)
    for i in range(len(S)):
        proj = {w[:i] + w[i + 1:] for w in a}
        if len(proj) != 2 ** (len(S) - 1):
            return False
    return True


def deletion_core(P, S, miss, order):
    """Drop knots in `order`; keep a knot only if dropping it lets some missed word back."""
    sel = Sel(P)
    on = set(range(len(P)))
    wl = [[L(v, int(b)) for v, b in zip(S, w)] for w in miss]
    for i in order:
        on.discard(i)
        if any(sel.sat(on, lits) for lits in wl):
            on.add(i)
    sel.close()
    return sorted(on)


def implied_closure(P, C):
    """C plus every knot of P (not in C) whose not-all-equal law C already forces."""
    names = {v for t in C for v in t}
    s = plain(C)
    add = []
    for t in P:
        if t in C or not set(t) <= names:
            continue
        a, b, c = t
        # all-equal is impossible under C exactly when (a,b,c) = (0,0,0) is impossible (the laws are flip-symmetric)
        if not s.solve(assumptions=[-(a + 1), -(b + 1), -(c + 1)]):
            assert not s.solve(assumptions=[a + 1, b + 1, c + 1])
            add.append(t)
    s.delete()
    return sorted(set(C) | set(add))


def faithful(knots, seed=0, pool=96):
    """Own exact reader: every triple of held names shows every one of its four classes (up to a global flip) in some
    state, except the all-equal class on a written knot. Returns (verdict, first failure or None)."""
    knots = [tuple(sorted(t)) for t in knots]
    names = sorted({v for t in knots for v in t})
    idx = {v: i for i, v in enumerate(names)}
    kk = [tuple(idx[v] for v in t) for t in knots]
    written = set(kk)
    n = len(names)
    s = Minisat22()
    for a, b, c in kk:
        s.add_clause([a + 1, b + 1, c + 1]); s.add_clause([-(a + 1), -(b + 1), -(c + 1)])
    rng = random.Random(seed)
    cols = [0] * n
    m = 0

    def add_model(model):
        nonlocal m
        for i in range(n):
            if model[i] > 0:
                cols[i] |= 1 << m
        m += 1

    for _ in range(pool):
        s.set_phases([(i + 1) if rng.random() < 0.5 else -(i + 1) for i in range(n)])
        if not s.solve():
            s.delete()
            return False, 'unsatisfiable'
        add_model(s.get_model())
    for a, b, c in combinations(range(n), 3):
        full = (1 << m) - 1
        dab = cols[a] ^ cols[b]; dac = cols[a] ^ cols[c]
        need = []
        if not (~dab & ~dac & full) and (a, b, c) not in written:
            need.append((0, 0))
        if not (~dab & dac & full):
            need.append((0, 1))
        if not (dab & ~dac & full):
            need.append((1, 0))
        if not (dab & dac & full):
            need.append((1, 1))
        for db, dc in need:
            if s.solve(assumptions=[-(a + 1), (b + 1) if db else -(b + 1), (c + 1) if dc else -(c + 1)]):
                add_model(s.get_model())
            else:
                s.delete()
                return False, ((names[a], names[b], names[c]), (0, db, dc))
    s.delete()
    return True, None
