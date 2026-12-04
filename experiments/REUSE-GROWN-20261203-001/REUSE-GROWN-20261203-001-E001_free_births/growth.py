"""Free NAE births with exact whole-stage gates and independent offer randomness.

generate(base, weighting, cadence, b, seed, horizon) returns accepted sorted
triples and diagnostics. Base is the archived list of 0-based triples. A pair
cadence reads a whole two-offer batch. A failed batch returns all its names
and laws to their preceding state. Trace, when supplied, receives every
nonrepeat attempted batch and its decision.
"""

from bisect import bisect_left, insort
from collections import Counter
from ctypes import CDLL, POINTER, c_int, c_int64, c_uint8, c_uint64
from functools import cache
from hashlib import sha256
import fcntl
import os
from pathlib import Path
import random
import subprocess
import tempfile
from time import perf_counter

import numpy as np
from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
MODEL_COUNT = 192
WINDOW = 128


@cache
def prepare():
    """Build the C++ word reader once, atomically, for all workers on this host."""
    source = HERE / "gate_words.cpp"
    digest = sha256(source.read_bytes()).hexdigest()[:20]
    directory = Path(tempfile.gettempdir()) / f"reuse-grown-gate-{os.getuid()}"
    directory.mkdir(mode=0o700, exist_ok=True)
    library = directory / f"words-{digest}.so"
    with (directory / "build.lock").open("a") as lock:
        fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
        if not library.exists():
            part = library.with_suffix(f".{os.getpid()}.part")
            try:
                subprocess.run(
                    ["g++", "-std=c++17", "-O3", "-fPIC", "-shared", str(source), "-o", str(part)],
                    check=True,
                )
                part.replace(library)
            finally:
                part.unlink(missing_ok=True)
    lib = CDLL(str(library))
    lib.repair.argtypes = [c_int, c_int, POINTER(c_int), c_int, c_int,
                           POINTER(c_uint8), c_uint64, c_int]
    lib.repair.restype = c_int
    lib.uncovered.argtypes = [c_int, c_int, POINTER(c_uint64), POINTER(c_int64), c_int,
                              c_int64, c_int, POINTER(c_int64), POINTER(c_int64)]
    lib.uncovered.restype = c_int
    return lib


def clauses(knots):
    for a, b, c in knots:
        yield (a + 1, b + 1, c + 1)
        yield (-(a + 1), -(b + 1), -(c + 1))


def _model(solver, n):
    model = solver.get_model()
    return np.fromiter((x > 0 for x in model[:n]), dtype=np.uint8, count=n)


def _word_present(a, b, c, word, ones, total):
    same_b = ones[a] ^ ones[b]
    same_c = ones[a] ^ ones[c]
    return (same_b if word & 2 else total ^ same_b) & (same_c if word & 1 else total ^ same_c)


def _columns(states):
    # A padded lane must be an actual model. All-zero padding would invent
    # monochromatic witnesses, precisely the class absent on a held law.
    pad = (-len(states)) % 64
    if pad:
        states = np.concatenate((states, np.tile(states[0], (pad, 1))))
    packed = np.packbits(states.T, axis=1, bitorder="little")
    return np.ascontiguousarray(packed).view(np.uint64)


