"""Certify all registered prefix gates using complete states and no solver in replay.

Terminal models satisfy every prefix. They cover every mixed word and the
equal words of triples that are still unwritten at the endpoint. The only
obligations left at a prefix are equal words on future knots whose names are
already present. A zero witness just before such a knot is written satisfies
all earlier prefixes, and its complement supplies the one witness. A knot
introducing a new name has no such earlier obligation.
"""

from functools import cache
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path


EXPERIMENTS = Path(__file__).resolve().parents[3]
COVERAGE = EXPERIMENTS / "FRESH-SPONSOR-446-20261204-001"
COVERAGE = COVERAGE / "FRESH-SPONSOR-446-20261204-001-E001_fresh_sponsor/gate/coverage.py"
FORMAT = "nae-accepted-prefix-model-cover-v1"


@cache
def _coverage():
    spec = spec_from_file_location("_reuse_joint_terminal_coverage", COVERAGE)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _digest(value):
    return sha256(json.dumps(value, separators=(",", ":")).encode("ascii")).hexdigest()


def _prepare(base, births):
    base = tuple(tuple(sorted(law)) for law in base)
    births = tuple(tuple(sorted(law)) for law in births)
    if not base:
        raise ValueError("a prefix certificate requires a nonempty donor")
    knots, names, compact = _coverage()._stage(base + births)
    held = {name for law in base for name in law}
    old_only = []
    for birth, law in enumerate(births, 1):
        if held.issuperset(law):
            old_only.append(birth)
        held.update(law)
    return base, births, knots, names, compact, old_only


def _clauses(law):
    positive = [name + 1 for name in law]
    return [positive, [-lit for lit in positive]]


def issue(base, births):
    """Issue one terminal cover and one full pre-add witness per all-old knot."""
    from pysat.solvers import Solver

    base, births, knots, _, compact, old_only = _prepare(base, births)
    terminal = _coverage().positive(knots)
    if not terminal["passes"]:
        raise ValueError(f"terminal stage is missing word {terminal['missing_word']} on {terminal['missing_triple']}")

    boundary = len(base)
    needed = set(old_only)
    before = []
    donor_clauses = [clause for law in compact[:boundary] for clause in _clauses(law)]
    with Solver(name="maplesat", bootstrap_with=donor_clauses) as solver:
        for birth, law in enumerate(compact[boundary:], 1):
            if birth in needed:
                if not solver.solve(assumptions=[-name - 1 for name in law]):
                    raise ValueError(f"birth {birth} was missing an equal word before it was written")
                # The allocation grows with the clauses. Unallocated, later
                # names are free here and have bit zero in the full encoding.
                state = sum(1 << (lit - 1) for lit in solver.get_model() if lit > 0)
                before.append([birth, hex(state)])
            solver.append_formula(_clauses(law))

    return {"format": FORMAT, "base_sha256": _digest(base), "births_sha256": _digest(births),
            "prefixes_certified": len(births) + 1, "terminal": terminal,
            "before_equal_zero": before, "before_equal_zero_sha256": _digest(before)}


def verify(base, births, certificate):
    """Verify every prefix by evaluating the saved states against literal NAE laws."""
    base, births, knots, names, compact, old_only = _prepare(base, births)
    prefix_count = len(births) + 1
    if (certificate["format"] != FORMAT or certificate["base_sha256"] != _digest(base)
            or certificate["births_sha256"] != _digest(births) or certificate["prefixes_certified"] != prefix_count):
        raise ValueError("prefix certificate does not match the ordered donor and births")

    terminal = _coverage().verify_positive(knots, certificate["terminal"])
    before = certificate["before_equal_zero"]
    if ([row[0] for row in before] != old_only
            or certificate["before_equal_zero_sha256"] != _digest(before)):
        raise ValueError("pre-add witness roster does not match the all-old births")
    law_masks = [sum(1 << name for name in law) for law in compact]
    for birth, encoded in before:
        state = int(encoded, 16)
        index = len(base) + birth - 1
        if (encoded != hex(state) or not 0 <= state < (1 << len(names)) or state & law_masks[index]
                or any((state & mask) in (0, mask) for mask in law_masks[:index])):
            raise ValueError(f"pre-add witness does not replay at birth {birth}")

    return {"prefixes_certified": prefix_count, "births_certified": len(births),
            "base_knots": len(base), "terminal_knots": len(knots), "terminal_names": len(names),
            "terminal_model_rows": terminal["model_count"], "terminal_required_words": terminal["required_words"],
            "all_old_pre_birth_witnesses": len(before), "fresh_name_births": len(births) - len(before)}
