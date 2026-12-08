"""Referee R1's own library for READY-DEPTH-TWO-20261208-001. Imports none of the author's modules.

Reads the stored tapes and the parts files as data; rebuilds stages; its own SAT oracle (Minisat22, every knot behind a
selector); its own whole-stage gate (every held triple keeps its six mixed words, every other triple all eight), by
coverage with a bank of models (numpy matrix products) and a SAT call for every class the bank leaves uncovered.
"""
import gzip
import json
from pathlib import Path

import numpy as np
from pysat.solvers import Minisat22

ROOT = Path('/home/jscul/p-vs-np-contact-first')
STUDY = ROOT / 'research/READY-DEPTH-TWO-20261208-001'
HIST = ROOT / 'research/ONE-HISTORY-DEPTH-20261207-001/histories'
OUT = STUDY / 'referee-R1'

LSEL, USEL, WSEL = 200_000, 300_000, 400_000


def lit(v, b):
    return (v + 1) if b else -(v + 1)


def load_tape(law, seed):
    """Start knots and accepted births as sorted triples, read directly from the stored history file."""
    if law == 'A':
        path = HIST / f'A_s{seed}_b3000.json.gz'
    else:
        (path,) = HIST.glob(f'{law}_s{seed}_b*.json.gz')
    d = json.loads(gzip.decompress(path.read_bytes()))
    start = [tuple(sorted(k)) for k in d['start']]
    births = [tuple(sorted(k)) for k in d['accepted']]
    return start, births, d


def base_reading(start, births, W):
    """Frozen reading: lower = every knot before the first knot naming W or more; upper = the rest, in tape order."""
    knots = start + births
    first = next(i for i, k in enumerate(knots) if max(k) >= W)
    # names must be numbered by first appearance (each new name is the next integer)
    seen = -1
    for k in knots:
        for v in sorted(k):
            if v > seen:
                assert v == seen + 1 or seen == -1 and v == 0 or v <= seen + 1, (k, seen)
                seen = max(seen, v)
    lower = knots[:first]
    upper = knots[first:]
    assert max(max(k) for k in lower) < W
    return lower, upper, first


def birth_parents(knots):
    """For each name, the other two names of the first knot naming it (its birth knot)."""
    par = {}
    for k in knots:
        for v in k:
            if v not in par:
                par[v] = tuple(x for x in k if x != v)
    return par


def load_parts(law, seed, W):
    d = json.loads(gzip.decompress((STUDY / 'parts' / f'{law}_s{seed}_W{W}.json.gz').read_bytes()))
    return d


class Oracle:
    """Allowed states of a stage: every lower, upper knot and an optional write behind its own selector."""

    def __init__(self, lower, upper, write=None):
        self.s = Minisat22()
        self.sel = []
        for base, ks in ((LSEL, lower), (USEL, upper)):
            for i, (a, b, c) in enumerate(ks):
                g = base + i
                self.s.add_clause([a + 1, b + 1, c + 1, -g])
                self.s.add_clause([-(a + 1), -(b + 1), -(c + 1), -g])
                self.sel.append(g)
        self.write = write
        if write is not None:
            a, b, c = write
            self.s.add_clause([a + 1, b + 1, c + 1, -WSEL])
            self.s.add_clause([-(a + 1), -(b + 1), -(c + 1), -WSEL])
        self.calls = 0

    def sat(self, lits, after=False, drop=()):
        drop = set(drop)
        assume = [g for g in self.sel if g not in drop]
        if self.write is not None:
            assume.append(WSEL if after else -WSEL)
        self.calls += 1
        return self.s.solve(assumptions=assume + list(lits))

    def delete(self):
        self.s.delete()


# ---------------------------------------------------------------- whole-stage gate

def _models(solver, n, count, rng):
    rows = []
    for _ in range(count):
        ph = [(v + 1) if rng.random() < 0.5 else -(v + 1) for v in range(n)]
        solver.set_phases(ph)
        assert solver.solve()
        m = solver.get_model()
        rows.append(np.array([x > 0 for x in m[:n]], dtype=bool))
    return np.array(rows)


