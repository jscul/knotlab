"""Exploratory exact paired-state Hamming bounds on the two nonsolo original inputs."""

import argparse
import json

from pysat.card import CardEnc, EncType
from pysat.solvers import Glucose4

from endpoint import HERE, INPUTS, atomic_record, exact, require, signed_twins
from semantic_gate import pins
from stream import HOLDER
from terminal import FOLLOWUP_SHA, load_terminal


def paired_formula(stage):
    width = max(exact.names(stage)) + 1

    def other(name):
        return name + 1 if name in INPUTS else width + name + 1

    mirror = tuple(other(name) for name in range(width))
    rows = [(-HOLDER - 1,), (mirror[HOLDER],)]
    for law in stage:
        copy = tuple(mirror[x] for x in law)
        rows.extend((tuple(x + 1 for x in law), tuple(-x - 1 for x in law), copy, tuple(-x for x in copy)))
    choice = {name: 2 * width + 1 + i for i, name in enumerate(x for x in range(len(INPUTS), width) if x != HOLDER)}
    for name, switch in choice.items():
        a, b = name + 1, mirror[name]
        rows.extend(((-a, b, switch), (a, -b, switch)))
    return rows, choice, mirror


def witness(solver, stage, mirror, raw, maximum):
    true = {literal for literal in solver.get_model() if literal > 0}
    left = sum(1 << x for x in range(len(mirror)) if x + 1 in true)
    right = sum(1 << x for x, v in enumerate(mirror) if v in true)
    change = signed_twins((left, right), stage, HOLDER)
    require(change.bit_count() <= maximum and left & ((1 << len(INPUTS)) - 1) == raw and not (left >> HOLDER & 1),
            "An allegedly optimal pair fails its pinned original value, raw sign or Hamming bound")
    return (hex(left), hex(right)), tuple(x for x in range(len(mirror)) if change & (1 << x))


def exact_minimum(stage, original_words, other_bound):
    rows, choices, mirror = paired_formula(stage)
    operands = list(choices.values())
    constraint_lower = CardEnc.atmost(operands, bound=other_bound - 1, top_id=max(operands), encoding=EncType.seqcounter).clauses
    constraint_upper = CardEnc.atmost(operands, bound=other_bound, top_id=max(operands), encoding=EncType.seqcounter).clauses
    results = []
    with (Glucose4(bootstrap_with=rows + constraint_lower) as lower,
          Glucose4(bootstrap_with=rows + constraint_upper) as upper,
          Glucose4(bootstrap_with=rows) as unrestricted):
        for raw in original_words:
            original = pins(INPUTS, exact.as_word(raw, INPUTS))
            require(not lower.solve(assumptions=original), "The claimed minimum is too high; the lower Hamming limit is satisfiable")
            require(upper.solve(assumptions=original), "The claimed attaining Hamming limit is infeasible")
            states, changed = witness(upper, stage, mirror, raw, other_bound + 1)
            require(len(changed) == other_bound + 1, "The claimed minimum and its realized model differ")
            # Any distinction outside this attaining witness is already proved individually optional.
            individually_needed = [name for name in changed if name != HOLDER and not unrestricted.solve(assumptions=original + (-choices[name],))]
            results.append({"original_hex": f"0x{raw:07x}", "min_difference_including_126": len(changed), "min_other_changes": other_bound,
                            "proved_infeasible_other_bound": other_bound - 1, "changes_in_one_optimal_pair": changed,
                            "individually_necessary_other_names": individually_needed, "raw_opposing_witnesses": states})
    return {"claims": results, "bound_encoding": "sequential counter over raw opposite-copy bit indicators",
            "per_sign_copies_share_all_original_ids_then_pin_the_identical_input": True}


def change_timeline(base, full):
    original = 0x000AFFD
    complement = original ^ ((1 << len(INPUTS)) - 1)
    rises = ((937, 6, 7), (1000, 7, 8), (1025, 8, 9), (1173, 9, 10), (1347, 10, 12), (1392, 12, 13))
    checks = []
    for birth, prior_min, later_min in rises:
        before = base + full[:birth - 1]
        knot = full[birth - 1]
        require(HOLDER not in knot and set(knot) <= set(exact.names(before)),
                "A claimed change in minimum is at an incidence on 126 or introduces a distinction")
        left = exact_minimum(before, (original,), prior_min)["claims"][0]
        right = exact_minimum(before + (knot,), (original,), later_min)["claims"][0]
        checks.append({"birth": birth, "knot": knot, "same_held_names": True, "omits_126": True, "before": left, "after": right})
    return {"original_hex": f"0x{original:07x}", "complementary_original_hex": f"0x{complement:07x}", "verified_rises": checks,
            "minimum_is_monotone_by_restriction_of_opposed_states_to_each_earlier_name_set": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("mark", "end", "both", "timeline"))
    phase = parser.parse_args().stage
    marker, _, base, _, full = load_terminal()
    if phase == "timeline":
        path = HERE / "companion_timeline.json"
        atomic_record(path, {"evidence": "exploratory diagnostic on the recorded nonsolo words", "terminal_sha256": FOLLOWUP_SHA,
                             "results": change_timeline(base, full)})
        print(path)
        return
    independent = json.loads((HERE / "terminal_words.json").read_bytes())["independent"]
    samples = independent["companion_and_solo_replay"]
    selected = ((marker["milestone_birth"], 6), (len(full), 13))
    if phase != "both":
        selected = (selected[0 if phase == "mark" else 1],)
    result = {}
    for age, bound in selected:
        words = [row["raw_input"] for row in samples[str(age)]["companion_inputs"]]
        require(words == [0x000affd, 0x7ff5002], "The exploratory pair-distance sample no longer matches its declared inputs")
        result[str(age)] = exact_minimum(base + full[:age], words, bound)
    path = HERE / ("companion_minimum.json" if phase == "both" else f"companion_minimum_{phase}.json")
    atomic_record(path, {"evidence": "exploratory diagnostic on the recorded nonsolo words", "terminal_sha256": FOLLOWUP_SHA, "results": result})
    print(path)


if __name__ == "__main__":
    main()
