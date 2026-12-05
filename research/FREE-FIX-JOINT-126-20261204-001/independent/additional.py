"""Verify the optional measurements on the already sealed free continuation."""

import argparse
from itertools import combinations, product

from pysat.solvers import Cadical195

from referee import (FULL_INPUT_MASK, HOLDER, INPUTS, admitted, atomic_record, clauses, compare_two_words, exact, model, names,
                     pins, require, signed_triple_words)
from verify import HERE, ORIGINALS, archive_result, finite_minimum


def historical_ports(record, base, full):
    law = tuple(record["event_knot"])
    after = record["terminal_birth"]
    require(law == (39, 79, 777) and after == 2035 and HOLDER not in law,
            "The retrospective diagnostic refers to a different observed trigger")
    introduced = {x: next(i for i, k in enumerate(full, 1) if x in k) for x in law}
    start = max(introduced.values())
    pre = after - 1
    require(start == introduced[777] == 1979 and 777 not in names(base + full[:start - 1]), "The last name occurs at a different accepted birth")
    earlier = signed_triple_words(base + full[:start], law)
    later = signed_triple_words(base + full[:pre], law)
    for left, right in zip(earlier, later, strict=True):
        require(right["conditional_words"].keys() <= left["conditional_words"].keys(), "An existing signed word appears for the first time")
    support = []
    for pair in combinations(law, 2):
        founders = [(i, k) for i, k in enumerate(full[:pre], 1) if set(pair) <= set(k)]
        if founders:
            support.append({"pair": pair, "first_sponsoring_birth": founders[0][0], "first_sponsoring_law": founders[0][1]})

    # The retrospective measure asks when the actual losing signed input first lacked
    # all mixed offered words. Its sign is still feasible until the actual addition.
    lo, hi = start, pre
    while lo < hi:
        mid = (lo + hi) // 2
        candidate = signed_triple_words(base + full[:mid], law)[1]
        require(candidate["holder_sign"] == 1 and candidate["conditional_words"], "The earlier losing sign is no longer held open")
        if set(candidate["conditional_words"]) & set(exact.NAE3):
            lo = mid + 1
        else:
            hi = mid
    determined = signed_triple_words(base + full[:lo], law)
    require(not set(determined[1]["conditional_words"]) & set(exact.NAE3), "A mixed word remains in the asserted first losing class")
    previous = signed_triple_words(base + full[:lo - 1], law) if lo > start else None
    require(previous is None or set(previous[1]["conditional_words"]) & set(exact.NAE3), "The preceding prefix was already ready to lose the same sign")
    def tables(rows):
        return [list(row["conditional_words"]) for row in rows]

    original_holder_laws = [k for k in base + full[:pre] if HOLDER in k]
    require(lo == 1993 and full[lo - 1] == (362, 473, 777) and previous is not None
            and tables(earlier) == tables(previous) == [["000", "001", "010", "011"], ["000", "001"], ["110", "111"], ["100", "101", "110", "111"]]
            and tables(determined) == tables(later) == [["000", "001", "010", "011"], ["000"], ["111"], ["100", "101", "110", "111"]]
            and not any(set(k) & set(law) for k in original_holder_laws),
            "The attested single table boundary or lack of earlier direct shared names differs")
    require(support == [{"pair": (39, 79), "first_sponsoring_birth": 147, "first_sponsoring_law": (7, 39, 79)}],
            "The actual target excludes another sponsoring pair or first sponsorship differs")
    return {"kind": "retrospective explanatory diagnostic", "law": law, "first_occurrence_by_name": introduced,
            "last_new_name_intro": {"birth": start, "law": full[start - 1], "complete_signed_port_tables": earlier},
            "immediately_before_actual_offer": {"birth": pre, "complete_signed_port_tables": later},
            "offer_pair_sponsorship": support, "first_prefix_with_losing_sign_only_all_equal": lo,
            "first_losing_sign_law": full[lo - 1], "first_prefix_just_before_tables": previous, "first_losing_sign_tables": determined,
            "identical_intervals_certified_by_nested_projection": [[start, lo - 1], [lo, pre]],
            "earlier_laws_on_126_disjoint_from_all_trigger_names": original_holder_laws}


def pre_event_minimum(record, base, full):
    require(record["event_knot"] is not None, "A pre-event minimum requires an observed event law")
    prefix = base + full[:-1]
    with Cadical195(bootstrap_with=list(clauses(prefix))) as solver:
        masks, words = compare_two_words(solver, prefix)
    require(masks == [3, 3], "The pre-event fixed inputs do not both have opposite completions")
    return {"kind": "retrospective explanatory diagnostic", "prefix_birth": len(full) - 1,
            "minimum_raw_comparison": finite_minimum(prefix, words), "originals": [f"0x{w:07x}" for w in ORIGINALS]}


