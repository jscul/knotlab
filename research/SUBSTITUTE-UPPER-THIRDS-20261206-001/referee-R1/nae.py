"""Referee's own NAE stage helpers (no imports from the author's modules).

A knot N(a,b,c) forbids a=b=c. A stage is a list of knots. Names are 0-based; SAT variable v+1.
The lowers and tapes are read directly from the archived JSON files.
"""
import gzip
import json
from itertools import combinations
from pathlib import Path

from pysat.solvers import Solver

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
AMBIENT = ROOT / 'research/ALMOST-SURE-JOIN-SUPPLY-20261206-001/ambient/actual_three_full.json.gz'
ARCHIVE_47 = ROOT / 'research/ROUGH-JOINS-AND-CLOSINGS-20261206-001A/paid/rough-01-47/01.json.gz'


def read(path):
    path = Path(path)
    raw = path.read_bytes()
    return json.loads(gzip.decompress(raw) if path.suffix == '.gz' else raw)


def tape_of(rows):
    return tuple((tuple(p), z, bool(f)) for p, z, f in rows)


def lowers():
    """(base47, tape47, base139, tape139) read from the archives, not from the author's loader."""
    amb = read(AMBIENT)
    base139 = [tuple(k) for k in amb['lower']]
    base47 = [tuple(k) for k in amb['exterior']]
    assert base139[:54] == base47
    arch = read(ARCHIVE_47)
    tape47 = tape_of(arch['results'][0]['top']['winner']['both_paid_parents'][0]['physical_parent']['moves'])
    tape139 = tape_of(amb['physical_upper'])
    return base47, tape47, base139, tape139


def knot(move):
    (a, b), z, _ = move
    return tuple(sorted((a, b, z)))


def stage(base, tape, drop_lower=None, drop_birth=None):
    """Literal stage: lower (optionally without one zero-based lower knot) plus the tape's knots
    (optionally without one 1-based birth)."""
    lo = [k for i, k in enumerate(base) if i != drop_lower]
    up = [knot(m) for i, m in enumerate(tape, 1) if i != drop_birth]
    return lo + up


def clauses(knots):
    out = []
    for k in knots:
        out.append([v + 1 for v in k])
        out.append([-(v + 1) for v in k])
    return out


def lits(axes, word):
    return [(v + 1) if b == '1' else -(v + 1) for v, b in zip(axes, word, strict=True)]


class Stage:
    def __init__(self, knots, name='g4'):
        self.s = Solver(name=name, bootstrap_with=clauses(knots))

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.s.delete()

    def sat(self, assumptions=()):
        return self.s.solve(assumptions=list(assumptions))

    def model(self, assumptions=()):
        return self.s.get_model() if self.s.solve(assumptions=list(assumptions)) else None

    def allowed(self, axes, word, extra=()):
        return self.sat(lits(axes, word) + list(extra))


def original_lits(model, V):
    return [l for l in model[:V]]


def common_original(V, stA, litsA, stB, litsB):
    """Is there a complete original input U with (stA & litsA & U) and (stB & litsB & U) both SAT?
    Encoded as one formula: originals shared, grown names copied separately."""
    nA = max(max(k) for k in stA) + 1
    shift = nA - V  # grown names of copy B are shifted past copy A's names

    def mapB(v):
        return v if v < V else v + shift

    cl = clauses(stA) + clauses([tuple(mapB(v) for v in k) for k in stB])
    cl += [[l] for l in litsA]
    cl += [[(mapB(abs(l) - 1) + 1) * (1 if l > 0 else -1)] for l in litsB]
    with Solver(name='g4', bootstrap_with=cl) as s:
        if s.solve():
            m = s.get_model()
            return [l for l in m[:V]]
    return None


def faithful(knots, n, seed=0, init_models=48):
    """Exact whole-stage gate: every written triple keeps its six mixed words, every other triple
    of names 0..n-1 all eight. Models are sampled with random phases (Glucose honours them) only to
    avoid SAT calls; every triple-word not covered by a sampled model gets its own SAT call.
    Returns (True, stats) or (False, (triple, word))."""
    import numpy as np
    import random
    rng = random.Random(seed)
    tri = np.array(list(combinations(range(n), 3)), dtype=np.int32)
    I, J, K = tri[:, 0], tri[:, 1], tri[:, 2]
    index = {tuple(t): i for i, t in enumerate(map(tuple, tri.tolist()))}
    req = np.full(len(tri), 0xFF, dtype=np.uint8)
    for k in set(map(tuple, map(sorted, knots))):
        if max(k) < n:
            req[index[k]] = 0x7E  # words 001..110
    cover = np.zeros(len(tri), dtype=np.uint8)
    calls = 0

    def add(model):
        m = np.array([1 if x > 0 else 0 for x in model[:n]], dtype=np.uint8)
        w = (m[I] << 2) | (m[J] << 1) | m[K]
        np.bitwise_or(cover, (np.uint8(1) << w).astype(np.uint8), out=cover)

    with Solver(name='g4', bootstrap_with=clauses(knots)) as s:
        for _ in range(init_models):
            s.set_phases([(v + 1) if rng.random() < 0.5 else -(v + 1) for v in range(n)])
            if not s.solve():
                return False, ('unsatisfiable', None)
            add(s.get_model())
        while True:
            miss = req & ~cover
            idx = np.nonzero(miss)[0]
            if len(idx) == 0:
                return True, {'triples': len(tri), 'sat_calls': calls}
            i = int(idx[0])
            bits = int(miss[i])
            w = (bits & -bits).bit_length() - 1
            t = tuple(int(x) for x in tri[i])
            word = format(w, '03b')
            calls += 1
            if not s.solve(assumptions=lits(t, word)):
                return False, (t, word)
            add(s.get_model())