def gate(knots, n=None, seed=0, m0=384, verbose=False):
    """Exact whole-stage gate. Returns (ok, info). ok is False when some held triple misses a mixed word or some other
    triple misses any of its eight words (classes are taken up to complement: a state and its complement are both
    allowed, since every knot is not-all-equal)."""
    from time import perf_counter
    t0 = perf_counter()
    knots = [tuple(sorted(k)) for k in knots]
    held = set(knots)
    if n is None:
        n = max(max(k) for k in knots) + 1
    rng = np.random.default_rng(seed)
    s = Minisat22()
    for a, b, c in knots:
        s.add_clause([a + 1, b + 1, c + 1])
        s.add_clause([-(a + 1), -(b + 1), -(c + 1)])
    if not s.solve():
        return False, {'reason': 'no state'}
    S = _models(s, n, m0, rng)
    t1 = perf_counter()
    UA, UB, UC, UK = [], [], [], []
    for a in range(n - 2):
        sub = S[:, a + 1:]
        E = (sub == S[:, a:a + 1]).astype(np.float32)
        D = 1.0 - E
        N = n - a - 1
        tri = np.triu(np.ones((N, N), dtype=bool), 1)
        EE = (E.T @ E) == 0
        DD = (D.T @ D) == 0
        DE = D.T @ E
        BO = DE == 0          # b odd: b differs from a, c equals a  -> class (1,0)
        CO = DE.T == 0        # c odd: c differs from a, b equals a  -> class (0,1)
        for cls, M in ((0, EE), (3, DD), (2, BO), (1, CO)):
            bi, ci = np.nonzero(M & tri)
            if len(bi):
                UA.append(np.full(len(bi), a, dtype=np.int32))
                UB.append((bi + a + 1).astype(np.int32))
                UC.append((ci + a + 1).astype(np.int32))
                UK.append(np.full(len(bi), cls, dtype=np.int8))
    if UA:
        A, B, C, K = (np.concatenate(x) for x in (UA, UB, UC, UK))
    else:
        A = B = C = np.zeros(0, dtype=np.int32)
        K = np.zeros(0, dtype=np.int8)
    # the all-equal class of a held triple is excluded by its own law
    if len(A):
        keep = np.array([not (k == 0 and (a, b, c) in held) for a, b, c, k in zip(A.tolist(), B.tolist(), C.tolist(), K.tolist())])
        A, B, C, K = A[keep], B[keep], C[keep], K[keep]
    t2 = perf_counter()
    uncovered0 = len(A)
    alive = np.ones(len(A), dtype=bool)
    sat_calls, lost = 0, None
    dab_all = (K >> 1) & 1
    dac_all = K & 1
    for i in range(len(A)):
        if not alive[i]:
            continue
        a, b, c, k = int(A[i]), int(B[i]), int(C[i]), int(K[i])
        dab, dac = (k >> 1) & 1, k & 1
        pins = [-(a + 1), (b + 1) if dab else -(b + 1), (c + 1) if dac else -(c + 1)]
        sat_calls += 1
        s.set_phases([(v + 1) if rng.random() < 0.5 else -(v + 1) for v in range(n)])
        if not s.solve(assumptions=pins):
            lost = (a, b, c, k)
            break
        x = np.array([v > 0 for v in s.get_model()[:n]], dtype=bool)
        rest = np.nonzero(alive)[0]
        xa = x[A[rest]]
        cov = ((xa ^ x[B[rest]]) == dab_all[rest].astype(bool)) & ((xa ^ x[C[rest]]) == dac_all[rest].astype(bool))
        alive[rest[cov]] = False
        assert not alive[i]
    s.delete()
    info = {'n': n, 'knots': len(knots), 'bank': int(m0), 'uncovered_by_bank': int(uncovered0), 'sat_calls': sat_calls,
            'lost': lost, 'seconds_models': round(t1 - t0, 1), 'seconds_scan': round(t2 - t1, 1),
            'seconds_total': round(perf_counter() - t0, 1)}
    if verbose:
        print(info, flush=True)
    return lost is None, info
