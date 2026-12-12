"""Finite checks of complete bindings and of a single assignment's minimal pins."""

import argparse
import json
import resource
from itertools import product
from time import monotonic

from literal import Physical, accepts, bound, fresh, loose, read
from widest import bitsets_crosscheck, census, independence_of_side, repeated, snapshot, spend_released_pair, validate_failure
from words import alternating, check_alternating, enumerate_words, two_knots


def double_chain(r, length):
    roster = [tuple(range(1, r + 1))]
    for _ in range(1, length):
        roster.append(fresh(roster, roster[-1][-2:]))
    widths = []
    for size in range(1, length + 1):
        data = snapshot(roster[:size])
        assert data["maximum_excess"] == 0
        widths.append(data["maximum_width"])
    return {"roster": roster, "widest_binding_at_each_size": widths}


def word_comparisons(r, census_rows):
    result = {}
    for label, earlier_size, difference in (("tie", r - 3, 0), ("strictly_wider_earlier", r - 2, 1)):
        before, _ = alternating(r, earlier_size)
        after, _ = alternating(r, earlier_size + 1)
        assert before == after[:-1]
        card = check_alternating(r, earlier_size)["all_choices_for_one_internal_one"][0]
        old = card["word_width"]
        new = len(loose(after))
        dd = Physical()
        assert bound(dd, read(dd, after, loose(after)), loose(after))
        assert read(dd, before, card["pins"]) == read(dd, after, card["pins"])
        assert old - new == difference
        for row in census_rows:
            if row["size"] >= earlier_size:
                break
            next_width = r + (r - 4) * row["size"]
            bound_on_words = row["max_connected_component_bound_on_word_width"]
            assert bound_on_words - next_width < difference
        result[label] = {"earlier_size": earlier_size, "birth": earlier_size + 1,
                         "earlier_minimal_word_width": old, "new_once_used_width": new,
                         "earlier_support_projection_preserved": True,
                         "earlier_roster": before, "new_inputs": after[-1][:2]}
    return result


def exclude_earlier_strict_loss(r, last_earlier_size):
    # With only one holder omitted, seven of eight (or five of six)
    # shared places into the connected remainder would free its exterior.
    for exterior_size in (0, 1):
        for pins in product((0, 1), repeat=exterior_size):
            fill = pins[0] if pins else 0
            shared = r - exterior_size
            assert all(accepts(sum(pins) + (shared - 1) * fill + last, r) for last in (0, 1))
    bounds = {}
    for n in range(1, last_earlier_size + 1):
        by_omissions = [0]
        for k in range(1, n):
            # At least n-k-1 names shared inside the connected kept set.
            gain = 2 * (n - 1) - (r - 2) * k
            if k == 1:
                gain = min(gain, r - 4)
            by_omissions.append(gain)
        bounds[n] = max(by_omissions)
        assert bounds[n] <= r - 4
    return bounds


def run(r, pilot):
    seed = tuple(range(1, r + 1))
    graph_census = census(r, 3 if pilot else 6)
    repeat_length = (r - 2) if pilot else (8 if r == 6 else 11)
    extremal = repeated(r, repeat_length)
    rows = tuple(extremal["physical_roster"])
    two = two_knots(r, use_canonical=(r == 6 and not pilot), enumerate_all=(r == 6 or not pilot))
    out = {"arity": r, "one_holder_exhaustive_words": enumerate_words((seed,)),
           "census": graph_census, "repetitions": extremal, "two_holders": two}
    if pilot:
        return out

    out["first_tie_spending_both_remaining_names"] = spend_released_pair(r, rows)
    strict_card = validate_failure({"earlier_roster": rows[:-1], "later_roster": rows,
                                    "new_inputs": rows[-1][:2]})
    assert strict_card["earlier"]["maximum_width"] > strict_card["later"]["once_used_width"]
    out["earlier_binding_strictly_wider_on_repeated_example"] = strict_card
    out["strict_loss_excluded_through_preceding_sizes"] = exclude_earlier_strict_loss(r, len(rows) - 2)
    final = strict_card["later"]
    assert independence_of_side(rows, final["one_widest_list"], final["omitted_indices"])
    assert independence_of_side(rows, loose(rows), ())
    out["essential_holder_checks_at_last_size"] = {
        "widest_list_freed_exactly_by_its_kept_holders": True, "once_used_list_freed_by_each_holder": True}
    out["double_chain"] = double_chain(r, 7)
    part, _ = alternating(r, 3)
    out["three_holder_all_cut_candidates_and_maximal_free_lists"] = bitsets_crosscheck(part, "maximal_free")
    out["alternating_word_witnesses"] = {
        n: check_alternating(r, n, enumerate_all=(r == 6 and n == 3)) for n in range(3, 7)}
    out["first_earlier_word_comparisons"] = word_comparisons(r, graph_census["statistics"])
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    start = monotonic()
    dd = Physical()
    assert read(dd, (), ()) == 1
    result = {"mode": "pilot" if args.pilot else "finite checks",
              "empty_history": {"empty_assignment_allowed": True, "has_a_missing_word": False}}
    for r in (6, 8):
        then = monotonic()
        result[str(r)] = run(r, args.pilot)
        result[str(r)]["seconds"] = round(monotonic() - then, 6)
    result["seconds"] = round(monotonic() - start, 6)
    result["peak_kib"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    print(json.dumps(result, separators=(",", ":")))


if __name__ == "__main__":
    main()