class ModelBank:
    """Reusable full solutions of an accepted prefix, extended on demand."""

    def __init__(self, seed, states=None, prefix=0):
        self.rng = np.random.default_rng(seed)
        self.states = states
        self.prefix = prefix

    def witnesses(self, knots, n):
        old = self.states
        size = MODEL_COUNT if old is None else len(old)
        states = self.rng.integers(0, 2, (size, n), dtype=np.uint8)
        if old is not None:
            states[:, :old.shape[1]] = old
        triples = np.ascontiguousarray(knots, dtype=np.int32)
        kept = prepare().repair(
            n, len(triples), triples.ctypes.data_as(POINTER(c_int)), self.prefix,
            size, states.ctypes.data_as(POINTER(c_uint8)),
            int(self.rng.integers(2**63)), 20 + min(2 * len(knots), 500),
        )
        return states[:kept]

    def check(self, knots, n, counts):
        """Return (verdict, full witnesses). Only SAT UNSAT can reject here."""
        counts["word_scans"] += 1
        states = self.witnesses(knots, n)
        solver = None
        extra = []
        try:
            if not len(states):
                solver = Solver(name="g4", bootstrap_with=clauses(knots))
                counts["sat_calls"] += 1
                if not solver.solve():
                    return False, None
                states = _model(solver, n)[None, :]
            joined = states
            mask = _columns(states)
            held = np.array(sorted((a * n + b) * n + c for a, b, c in knots), dtype=np.int64)
            window = np.empty((WINDOW, 2), dtype=np.int64)
            after = c_int64(0)
            ones = [0] * n
            total = 0
            while after.value >= 0:
                found = prepare().uncovered(
                    n, mask.shape[1], mask.ctypes.data_as(POINTER(c_uint64)),
                    held.ctypes.data_as(POINTER(c_int64)), len(held), after.value,
                    WINDOW, window.ctypes.data_as(POINTER(c_int64)), after,
                )
                for key, missing in window[:found].tolist():
                    ab, c = divmod(key, n)
                    a, b = divmod(ab, n)
                    for word in range(4):
                        if not missing & (1 << word) or _word_present(a, b, c, word, ones, total):
                            continue
                        if solver is None:
                            solver = Solver(name="g4", bootstrap_with=clauses(knots))
                        pins = [-(a + 1), b + 1 if word & 2 else -(b + 1),
                                c + 1 if word & 1 else -(c + 1)]
                        counts["sat_calls"] += 1
                        if not solver.solve(assumptions=pins):
                            return False, None
                        row = _model(solver, n)
                        extra.append(row)
                        bit = total + 1
                        total |= bit
                        for x in np.flatnonzero(row):
                            ones[x] |= bit
                if after.value >= 0 and extra:
                    joined = np.vstack((joined, *extra))
                    mask = _columns(joined)
                    extra.clear()
                    ones = [0] * n
                    total = 0
            if extra:
                joined = np.vstack((joined, *extra))
            # Saved witnesses only affect the speed of the next exact scan.
            # Retain a mixture of early rows and targeted SAT witnesses.
            if len(joined) > 2 * MODEL_COUNT:
                selection = self.rng.choice(len(joined), 2 * MODEL_COUNT, replace=False)
                joined = joined[selection]
            return True, joined
        finally:
            if solver is not None:
                solver.delete()


def _normalise(base):
    if (isinstance(base, tuple) and len(base) == 2 and isinstance(base[0], int)):
        base = base[1]
    knots = tuple(tuple(sorted(t)) for t in base)
    if not knots or any(len(t) != 3 or len(set(t)) != 3 for t in knots):
        raise ValueError("expected nonempty distinct-member triples")
    if len(set(knots)) != len(knots):
        raise ValueError("duplicate base knot")
    return knots


def faithful(knots):
    """Exact whole-stage reader on arbitrary held names, independent of growth."""
    stage = _normalise(knots)
    names = {x: i for i, x in enumerate(sorted({x for t in stage for x in t}))}
    compact = [tuple(names[x] for x in t) for t in stage]
    return ModelBank(304).check(compact, len(names), Counter())[0]


@cache
def _base_witnesses(knots):
    n = max(max(t) for t in knots) + 1
    if set(range(n)) != {x for t in knots for x in t}:
        raise ValueError("the generator expects contiguous base names starting at zero")
    ok, states = ModelBank(87).check(knots, n, Counter())
    if not ok:
        raise ValueError("base fails the registered whole-stage gate")
    return states


def _pairs(t):
    a, b, c = t
    return (((a, b), c), ((a, c), b), ((b, c), a))


class Held:
    def __init__(self, base):
        self.knots = []
        self.have = set()
        self.fans = {}
        self.centres = {}
        self.pairs = []
        self.n = 0
        for t in base:
            self.add(t)

    def add(self, t):
        self.knots.append(t)
        self.have.add(t)
        self.n = max(self.n, t[-1] + 1)
        for p, z in _pairs(t):
            if p not in self.fans:
                self.fans[p] = set()
                insort(self.pairs, p)
            self.fans[p].add(z)
            self.centres.setdefault(z, set()).add(p)

    def undo(self, old_n):
        t = self.knots.pop()
        self.have.remove(t)
        for p, z in _pairs(t):
            fan = self.fans[p]
            fan.remove(z)
            self.centres[z].remove(p)
            if not self.centres[z]:
                del self.centres[z]
            if not fan:
                del self.fans[p]
                self.pairs.pop(bisect_left(self.pairs, p))
        self.n = old_n

    def draw(self, weighting, b_old, rng):
        if weighting == "pair":
            members = list(rng.choice(self.pairs))
        else:
            members = [rng.randrange(self.n)]
        nxt = self.n
        while len(members) < 3:
            if rng.random() < b_old:
                members.append(rng.randrange(self.n))
            else:
                members.append(nxt)
                nxt += 1
        t = tuple(sorted(members))
        return None if len(set(t)) < 3 or t in self.have else t

    def bad_fan(self, added):
        """A permanently forbidden word certified solely by three displayed laws.

        If (x,y,u), (x,y,v), (u,v,w) are held, x=y forces u=v=1-x,
        then w=x. For w outside {x,y} this excludes a mixed word on the
        triple (x,y,w), impossible at a faithful stage. The starting stage
        was faithful so every new obstruction uses an added law.
        """
        for t in added:
            for (x, y), z in _pairs(t):
                # t is one of the two laws sharing a pair.
                for v in self.fans[x, y]:
                    if v == z:
                        continue
                    link = (v, z) if v < z else (z, v)
                    if any(w != x and w != y for w in self.fans.get(link, ())):
                        return True
                # t is the law on two same-fan followers x,y and on z.
                # A shared centre p gives both laws (p,x) and (p,y).
                for p in self.centres[x] & self.centres[y]:
                    if z not in p:
                        return True
        return False


