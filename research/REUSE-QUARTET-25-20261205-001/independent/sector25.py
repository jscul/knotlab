"""Post-stop check of the starting-25 and holder-30 sectors at the fixed winner."""

import json
import sys

from gate_census import clauses, held, require
from readings import Project
from replay import HERE, RESULT_PATH, ROOT, input_archive, read_at


SCIENCE = "10642e14d8eee4e10ad0c7b4612c02177c040788"
DESIGN = "7ca515a217bc88a809a15cd9a5462d15188aebf3"
ISSUED = "b8f9c6d8fe79b01526b44d07d6704119fe3c0a0f726fb72b0fb4e8df3f2d5e19"
RETAINED = (3, 22, 28)
SECTOR = (25, 30)
VALUES = ("00", "01", "10", "11")
STARTING = tuple(range(27))
SHARED_BETWEEN_COPIES = tuple(sorted(set(STARTING) | set(RETAINED)))


def two_copy_exclusion(left_stage, right_stage, shared, literals):
    mapping = {v: v if v in shared else v + 31 for v in range(31)}
    side = tuple(tuple(mapping[v] for v in k) for k in right_stage)
    sys.path.insert(0, str(ROOT / "research/THREE-AT-446-20261204-001/independent"))
    try:
        from static_three import solve
    finally:
        sys.path.pop(0)
    answer = solve(clauses(left_stage) + clauses(side), literals(mapping), prove=True)
    require("unsat" in answer, "The paired-stage test admits a counterexample")
    return answer["unsat"]


def opposing_at_fixed_start(stage, value):
    def selected(mapping):
        return held(RETAINED, value * 3) + held((30, mapping[30]), "01")

    answer = two_copy_exclusion(stage, stage, SHARED_BETWEEN_COPIES, selected)
    return {"retained_word": value * 3, "shared_names": SHARED_BETWEEN_COPIES, "left_30": 0, "right_30": 1,
            "separate_before_25_names": sorted(set(range(31)) - set(SHARED_BETWEEN_COPIES)), "same_start_opposing_pair_exists": False,
            "independent_exclusion": answer}


def lost_input_survival(before, after, value):
    restriction = held(RETAINED + (30,), value * 4)
    exclusion = two_copy_exclusion(before, after, STARTING, lambda _mapping: restriction)
    with Project(before) as prior:
        values = tuple(f"{i:03b}" for i in range(8))
        signs = prior.table((15, 24, 25), values, complement=False, more=restriction)
    complement = str(1 - int(value))
    require(list(signs) == [complement + value + complement], "The raw lost-sector values fail the independently checked birth-19 explanation")
    require(before[32 + 18] == (15, 25, 30), "The independently registered forcing knot has a different occurrence")
    return {"before_25_target_word": value * 4, "only_shared_names": STARTING,
            "all_grown_names_free_in_after_25_copy": True, "any_input_supporting_lost_word_survives": False,
            "pre_25_forcing_axes": (15, 24, 25), "pre_25_forcing_states": {w: hex(s) for w, s in signs.items()},
            "holder_forcing_birth_19": before[32 + 18], "independent_exclusion": exclusion}


def analyze():
    result = read_at(SCIENCE, RESULT_PATH, ISSUED)
    winner = result["winner"]
    require(winner["rank"] == 834 and winner["knot"] == [3, 24, 30] and winner["axes"] == [3, 22, 28, 30],
            "The diagnostic must use the selected fixed winner")
    _, _, real, _, _ = input_archive(DESIGN)
    stage = real["A"]
    after = stage + (tuple(winner["knot"]),)
    cases = {}
    for when, roster in (("before_25", stage), ("after_25", after)):
        signs = {}
        with Project(roster) as solver:
            for bit in ("0", "1"):
                given = held(RETAINED, bit * 3)
                states = {v: solver.obtain(SECTOR, v, given) for v in VALUES}
                signs[bit] = {v: hex(state) if state is not None else None for v, state in states.items()}
                want = {"01", "10"} if when == "before_25" else {bit + str(1 - int(bit))}
                require({v for v, state in states.items() if state is not None} == want,
                        "The starting-25 to holder-30 conditional table disagrees with the registered post-stop finding")
        cases[when] = signs
    twins = {bit: opposing_at_fixed_start(stage, bit) for bit in ("0", "1")}
    domain = {bit: lost_input_survival(stage, after, bit) for bit in ("0", "1")}
    return {"evidence_scope": "Post-stop observation on the one saved winner. No other offer or control measured.",
            "science_revision": SCIENCE, "fixed_offer": winner["knot"], "retained_names": RETAINED,
            "sector_axes": SECTOR, "sector_direct_queries": 16, "sector_complete_models": cases,
            "two_copy_check_at_fixed_all_starting_values": twins,
            "two_copy_input_survival_with_all_later_values_free": domain}


if __name__ == "__main__":
    audit = analyze()
    (HERE / "sector25.json").write_text(json.dumps(audit, indent=2) + "\n")
    print(json.dumps(audit, indent=2))
