"""Produce and replay finite whole-stage NAE gate certificates."""

from ctypes import POINTER, c_int64, c_uint64
from functools import cache
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
import json
from math import comb
from pathlib import Path


EXPERIMENTS = Path(__file__).resolve().parents[3]
GROWTH = EXPERIMENTS / "REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births/growth.py"
RUP = EXPERIMENTS / "END-TO-END-156-20261204-001"
RUP = RUP / "END-TO-END-156-20261204-001-E001_omit_first_birth/replay/negative_proofs.py"
POSITIVE_FORMAT = "nae-gate-model-cover-v1"
NEGATIVE_FORMAT = "nae-gate-pinned-rup-v1"


@cache
def _load(path):
    spec = spec_from_file_location(f"gate_dependency_{path.stem}", path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _digest(value):
    return sha256(json.dumps(value, separators=(",", ":")).encode("ascii")).hexdigest()


def _knot(names):
    knot = tuple(names)
    if len(knot) != 3 or any(type(name) is not int or name < 0 for name in knot):
        raise ValueError("expected three nonnegative integer names")
    if len(set(knot)) != 3:
        raise ValueError("expected three distinct names")
    return knot


def _stage(stage):
    knots = tuple(tuple(sorted(_knot(knot))) for knot in stage)
    if not knots or len(knots) != len(set(knots)):
        raise ValueError("expected a nonempty roster of distinct knots")
    names = tuple(sorted({name for knot in knots for name in knot}))
    indices = {name: i for i, name in enumerate(names)}
    compact = tuple(tuple(indices[name] for name in knot) for knot in knots)
    return knots, names, compact


def _encode_models(states, width):
    full = (1 << width) - 1
    representatives = set()
    for row in states:
        state = sum(int(bit) << name for name, bit in enumerate(row))
        representatives.add(min(state, full ^ state))
    return [hex(state) for state in sorted(representatives)]


def positive(stage):
    """Return complete covering models, or an exact missing-word diagnostic.

    In a model, bit i represents names[i]. Its global complement supplies
    the complementary word on every triple. No covering model is dropped
    except for repeats and global complements.
    """
    import numpy as np
    from pysat.solvers import Glucose4

    knots, names, compact = _stage(stage)
    width = len(names)
    growth = _load(GROWTH)
    states = list(growth.ModelBank(304).witnesses(compact, width))
    held_keys = sorted((a * width + b) * width + c for a, b, c in compact)
    held = (c_int64 * len(held_keys))(*held_keys)
    next_key = c_int64()
    missing = (c_int64 * 2)()
    begin = 0
    calls = 0
    common = {"format": POSITIVE_FORMAT, "stage_sha256": _digest(knots), "names": list(names)}

    with Glucose4(bootstrap_with=list(growth.clauses(compact))) as solver:
        if not states:
            calls += 1
            if not solver.solve():
                return {**common, "passes": False, "sat_calls": calls,
                        "missing_triple": list(knots[0]), "missing_word": "001"}
            states.append(growth._model(solver, width))
        read = growth.prepare().uncovered
        while True:
            columns = growth._columns(np.asarray(states, dtype=np.uint8))
            found = read(width, columns.shape[1], columns.ctypes.data_as(POINTER(c_uint64)),
                         held, len(held), begin, 1, missing, next_key)
            if found == 0:
                break
            begin, missing_mask = missing
            ab, c = divmod(begin, width)
            a, b = divmod(ab, width)
            word = (missing_mask & -missing_mask).bit_length() - 1
            pins = [-(a + 1), b + 1 if word & 2 else -(b + 1), c + 1 if word & 1 else -(c + 1)]
            calls += 1
            if not solver.solve(assumptions=pins):
                return {**common, "passes": False, "sat_calls": calls,
                        "missing_triple": [names[i] for i in (a, b, c)], "missing_word": f"{word:03b}"}
            states.append(growth._model(solver, width))

    models = _encode_models(states, width)
    return {**common, "passes": True, "sat_calls": calls, "models": models,
            "model_count": len(models), "models_sha256": _digest(models)}


def verify_positive(stage, receipt):
    """Replay the saved models and all triple words using Python integer columns."""
    knots, names, compact = _stage(stage)
    if (receipt["format"] != POSITIVE_FORMAT or receipt["passes"] is not True
            or receipt["stage_sha256"] != _digest(knots) or receipt["names"] != list(names)):
        raise ValueError("positive receipt does not match the supplied roster")
    width = len(names)
    full = (1 << width) - 1
    encoded = receipt["models"]
    models = [int(state, 16) for state in encoded]
    if (not models or len(models) != receipt["model_count"] or _digest(encoded) != receipt["models_sha256"]
            or models != sorted(set(models))
            or any(state < 0 or state > full or state > (full ^ state) for state in models)
            or encoded != [hex(state) for state in models]):
        raise ValueError("positive receipt has invalid or noncanonical model rows")

    columns = [0] * width
    for index, model in enumerate(models):
        while model:
            low_bit = model & -model
            columns[low_bit.bit_length() - 1] |= 1 << index
            model ^= low_bit
    all_rows = (1 << len(models)) - 1
    written = set(compact)
    for a, b, c in written:
        ca, cb, cc = columns[a], columns[b], columns[c]
        if (ca & cb & cc) or (all_rows ^ (ca | cb | cc)):
            raise ValueError(f"a model violates written knot {(names[a], names[b], names[c])}")

    for a, b, c in combinations(range(width), 3):
        ab = columns[a] ^ columns[b]
        ac = columns[a] ^ columns[c]
        mixed_classes = (ab & ac) and (ab & ~ac) and (ac & ~ab)
        equal_class = all_rows ^ (ab | ac)
        if not mixed_classes or (not equal_class and (a, b, c) not in written):
            raise ValueError(f"models do not cover required words on {(names[a], names[b], names[c])}")
    unwritten = comb(width, 3) - len(written)
    return {"passes": True, "model_count": len(models), "written_triples": len(written),
            "unwritten_triples": unwritten, "required_words": 6 * len(written) + 8 * unwritten}


def _negative_query(stage, names, word):
    knots, held, _ = _stage(stage)
    names = _knot(names)
    if any(name not in held for name in names):
        raise ValueError("the queried names must all occur in the roster")
    if type(word) is int and 0 <= word < 8:
        word = format(word, "03b")
    elif isinstance(word, (list, tuple)) and all(type(bit) is int for bit in word):
        word = "".join(map(str, word))
    if not isinstance(word, str) or len(word) != 3 or set(word) - {"0", "1"}:
        raise ValueError("expected a three-bit word in the supplied name order")

    written = tuple(sorted(names)) in knots
    required = not written or word not in {"000", "111"}
    rup = _load(RUP)
    stage_sha256, formula = rup._stage_formula(knots)
    pins = [name + 1 if bit == "1" else -(name + 1) for name, bit in zip(names, word)]
    formula.extend((lit,) for lit in pins)
    query = {"format": NEGATIVE_FORMAT, "stage_sha256": stage_sha256,
             "names": list(names), "word": word, "written": written, "required": required,
             "unit_literals": pins, "formula_sha256": _digest(formula)}
    return rup, formula, query


def _classification(required, proved):
    if not required:
        return "excluded_by_written_knot"
    return "missing_required_word" if proved else "unproved_required_word"


def negative(stage, names, word):
    """Prove that a pinned word is impossible and classify its gate obligation."""
    rup, formula, query = _negative_query(stage, names, word)
    positive_pins = sum(1 << (lit - 1) for lit in query["unit_literals"] if lit > 0)
    # The reused producer's first field is only a diagnostic for unexpected SAT.
    try:
        proof, status = rup._produce(formula, {"original": positive_pins, "word": query["word"]})
    except ValueError as err:
        raise ValueError(f"word {query['word']} is satisfiable on {query['names']}") from err
    proved = status == "proved"
    return {**query, "status": status, "proof": proof,
            "classification": _classification(query["required"], proved),
            "gate_failure": query["required"] and proved}


def verify_negative(stage, receipt):
    """Replay unit propagation and independently decide whether the word was required."""
    rup, formula, query = _negative_query(stage, receipt["names"], receipt["word"])
    if any(receipt[key] != value for key, value in query.items()):
        raise ValueError("negative receipt does not match the supplied query and roster")
    status, proof = receipt["status"], receipt["proof"]
    if status == "proved":
        rup._check_proof(formula, proof)
        proved = True
    elif status in rup.UNPROVED and proof is None:
        proved = False
    else:
        raise ValueError("invalid pinned-word proof status")
    gate_failure = proved and query["required"]
    classification = _classification(query["required"], proved)
    if receipt["gate_failure"] is not gate_failure or receipt["classification"] != classification:
        raise ValueError("negative receipt misclassifies the gate obligation")
    return {"proof_verified": proved, "gate_failure": gate_failure,
            "classification": classification, "status": status}
