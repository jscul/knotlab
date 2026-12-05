"""Independent paired-state checks for the surviving-input qualification."""

from functools import cache
from pathlib import Path
import sys

from pysat.solvers import Minisat22


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PREVIOUS = ROOT/"research/REUSE-QUARTET-25-20261205-001/independent"
sys.path.insert(0, str(PREVIOUS))
from gate_census import clauses, held, mask, obeys, require, solver_state, word
from readings import FLIP, OLD_LOST, Project, Q, axes_catalogue
from replay import input_archive as old_archive, read_at
sys.path.pop(0)


OLD_DESIGN = "7ca515a217bc88a809a15cd9a5462d15188aebf3"
OLD_SEAL = "10642e14d8eee4e10ad0c7b4612c02177c040788"
OLD_OUTPUT = "artifacts/REUSE-QUARTET-25-20261205-001/REUSE-QUARTET-25-20261205-001-E001_one_birth/result.json"
OLD_SHA = "b8f9c6d8fe79b01526b44d07d6704119fe3c0a0f726fb72b0fb4e8df3f2d5e19"
STARTING = frozenset(range(27))
INITIAL = tuple(sorted(STARTING))
ALL_NAMES = tuple(range(31))
ORIGINAL_MASK = (1 << len(INITIAL)) - 1
PHYSICAL_MASK = (1 << len(ALL_NAMES)) - 1


@cache
def independent_prover():
    sys.path.insert(0, str(ROOT/"research/THREE-AT-446-20261204-001/independent"))
    try:
        from static_three import solve
    finally:
        sys.path.pop(0)
    return solve


def paired(left, right, shared, left_axes, left_word, right_axes, right_word, *, proof=False):
    """Use one physical name for every shared distinction and disjoint other names."""
    renaming = {v: (v if v in shared else v + 31) for v in ALL_NAMES}
    moved = tuple(tuple(renaming[v] for v in k) for k in right)
    constraints = clauses(left) + clauses(moved)
    restrictions = held(left_axes, left_word) + held(tuple(renaming[v] for v in right_axes), right_word)
    with Minisat22(bootstrap_with=constraints) as sat:
        possible = sat.solve(assumptions=restrictions)
        combined = solver_state(sat) if possible else None
    if not possible:
        result = {"compatible": False}
        if proof:
            check = independent_prover()(constraints, restrictions, prove=True)
            require("unsat" in check, "An independent solver finds a paired starting-state witness")
            result["exclusion"] = check["unsat"]
        return result
    before = combined & PHYSICAL_MASK
    after = sum(1 << old for old, new in renaming.items() if combined >> new & 1)
    require(obeys(before, tuple(map(mask, left))) and obeys(after, tuple(map(mask, right)))
            and word(before, left_axes) == left_word and word(after, right_axes) == right_word
            and word(before, tuple(sorted(shared))) == word(after, tuple(sorted(shared))) and set(INITIAL) <= set(shared),
            "A paired witness changes a starting or retained value or fails a real law")
    return {"compatible": True, "full_start_input_hex": hex(before & ORIGINAL_MASK), "left_state_hex": hex(before),
            "right_state_hex": hex(after), "differing_names": [v for v in ALL_NAMES if (before ^ after) >> v & 1]}


def word_qualification(before, after, axes, slot, smaller, *, proof=True):
    retained = tuple(v for i, v in enumerate(axes) if i != slot)
    shared = STARTING | set(retained)
    record = {}
    for lost in (smaller, smaller.translate(FLIP)):
        sibling = lost[:slot] + str(1 - int(lost[slot])) + lost[slot + 1:]
        common = paired(before, after, shared, axes, lost, axes, sibling, proof=proof)
        if common["compatible"]:
            right = int(common["right_state_hex"], 16)
            require(obeys(right, tuple(map(mask, before))), "The surviving post sibling is not an allowed pre sibling")
        earlier_pair = common if common["compatible"] else paired(before, before, shared, axes, lost, axes, sibling, proof=proof)
        surviving_anywhere = common if common["compatible"] else paired(before, after, STARTING, axes, lost, (), "", proof=proof)
        record[lost] = {"target_sibling": sibling, "retained_word": lost[:slot] + lost[slot + 1:],
                        "shared_starting_and_retained_names": sorted(shared), "same_input_with_retained_values": common,
                        "opposite_holder_values_before": earlier_pair,
                        "has_some_surviving_original_input_without_fixing_grown_values": surviving_anywhere}
    checks = [v["same_input_with_retained_values"]["compatible"] for v in record.values()]
    require(checks[0] == checks[1], "The same-input test does not respect global bit complementation")
    return {"retained_names": retained, "both_signs_match_at_fixed_input": all(checks), "by_lost_word": record}


def fixed_parent_obstruction(before, *, proof=True):
    result = []
    for i, axes in enumerate(axes_catalogue()):
        slot = i % 4
        retained = tuple(v for j, v in enumerate(axes) if j != slot)
        shared = STARTING | set(retained)
        sectors = {}
        for prior in OLD_LOST:
            bad = prior[:slot] + "0" + prior[slot + 1:]
            sibling = prior[:slot] + "1" + prior[slot + 1:]
            sectors[prior] = paired(before, before, shared, axes, bad, axes, sibling, proof=proof)
        require(len({s["compatible"] for s in sectors.values()}) == 1, "The fixed-parent possibility does not complement")
        result.append({"axes": axes, "holder": axes[slot], "slot": slot, "retained_names": retained,
                       "can_vary_holder_at_fixed_original_input": sectors[OLD_LOST[0]]["compatible"], "by_old_excluded_word": sectors})
    return result


def historic_fixture():
    first = read_at(OLD_SEAL, OLD_OUTPUT, OLD_SHA)["winner"]
    _, _, real, _, _ = old_archive(OLD_DESIGN)
    before = real["A"]
    stage = before + (tuple(first["knot"]),)
    now = word_qualification(before, stage, tuple(first["axes"]), first["replaced_slot"], first["lost"][0])
    require(first["rank"] == 834 and not now["both_signs_match_at_fixed_input"]
            and all(not row["opposite_holder_values_before"]["compatible"]
                    and not row["has_some_surviving_original_input_without_fixing_grown_values"]["compatible"]
                    for row in now["by_lost_word"].values()), "Historic rank-834 lost-input calibration fails")
    return now


def planted_fixture():
    """A toy roster with a genuine choice on one surviving complete input."""
    prior = tuple((0, 1, v) for v in ALL_NAMES if v >= 2) + ((3, 14, 22), (3, 15, 28), (14, 15, 24))
    label = (3, 22, 28, 30)
    offer = (3, 24, 30)
    after = prior + (offer,)
    result = word_qualification(prior, after, label, 3, "0000")
    with Project(after) as final:
        require(final.obtain(label, "0000") is None and final.obtain(label, "1111") is None
                and result["both_signs_match_at_fixed_input"], "The planted surviving-start positive fails")
    return result


if __name__ == "__main__":
    import json
    print(json.dumps({"historic_domain_erosion": historic_fixture(), "planted_positive": planted_fixture()}, indent=2))
