"""Order-free reads of one stage: what its allowed states show on every three names, and which knots the others imply.

scan(knots) lists every three-name set whose allowed states miss a word, split three ways:
- implied: an unwritten triple missing exactly the two one-colour words (a knot's fact that is not written);
- mixed:   a triple missing a word that is not one-colour (a three-name fact of another kind);
- forced:  a pair missing a word (a tie).
Candidates come from sampled states through the archived C++ scanner (`growth.prepare().uncovered`, with no knot listed
as held, so written knots are scanned too); every missing word is confirmed by SAT. closure_faithful(knots) is True when
writing the implied triples makes the stage faithful: some state is allowed, no pair is tied, no mixed triple.
redundant(knots) lists the written knots that all the other knots imply (one SAT call each, with selector literals).
Nothing here reads an order: each function takes a set of knots.
"""
from ctypes import POINTER, c_int64, c_uint64
from itertools import combinations
from pathlib import Path
import random
import sys

import numpy as np
from pysat.solvers import Solver

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'experiments/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births'))
import growth  # noqa: E402


def lit(v, b):
    return (v + 1) if b else -(v + 1)


def solver_for(knots):
    s = Solver(name='cadical153')
    for a, b, c in knots:
        s.add_clause([a + 1, b + 1, c + 1]); s.add_clause([-(a + 1), -(b + 1), -(c + 1)])
    return s


def sample_states(s, names, n, rng, count=1024):
    rows, tries = [], 0
    while len(rows) < count and tries < 4 * count:
        tries += 1
        if s.solve(assumptions=[lit(v, rng.random() < 0.5) for v in rng.sample(names, min(10, len(names)))]):
            m = s.get_model()
            rows.append([1 if m[v] > 0 else 0 for v in range(n)])
    return np.array(rows, dtype=np.uint8)


def scan(knots, rng=None, count=1024):
    """Every three-name set missing a word, classed (word classes up to the flip: 0 one colour, 1 b = a != c,
    2 c = a != b, 3 a differs from both)."""
    rng = rng or random.Random(0)
    names = sorted({v for k in knots for v in k}); n = max(names) + 1
    s = solver_for(knots)
    try:
        if not s.solve():
            return {'sat': False, 'implied': [], 'mixed': [], 'forced': []}
        X = sample_states(s, names, n, rng, count)
        held = {tuple(sorted(k)) for k in knots}
        forced = []
        for a, b in combinations(names, 2):
            d = X[:, a] ^ X[:, b]
            for rel in (0, 1):
                if not (d == rel).any() and not s.solve(assumptions=[lit(a, 0), lit(b, rel)]):
                    forced.append((a, b, rel))
        lib = growth.prepare()
        mask = growth._columns(X)
        empty = np.zeros(1, dtype=np.int64)
        window = np.empty((4096, 2), dtype=np.int64)
        after = c_int64(0)
        cands = []
        while after.value >= 0:
            found = lib.uncovered(n, mask.shape[1], mask.ctypes.data_as(POINTER(c_uint64)),
                                  empty.ctypes.data_as(POINTER(c_int64)), 0, after.value,
                                  4096, window.ctypes.data_as(POINTER(c_int64)), after)
            cands.extend(window[:found].tolist())
        implied, mixed = [], []
        present = set(names)
        for key, miss in cands:
            ab, c = divmod(key, n); a, b = divmod(ab, n)
            if a not in present or b not in present or c not in present:
                continue
            missing = [w for w in range(4) if miss & (1 << w)
                       and not s.solve(assumptions=[lit(a, 0), lit(b, (w >> 1) & 1), lit(c, w & 1)])]
            if not missing:
                continue
            t = (a, b, c)
            if missing == [0]:
                if t not in held:
                    implied.append(t)
            else:
                mixed.append((t, missing))
        return {'sat': True, 'implied': implied, 'mixed': mixed, 'forced': forced}
    finally:
        s.delete()


def closure_faithful(knots, rng=None):
    r = scan(knots, rng)
    return r['sat'] and not r['forced'] and not r['mixed'], r


def redundant(knots):
    """The written knots implied by all the others."""
    names = sorted({v for k in knots for v in k}); n = max(names) + 1
    s = Solver(name='cadical153')
    sel = []
    for i, (a, b, c) in enumerate(knots):
        x = n + 1 + i
        sel.append(x)
        s.add_clause([a + 1, b + 1, c + 1, x]); s.add_clause([-(a + 1), -(b + 1), -(c + 1), x])
    out = []
    for i, (a, b, c) in enumerate(knots):
        ass = [-x for j, x in enumerate(sel) if j != i] + [sel[i], -(a + 1), -(b + 1), -(c + 1)]
        if not s.solve(assumptions=ass):
            out.append(tuple(knots[i]))
    s.delete()
    return out


def implied_among(knots, subset):
    """Those knots of `subset` (each in `knots`) that the other knots imply; selector literals only on the subset."""
    subset = [tuple(k) for k in subset]
    if not subset:
        return []
    sub = set(subset)
    names = sorted({v for k in knots for v in k}); n = max(names) + 1
    s = Solver(name='cadical153')
    sel = {}
    for k in knots:
        a, b, c = k
        if tuple(k) in sub:
            x = sel[tuple(k)] = n + 1 + len(sel)
            s.add_clause([a + 1, b + 1, c + 1, x]); s.add_clause([-(a + 1), -(b + 1), -(c + 1), x])
        else:
            s.add_clause([a + 1, b + 1, c + 1]); s.add_clause([-(a + 1), -(b + 1), -(c + 1)])
    out = []
    for k in subset:
        a, b, c = k
        ass = [-x for kk, x in sel.items() if kk != k] + [sel[k], -(a + 1), -(b + 1), -(c + 1)]
        if not s.solve(assumptions=ass):
            out.append(k)
    s.delete()
    return out
