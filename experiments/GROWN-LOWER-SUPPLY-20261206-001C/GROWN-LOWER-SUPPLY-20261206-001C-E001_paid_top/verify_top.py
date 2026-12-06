"""Check a winner with Glucose and the canonical measured-relation checker."""

from pysat.solvers import Glucose4

from paid_top import PRIOR  # Loads the sealed recursive check module at its own path.
from check import native_relation
from readout import cnf, fixed_original, literal_stage, reimpose, units
from role_menu import realizes, require, signed_word


def available(stage, axes):
    width = len(axes)
    with Glucose4(bootstrap_with=cnf(stage)) as solver:
        return tuple(w for i in range(1 << width) if solver.solve(assumptions=units(axes, w := f"{i:0{width}b}")))


def verify(n, base, proposal, exact):
    tape, axes = proposal["tape"], proposal["axes"]
    after = literal_stage(base, tape)
    before = literal_stage(base, tape[:-1])
    population = available(after, axes)
    require(len(population) == exact["table"]["after_count"] and not set(population).intersection(exact["table"]["after_missing"]),
            "Independent exact Glucose projection disagrees with the first solver")
    canonical = native_relation(population, axes, False)
    require(canonical["is_knot"] and canonical["minimum_width"] == len(axes), "Independent canonical measured-relation check failed")
    checked = 0
    for row in exact["signs"]:
        original = int(row["original"], 16)
        pins = fixed_original(n, original)
        for phase, physical, word in ((before, row["before"], row["word"]), (after, row["after_sibling"], row["sibling_word"])):
            state = int(physical, 16)
            require(state & ((1 << n) - 1) == original and realizes(phase, state) and signed_word(state, axes) == word,
                    "Independent check changed the fixed original or its measured sibling")
            with Glucose4(bootstrap_with=cnf(phase)) as solver:
                require(solver.solve(assumptions=pins + units(axes, word)), "The independent solver cannot reproduce the same-input sibling")
            checked += 1
        for label, cut in row["cuts"].items():
            low, birth = exact["interventions"][label]
            stage = literal_stage(base, tape, low, birth)
            witness = int(cut["crossed"], 16)
            require(realizes(stage, witness) and not realizes((cut["removed"],), witness)
                    and signed_word(witness, axes) == row["word"], "The independent check found a false physical cut return")
            affected = proposal["parents"][cut["nominal_parent"]]
            with Glucose4(bootstrap_with=cnf(stage) + list(reimpose(affected["axes"], affected["losses"]))) as solver:
                require(not solver.solve(assumptions=units(axes, row["word"])), "The second solver found a source-reimposition bypass")
            checked += 1
    return {"passes": True, "solver": "Glucose4", "independent_signed_checks": checked, "canonical": canonical}