def _prefix_is_faithful(first_stage, last, n_first, counts):
    # The final pair passed the whole gate. Removing its last law only
    # enlarges projections. The sole possible unlisted restriction in the
    # first stage is precisely the removed law, if all its members existed.
    if last[-1] >= n_first:
        return True
    counts["prefix_sat_calls"] += 1
    with Solver(name="g4", bootstrap_with=clauses(first_stage)) as solver:
        return solver.solve(assumptions=[-(x + 1) for x in last])


def generate(base, weighting, cadence, b, seed, horizon, *, trace=None, witness_count=0):
    """Generate one history. Any positive-probability fresh offer is available."""
    base = _normalise(base)
    weighting = {"W_pair": "pair", "W_one": "one"}.get(weighting, weighting)
    cadence = {"each": 1, "pair": 2, "batch": 2}.get(cadence, cadence)
    if weighting not in ("one", "pair") or cadence not in (1, 2):
        raise ValueError("weighting is one/pair and cadence is 1/2")
    if not 0 < b < 1 or int(horizon) != horizon or horizon < 0:
        raise ValueError("b must be inside (0,1), horizon a nonnegative integer")
    timer = perf_counter()
    rng = random.Random(seed)
    bank = ModelBank(8431, _base_witnesses(base), len(base))
    stage = Held(base)
    counts = Counter()
    failed_prefixes = []
    born = []
    while len(born) < horizon:
        size = min(cadence, horizon - len(born))
        batch, before = [], []
        while len(batch) < size:
            counts["raw_offers"] += 1
            t = stage.draw(weighting, b, rng)
            if t is None:
                counts["repeat_offers"] += 1
                continue
            before.append(stage.n)
            stage.add(t)
            batch.append(t)
        counts["batch_attempts"] += 1
        states = None
        if stage.bad_fan(batch):
            ok = False
            reason = "three_held_laws"
        elif all(t[-1] >= old_n for t, old_n in zip(batch, before)):
            # With one new z in (a,b,z), prior words always extend. A word
            # on (x,y,z) outside the new law can be lost only if pinning x,y
            # forces both a and b to z. Since the old stage was faithful,
            # that needs two old laws (x,y,a),(x,y,b), the fan just tested.
            # With two new names the remaining free name supplies a witness.
            ok = True
            reason = "fresh"
        else:
            ok, states = bank.check(stage.knots, stage.n, counts)
            reason = "word_scan"
        if trace is not None:
            trace(tuple(batch), ok, reason)
        if not ok:
            counts["rejected_batches"] += 1
            counts["rejected_offers"] += size
            counts["rejected_" + reason] += 1
            for n in reversed(before):
                stage.undo(n)
            continue
        if size == 2 and not _prefix_is_faithful(stage.knots[:-1], batch[-1], before[1], counts):
            failed_prefixes.append(len(born) + 1)
        if states is not None:
            bank.states = states
            bank.prefix = len(stage.knots)
        counts["accepted_batches"] += 1
        counts["accepted_" + reason] += 1
        born.extend(batch)
    result = {key: int(counts[key]) for key in (
        "raw_offers", "repeat_offers", "batch_attempts", "accepted_batches",
        "rejected_batches", "rejected_offers", "rejected_three_held_laws",
        "rejected_word_scan", "accepted_fresh", "accepted_word_scan",
        "word_scans", "sat_calls", "prefix_sat_calls",
    )}
    result.update(accepted_births=len(born), final_names=stage.n,
                  failed_intermediate_prefixes=failed_prefixes)
    if witness_count:
        rows = bank.states if bank.prefix == len(stage.knots) else bank.witnesses(stage.knots, stage.n)
        if not len(rows):
            with Solver(name="g4", bootstrap_with=clauses(stage.knots)) as solver:
                if not solver.solve():
                    raise AssertionError("accepted stage lacks an allowed state")
                rows = _model(solver, stage.n)[None, :]
        indices = np.linspace(0, len(rows) - 1, min(witness_count, len(rows)), dtype=int)
        masks = np.packbits(rows[indices], axis=1, bitorder="little")
        result["terminal_states"] = [int.from_bytes(mask.tobytes(), "little") for mask in masks]
    result["seconds"] = round(perf_counter() - timer, 6)
    return born, result
