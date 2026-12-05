"""Exact unconditioned gate on independent one-knot extensions of a fixed roster."""

from ctypes import POINTER, c_int64, c_uint64
from functools import cache
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
from pathlib import Path


EXPERIMENTS = Path(__file__).resolve().parents[3]
COVERAGE = EXPERIMENTS / "FRESH-SPONSOR-446-20261204-001"
COVERAGE = COVERAGE / "FRESH-SPONSOR-446-20261204-001-E001_fresh_sponsor/gate/coverage.py"
FORMAT = "nae-independent-offer-gate-v1"


@cache
def _coverage():
    spec = spec_from_file_location("_immediate_joint_word_coverage", COVERAGE)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _mask(law):
    return sum(1 << name for name in law)


def _columns(models, width, growth):
    import numpy as np

    size = (width + 7) // 8
    data = b"".join(model.to_bytes(size, "little") for model in models)
    rows = np.frombuffer(data, dtype=np.uint8).reshape(len(models), size)
    rows = np.unpackbits(rows, axis=1, bitorder="little")[:, :width]
    return growth._columns(rows)


def _complete(compact, names, models):
    """Supplement filtered models in missing-word order on a fresh trial solver."""
    from pysat.solvers import Glucose4

    coverage = _coverage()
    growth = coverage._load(coverage.GROWTH)
    width = len(names)
    held_keys = sorted((a * width + b) * width + c for a, b, c in compact)
    held = (c_int64 * len(held_keys))(*held_keys)
    out = (c_int64 * 2)()
    next_key = c_int64()
    begin = 0
    calls = 0
    solver = None
    read = growth.prepare().uncovered
    try:
        while True:
            columns = _columns(models, width, growth)
            found = read(width, columns.shape[1], columns.ctypes.data_as(POINTER(c_uint64)),
                         held, len(held), begin, 1, out, next_key)
            if not found:
                return None, calls
            begin, missing = out
            ab, c = divmod(begin, width)
            a, b = divmod(ab, width)
            first_word = (missing & -missing).bit_length() - 1
            bits = f"{first_word:03b}"
            pins = [v + 1 if bit == "1" else -v - 1 for v, bit in zip((a, b, c), bits)]
            if solver is None:
                solver = Glucose4(bootstrap_with=list(growth.clauses(compact)))
            calls += 1
            if not solver.solve(assumptions=pins):
                return ((names[a], names[b], names[c]), bits), calls
            models.append(sum(1 << (lit - 1) for lit in solver.get_model() if lit > 0))
            # All earlier triples remain covered. Recheck this triple from
            # the same key in case another word is still missing there.
    finally:
        if solver is not None:
            solver.delete()


