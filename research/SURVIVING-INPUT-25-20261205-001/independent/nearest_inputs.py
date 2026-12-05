"""Enumerate distinct starting inputs on the fixed, sealed offer at rank 1244."""

import json
import sys

from pysat.solvers import Minisat22

from survival import HERE, INITIAL, OLD_DESIGN, ORIGINAL_MASK, PREVIOUS, old_archive

sys.path.insert(0, str(PREVIOUS))
from gate_census import clauses, held, mask, obeys, require, solver_state, word
sys.path.pop(0)


def projected_starts(stage, axes, reading):
    found = set()
    masks = tuple(map(mask, stage))
    with Minisat22(bootstrap_with=clauses(stage)) as sat:
        while sat.solve(assumptions=held(axes, reading)):
            state = solver_state(sat)
            initial = state & ORIGINAL_MASK
            require(obeys(state, masks) and word(state, axes) == reading and initial not in found,
                    "A projected input repeats or supplies no exact complete witness")
            found.add(initial)
            sat.add_clause([-v for v in held(INITIAL, word(initial, INITIAL))])
    return found


def run():
    sealed = json.loads((HERE/"suffix_replay.json").read_text())
    case, = [r for r in sealed["canonical_losses"] if r["rank"] == 1244]
    axes, offer = tuple(case["axes"]), tuple(case["knot"])
    require(axes == (3, 22, 28, 27) and offer == (5, 27, 30) and case["same_input"]["both_signs_match_at_fixed_input"],
            "The exact count is scoped to the already scored near case")
    _, _, real, _, _ = old_archive(OLD_DESIGN)
    earlier = real["A"]
    later = earlier + (offer,)
    results = {}
    for lost, sibling in (("0001", "0000"), ("1110", "1111")):
        pre_lost = projected_starts(earlier, axes, lost)
        pre_sibling = projected_starts(earlier, axes, sibling)
        post_sibling = projected_starts(later, axes, sibling)
        require(not projected_starts(later, axes, lost) and post_sibling <= pre_sibling,
                "The later holder did not become unique on the exact retained word")
        total = pre_lost | pre_sibling
        resolve = pre_lost & post_sibling
        fixed = post_sibling - pre_lost
        absent_on_retained_values = total - post_sibling
        with Minisat22(bootstrap_with=clauses(later)) as globally:
            only_moved = {initial for initial in absent_on_retained_values
                          if globally.solve(assumptions=held(INITIAL, word(initial, INITIAL)))}
        vanished = absent_on_retained_values - only_moved
        require((len(total), len(resolve), len(fixed), len(vanished), len(only_moved)) == (388, 94, 153, 141, 0),
                "The independently projected starting inputs disagree with the claimed retained-sector totals")
        require(pre_lost & pre_sibling == resolve, "Some original two-valued input disappears or does not resolve")
        results[lost] = {"sibling_word": sibling, "number_of_distinct_starting_inputs": len(total),
                         "two_valued_before": len(pre_lost & pre_sibling),
                         "all_partitions_as_complete_starting_words": {k: [hex(v) for v in sorted(s)] for k, s in (
                             ("genuinely_resolved", resolve), ("unchanged_fixed_value", fixed),
                             ("globally_erased", vanished), ("different_retained_values_only", only_moved))}}
    for label, originals in results["0001"]["all_partitions_as_complete_starting_words"].items():
        complements = {hex(ORIGINAL_MASK ^ int(s, 16)) for s in originals}
        require(complements == set(results["1110"]["all_partitions_as_complete_starting_words"][label]),
                "Exact projected input partitions fail complementation")
    payload = {"scope": "Post-search diagnostic of the one recorded rank 1244. No new offer.", "rank": 1244,
               "offer": offer, "axes": axes, "science_revision": sealed["science_revision"], "by_lost_word": results}
    (HERE/"nearest_inputs.json").write_text(json.dumps(payload, indent=2) + "\n")
    return payload


if __name__ == "__main__":
    summary = run()
    print(json.dumps({label: {key: len(inputs) for key, inputs in row["all_partitions_as_complete_starting_words"].items()}
                      for label, row in summary["by_lost_word"].items()}, indent=2))