def remove_1993(record, base, full):
    omitted = 1993
    source = base + full
    without = base + full[:omitted - 1] + full[omitted:]
    trigger = tuple(record["event_knot"])
    require(len(source) == len(without) + 1 and full[omitted - 1] == (362, 473, 777) and without[-1] == trigger == (39, 79, 777),
            "The target-specific intervention must remove exactly the one earlier grown knot and retain the trigger")
    with Cadical195(bootstrap_with=list(clauses(source))) as intact:
        before, _ = compare_two_words(intact, source)
    with Cadical195(bootstrap_with=list(clauses(without))) as deleted:
        after, models = compare_two_words(deleted, without)
    require(before == [1, 2] and after == [3, 3], "The one archived grown-knot deletion does not restore both signed inputs")
    conditional = signed_triple_words(without, trigger)
    lost, complementary_lost = conditional[1], conditional[2]
    restored = []
    for row, word in ((lost, "001"), (complementary_lost, "110")):
        state = row["conditional_words"].get(word)
        require(state is not None and not admitted(int(state, 16), full[omitted - 1]),
                "The restored raw mixed word does not depend on the removal of 1993")
        restored.append({"original_hex": row["original_hex"], "holder_sign": row["holder_sign"], "word_on_trigger_names": word,
                         "full_state_satisfying_all_retained_knots": state})
    return {"kind": "retrospective single grown-knot deletion on the two fixed inputs", "omitted_birth": omitted,
            "omitted_knot": full[omitted - 1], "retained_trigger": trigger, "retained_knots": len(without),
            "complete_target_masks_intact_and_deleted": [before, after], "example_models_per_target": models,
            "complete_conditional_trigger_word_tables_after_deletion": conditional, "restored_signed_words": restored}


def paired_demands(record, base, full):
    early, late = full[1992], full[-1]
    require(early == (362, 473, 777) and late == tuple(record["event_knot"]) == (39, 79, 777), "The two explanatory laws differ from the sealed history")
    remaining = base + full[:1992] + full[1993:-1]
    target = (HOLDER, 39, 79, 362, 473, 777)
    rosters = {"both_withdrawn": (), "only_1993": (early,), "only_2035": (late,), "both_retained": (early, late)}
    bits = tuple("".join(w) for w in product("01", repeat=len(target)))
    answer = []
    for index, original in enumerate(ORIGINALS):
        sign = 1 - index
        pinned = pins(INPUTS, exact.as_word(original, INPUTS)) + pins((HOLDER,), str(sign))
        phases = {}
        for phase, included in rosters.items():
            states = {}
            roster = remaining + included
            with Cadical195(bootstrap_with=list(clauses(roster))) as solver:
                for word in bits:
                    if solver.solve(assumptions=pinned + pins(target, word)):
                        state = model(solver)
                        require(state & FULL_INPUT_MASK == original and exact.as_word(state, target) == word
                                and all(admitted(state, law) for law in roster), "A six-name completion does not realize its signed original input")
                        states[word] = hex(state)
            phases[phase] = states
        expected = [["100110", "100111"], ["100110"], ["100111"], []] if sign else [["011000", "011001"], ["011001"], ["011000"], []]
        require([list(states) for states in phases.values()] == expected, "The six-name tables do not impose opposing values on 777")
        answer.append({"original_hex": f"0x{original:07x}", "losing_holder_sign": sign, "tables_with_full_state_witnesses": phases})
    return {"kind": "retrospective two-grown-knot deletion diagnostic", "projection_order": target, "still_held_laws": len(remaining),
            "removed_births": [1993, len(full)], "removed_knots": [early, late], "signed_six_name_tables": answer}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = {"historical_ports": historical_ports, "pre_event_minimum": pre_event_minimum, "removal_1993": remove_1993,
               "paired_demands": paired_demands}
    parser.add_argument("part", choices=actions)
    parser.add_argument("seal")
    parser.add_argument("sha256")
    args = parser.parse_args()
    record, base, full = archive_result(args.seal, args.sha256)
    diagnostic = actions[args.part](record, base, full)
    path = HERE / (args.part + ".json")
    atomic_record(path, {"terminal_seal": args.seal, "history_sha256": args.sha256, "independent": diagnostic})
    print(path)


if __name__ == "__main__":
    main()