class WordGate:
    def __init__(self, stage):
        coverage = _coverage()
        self._base, self._names, _ = coverage._stage(stage)
        self._base_sha256 = coverage._digest(self._base)
        self._written = set(self._base)
        self._models = None
        self._extensions = {}

    def _trial(self, knot):
        coverage = _coverage()
        knot = tuple(sorted(coverage._knot(knot)))
        if knot in self._written:
            raise ValueError("the offered knot is already written")
        stage, names, compact = coverage._stage(self._base + (knot,))
        return knot, stage, names, compact

    def _pool(self, names):
        if self._models is None:
            baseline = _coverage().positive(self._base)
            if not baseline["passes"]:
                raise ValueError("the immutable preceding roster is not faithful")
            self._models = tuple(int(state, 16) for state in baseline["models"])
        if names not in self._extensions:
            original = {name: i for i, name in enumerate(self._names)}
            positions = {name: i for i, name in enumerate(names)}
            destinations = tuple(positions[name] for name in self._names)
            fresh = tuple(positions[name] for name in names if name not in original)
            extras = tuple(sum(bit << i for i, bit in zip(fresh, bits))
                           for bits in product((0, 1), repeat=len(fresh)))
            if destinations == tuple(range(len(self._names))):
                carried = self._models
            else:
                carried = tuple(sum((state >> i & 1) << j for i, j in enumerate(destinations))
                                for state in self._models)
            self._extensions[names] = tuple(state | extra for state in carried for extra in extras)
        return self._extensions[names]

    def check(self, knot):
        """Certify a positive gate or give the first missing complement class."""
        coverage = _coverage()
        knot, stage, names, compact = self._trial(knot)
        pool = self._pool(names)
        offer = _mask(compact[-1])
        models = [state for state in pool if (state & offer) not in (0, offer)]
        if not models:
            raise ValueError("a new knot has no mixed word on the preceding faithful roster")
        missing, calls = _complete(compact, names, models)
        common = {"format": FORMAT, "base_sha256": self._base_sha256, "knot": list(knot), "sat_calls": calls}
        full = (1 << len(names)) - 1
        if missing is None:
            encoded = [hex(s) for s in sorted({min(state, full ^ state) for state in models})]
            certificate = {"format": coverage.POSITIVE_FORMAT, "stage_sha256": coverage._digest(stage),
                           "names": list(names), "passes": True, "sat_calls": calls, "models": encoded,
                           "model_count": len(encoded), "models_sha256": coverage._digest(encoded)}
            return {**common, "passes": True, "certificate": certificate}

        triple, word = missing
        positions = {name: i for i, name in enumerate(names)}
        selected = _mask(positions[name] for name in triple)
        ones = _mask(positions[name] for name, bit in zip(triple, word) if bit == "1")
        state = next((s for rep in pool for s in (rep, full ^ rep) if (s & selected) == ones), None)
        if state is None:
            raise ValueError("the missing required word has no preceding witness")
        preceding = {"names": list(names), "free_names": sorted(set(names) - set(self._names)), "state": hex(state)}
        certificate = coverage.negative(stage, triple, word)
        return {**common, "passes": False, "missing_triple": list(triple), "missing_word": word,
                "preceding_sat": preceding, "certificate": certificate}

    def verify(self, knot, result):
        """Replay model and RUP evidence, or rerun a proof-bound UNSAT query."""
        coverage = _coverage()
        knot, stage, names, compact = self._trial(knot)
        if (result["format"] != FORMAT or result["base_sha256"] != self._base_sha256
                or result["knot"] != list(knot) or type(result["passes"]) is not bool):
            raise ValueError("gate result does not match this independent trial")
        certificate = result["certificate"]
        if result["passes"]:
            return coverage.verify_positive(stage, certificate)

        triple = result["missing_triple"]
        word = result["missing_word"]
        if certificate["names"] != triple or certificate["word"] != word or not certificate["required"]:
            raise ValueError("the saved negative proof is for a different gate obligation")
        preceding = result["preceding_sat"]
        if preceding["names"] != list(names) or preceding["free_names"] != sorted(set(names) - set(self._names)):
            raise ValueError("the preceding witness uses different names")
        state = int(preceding["state"], 16)
        positions = {name: i for i, name in enumerate(names)}
        literal_word = "".join(str(state >> positions[name] & 1) for name in triple)
        masks = [_mask(law) for law in compact]
        if (not 0 <= state < 1 << len(names) or preceding["state"] != hex(state) or literal_word != word
                or any((state & mask) in (0, mask) for mask in masks[:-1])
                or (state & masks[-1]) not in (0, masks[-1])):
            raise ValueError("the preceding witness fails its literal replay")

        replay = coverage.verify_negative(stage, certificate)
        method = "rup"
        if not replay["proof_verified"]:
            # A bound limits the portable proof receipt, not the exact gate.
            from pysat.solvers import Solver

            _, formula, _ = coverage._negative_query(stage, triple, word)
            with Solver(name="maplesat", bootstrap_with=formula) as solver:
                if solver.solve():
                    raise ValueError("the alleged missing word is satisfiable")
            method = "maplesat"
        return {"passes": False, "preceding_sat_verified": True, "post_unsat_verified": True,
                "post_replay": method, "missing_triple": triple, "missing_word": word}
