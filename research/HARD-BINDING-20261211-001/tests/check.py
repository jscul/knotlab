#!/usr/bin/env python3
"""Read-only structural controls for promised legal two-input growth."""

import argparse
from collections import Counter, defaultdict
from itertools import combinations
from math import prod
from pathlib import Path
import json
import sys

import networkx as nx
from pysat.solvers import Solver

from profiles import available, full, menu, missing_words, private_by_maker, projection, projection_consistency, verdict, write


PREVIOUS = Path(__file__).resolve().parents[2] / "LIVE-READING-20261211-001" / "census"
sys.path.insert(0, str(PREVIOUS))
from check import canonical_check, key, physical


EIGHT = frozenset((2, 4, 6))
SEVEN = frozenset((0, 2, 5, 7))
TWELVE = frozenset((5, 7))
EVEN_FIVE = frozenset((1, 3, 5))


def primitive_types(arity):
    for mask in range(1 << (arity // 2 + 1)):
        yield frozenset(k for k in range(arity + 1) if mask >> min(k, arity - k) & 1)


def parity_slices(arity, forbidden):
    result = []
    for pin in range(arity - 4):
        excluded = {k for k in range(6) if k + pin in forbidden}
        for allowed in (0, 1):
            if excluded == {k for k in range(6) if k % 2 != allowed}:
                result.append({"ones_among_pins": pin, "allowed_parity": allowed})
    return result


def is_pure_parity(arity, forbidden):
    return any(forbidden == frozenset(range(p, arity + 1, 2)) for p in (0, 1))


def symmetric_growth(arity, forbidden, depth):
    seed = (tuple(range(arity)),)
    records = {key(seed): seed}
    found = None
    result = []
    for knots in range(1, depth + 1):
        if not records:
            break
        next_records = {}
        selective = 0
        terminal = 0
        trials = 0
        block_degree = 0
        old_cut = 0
        held_cut = 0
        for rows in records.values():
            _, shape, possible = projection(rows, forbidden)
            assert all(verdict(shape, possible))
            for block in block_controls(rows):
                block_degree = max(block_degree, block["maximum_block_degree"])
                old_cut = max(old_cut, max(block["cuts_in_order"]))
                held_cut = max(held_cut, block["largest_cut_holding_one_root_to_last"])
            offered, representatives = menu(rows, forbidden)
            trials += len(representatives)
            rejected = [trial for trial in representatives if not trial["offers"]]
            terminal += not offered
            if offered and rejected:
                selective += 1
                if found is None:
                    found = {"knots": rows, "offered_pair": min(offered), "refused_pair": rejected[0]["representative"]}
            for item in representatives:
                if item["offers"]:
                    new = write(rows, item["representative"])
                    next_records.setdefault(key(new), new)
        result.append({"knots": knots, "unique_physical_records": len(records), "literal_maker_trials": trials,
                       "selective_records": selective, "terminal_records": terminal,
                       "largest_block_degree": block_degree, "largest_block_cut": old_cut,
                       "largest_block_cut_holding_one_root": held_cut})
        if not parity_slices(arity, forbidden):
            assert block_degree <= 4 and old_cut <= 4 and held_cut <= 8
        records = next_records
    return {"levels": result, "first_selective_example": found}


def census(depth):
    answer = []
    for arity in range(3, 9):
        kinds = []
        for forbidden in primitive_types(arity):
            seed = (tuple(range(arity)),)
            _, axes, feasible = projection(seed, forbidden)
            actual = all(verdict(axes, feasible))
            expected = bool(forbidden) and all(k + 1 not in forbidden for k in forbidden)
            assert actual == expected
            if actual:
                kinds.append({"excluded_weights": sorted(forbidden), "five_place_parity_slices": parity_slices(arity, forbidden),
                              "pure_parity": is_pure_parity(arity, forbidden), **symmetric_growth(arity, forbidden, depth)})
        answer.append({"arity": arity, "permutation_and_complement_invariant_tables": 1 << (arity // 2 + 1),
                       "K1_K2_K3_primitives": kinds})
    return answer


def one_record(rows, forbidden):
    private, axes, possible = projection(rows, forbidden)
    status = verdict(axes, possible)
    assert all(status)
    offered, tested = menu(rows, forbidden)
    width = len(available(rows))
    return {"knots": rows, "available_by_maker": private, "available_width": width, "missing_words": missing_words(axes, possible),
            "K1_K2_K3": status, "offered_pairs": len(offered), "refused_pairs": width * (width - 1) // 2 - len(offered),
            "literal_maker_trials": len(tested)}, offered


def release_controls(max_larger):
    eight = (tuple(range(8)),)
    eight = write(eight, (0, 1))
    for pair in ((2, 8), (3, 9), (4, 10)):
        eight = write(eight, pair)
    seven = (tuple(range(7)),)
    seven = write(seven, (0, 1))
    pre7, _ = one_record(seven, SEVEN)
    crossing7, _ = one_record(write(seven, (2, 7)), SEVEN)
    single7, _ = one_record(write(seven, (2, 3)), SEVEN)
    assert crossing7["offered_pairs"] == 10 and single7["offered_pairs"] == 0
    independent_words = {"seven_first_write": projection_consistency(seven, SEVEN),
                         "eight_first_write": projection_consistency(eight[:2], EIGHT)}
    if max_larger:
        independent_words.update(seven_cross_successor=projection_consistency(write(seven, (2, 7)), SEVEN),
                                 seven_same_maker_successor=projection_consistency(write(seven, (2, 3)), SEVEN))
    result = {"arity_seven": {"before_second_write": pre7, "cross_second_write": crossing7,
                             "same_maker_second_write": single7}, "full_word_crosschecks": independent_words}
    if not max_larger:
        return result
    pre8, before = one_record(eight, EIGHT)
    eight = write(eight, (5, 11))
    post8, after = one_record(eight, EIGHT)
    assert pre8["offered_pairs"] == 276 and pre8["refused_pairs"] == 0
    assert post8["offered_pairs"] == 278 and post8["refused_pairs"] == 100
    tested = (6, 14)
    assert tested in before and tested not in after
    assert (6, 7) in after and (12, 13) in after
    result["arity_eight_release"] = {"before": pre8, "after": post8, "distant_pair_offer_then_refusal": tested,
                                   "released_pairs_still_offered": [(6, 7), (12, 13)]}
    return result


def all_matchings(items):
    if not items:
        yield ()
        return
    first, *rest = items
    for second in rest:
        for tail in all_matchings(tuple(item for item in rest if item != second)):
            yield ((first, second), *tail)


def balanced_parts(size):
    return [frozenset(part) for count in range((size + 2) // 3, (2 * size + 2) // 3)
            for part in combinations(range(size), count)]


def cut_formula(chain_size, matching, selected):
    chain = sum((i in selected) != (i + 1 in selected) for i in range(chain_size - 1))
    added = sum((left in selected) != (right in selected) for left, right in matching)
    return 2 * chain + added


def balanced_cuts(chain_size):
    """Count both doubled-chain names and at least one name at each crossed connector."""
    balanced = balanced_parts(chain_size)
    counts = Counter()
    example = None
    for matching in all_matchings(tuple(range(chain_size))):
        minimum, part = min((cut_formula(chain_size, matching, part), tuple(sorted(part))) for part in balanced)
        counts[minimum] += 1
        if example is None or minimum > example[0]:
            example = minimum, matching, part
    return {"chain_makers": chain_size, "balanced_subsets_per_matching": len(balanced),
            "all_matchings": sum(counts.values()), "minimum_cut_histogram": dict(sorted(counts.items())),
            "best_minimum_cut": example[0], "matching": example[1], "minimizing_subset": example[2]}


def double_chain(length, arity):
    record = (tuple(range(arity)),)
    for owner in range(length - 1):
        record = write(record, private_by_maker(record)[owner][:2])
    return record


def connect_matching(rows, matching):
    for first, second in matching:
        remaining = private_by_maker(rows)
        rows = write(rows, (remaining[first][0], remaining[second][0]))
    return rows


def name_links(rows):
    by_name = defaultdict(list)
    for index, row in enumerate(rows):
        for name in row:
            by_name[name].append(index)
    return [(name, *owners) for name, owners in sorted(by_name.items()) if len(owners) == 2]


def literal_balanced_cut(rows, chain_size, matching):
    links = name_links(rows)
    all_extensions = [frozenset(part) for count in range(len(rows) - chain_size + 1)
                      for part in combinations(range(chain_size, len(rows)), count)]
    minimum = len(links)
    subsets = balanced_parts(chain_size)
    for first in subsets:
        best_here = min(sum((left in full_set) != (right in full_set) for _, left, right in links)
                        for full_set in (first | last for last in all_extensions))
        assert best_here == cut_formula(chain_size, matching, first)
        minimum = min(minimum, best_here)
    return {"balanced_chain_subsets": len(subsets), "ways_to_place_connectors_per_subset": len(all_extensions),
            "least_literal_cut": minimum}


def block_controls(rows):
    joined = nx.Graph()
    joined.add_nodes_from(range(len(rows)))
    names = name_links(rows)
    joined.add_edges_from((first, second) for _, first, second in names)
    answers = []
    for block in sorted((sorted(group) for group in nx.biconnected_components(joined))):
        members = set(block)
        local = [(name, first, second) for name, first, second in names if first in members and second in members]
        degree = Counter(owner for _, first, second in local for owner in (first, second))
        entering = [sum(second == owner for _, _, second in local) for owner in block]
        assert entering == [0] + [2] * (len(block) - 1)
        cut_sizes = []
        for size in range(1, len(block) + 1):
            present = set(block[:size])
            assert sum(first in present and second in present for _, first, second in local) == 2 * (size - 1)
            cut_sizes.append(sum((first in present) != (second in present) for _, first, second in local))
        largest_retained = 0
        for root in block:
            partial = set()
            for owner in block:
                if owner == root:
                    continue
                partial.add(owner)
                largest_retained = max(largest_retained,
                                       sum((first in partial) != (second in partial) for _, first, second in local))
        answers.append({"makers_in_order": block, "incoming_per_maker": entering, "cuts_in_order": cut_sizes,
                        "maximum_block_degree": max(degree.values()), "largest_cut_holding_one_root_to_last": largest_retained})
    return answers


def literal_clauses(rows, forbidden, pins):
    """Substitute a fixed visible list into one clause per forbidden physical word."""
    result = []
    for row in rows:
        hidden = tuple(name for name in row if name not in pins)
        pinned_ones = sum(pins[name] for name in row if name in pins)
        clauses = [frozenset((name + 1) * (-1 if values >> i & 1 else 1) for i, name in enumerate(hidden))
                   for values in range(1 << len(hidden)) if pinned_ones + values.bit_count() in forbidden]
        result.append(clauses)
    return result


def sat(rows, forbidden, pins, omitted=None):
    written = rows if omitted is None else rows[:omitted] + rows[omitted + 1:]
    clauses = literal_clauses(written, forbidden, pins)
    with Solver(name="minisat22", bootstrap_with=[list(clause) for holder in clauses for clause in holder]) as solver:
        if not solver.solve():
            return None
        joint = {abs(literal) - 1: int(literal > 0) for literal in solver.get_model()}
    joint.update(pins)
    assert all(sum(joint.get(name, 0) for name in row) not in forbidden for row in written)
    return joint


def pin_for_parity(rows):
    found = {}
    for index, group in enumerate(private_by_maker(rows)):
        assert len(group) >= 3
        # Mixed pins prevent the two exceptional constant words. Seed takes the opposite sign.
        selected = 2 if index == 0 else 1
        found.update({name: int(position < selected) for position, name in enumerate(group)})
    return found


def dp_width(rows, forbidden, pins):
    """Record the width of one actual resolution refutation by eliminating each name."""
    active = {clause for holder in literal_clauses(rows, forbidden, pins) for clause in holder}
    input_width = max(map(len, active))
    peak = input_width
    steps = []
    order = sorted(name_links(rows), key=lambda item: (item[2], item[1], item[0]))
    for name, _, _ in order:
        if frozenset() in active:
            break
        pos = name + 1
        positive = {clause for clause in active if pos in clause}
        negative = {clause for clause in active if -pos in clause}
        rest = active - positive - negative
        derived = set()
        for one in positive:
            for other in negative:
                resolvent = (one - {pos}) | (other - {-pos})
                if all(-literal not in resolvent for literal in resolvent):
                    derived.add(resolvent)
        peak = max(peak, max(map(len, derived), default=0))
        steps.append({"forgot_name": name, "resulting_clauses": len(rest | derived), "peak_width": peak})
        active = rest | derived
    assert frozenset() in active
    return {"input_width": input_width, "refutation_width_upper_bound": peak, "steps": steps}


def pinned_prefixes(rows, forbidden, make_pins, start=1):
    controls = []
    for size in range(start, len(rows) + 1):
        prefix = rows[:size]
        pins = make_pins(prefix)
        assert set(available(prefix)) == pins.keys()
        assert sat(prefix, forbidden, pins) is None
        assert sat(prefix, forbidden, {name: 0 for name in pins}) is not None
        assert all(sat(prefix, forbidden, pins, omitted=index) is not None for index in range(size))
        for name in pins:
            survivor = {old: letter for old, letter in pins.items() if old != name}
            assert sat(prefix, forbidden, survivor) is not None
        blocks = block_controls(prefix)
        controls.append({"knots": size, "available_width": len(pins), "missing_pin": pins,
                         "literal_individual_omissions": size, "literal_single_visible_erasures_of_witness": len(pins),
                         "block_count": len(blocks), "largest_prefix_cut_of_a_block": max(
                             (max(result["cuts_in_order"]) for result in blocks), default=0)})
    return controls


def wrong_pin_control(rows, forbidden, pins):
    first = next(name for name in rows[0] if name in pins)
    repaired = {**pins, first: 1 - pins[first]}
    witness = sat(rows, forbidden, repaired)
    assert witness is not None
    return {"flipped_seed_pin": first, "allowed": True, "full_witness": witness}


def pin_for_articulation(rows):
    private = private_by_maker(rows)
    counts = (6 - len(rows), *((5,) * (len(rows) - 1)))
    return {name: int(place < count) for group, count in zip(private, counts, strict=True)
            for place, name in enumerate(group)}


def pins_for_even_five(rows):
    pins = dict.fromkeys(available(rows), 0)
    first = next(name for name in rows[0] if name in pins)
    pins[first] = 1
    return pins


def width_controls(chain_size):
    cuts = [balanced_cuts(size) for size in range(4, chain_size + 1, 2)]
    balanced = cuts[-1]
    new = connect_matching(double_chain(chain_size, 8), balanced["matching"])
    simple = double_chain(len(new), 8)
    rows = (tuple(range(12)),)
    for _ in range(5):
        rows = write(rows, private_by_maker(rows)[0][:2])
    assert not parity_slices(12, TWELVE)
    changes = {}
    for title, roster, primitive, pin in (("matching", new, EIGHT, pin_for_parity),
                                         ("same_width_chain", simple, EIGHT, pin_for_parity),
                                         ("twelve_name_articulation", rows, TWELVE, pin_for_articulation)):
        actual_pins = pin(roster)
        blocks = block_controls(roster)
        hi = dp_width(roster, primitive, actual_pins)
        changes[title] = {"physical_knots": roster, "blocks_at_final_stage": blocks,
                          "prefix_projections": pinned_prefixes(roster, primitive, pin),
                          "wrong_pin": wrong_pin_control(roster, primitive, actual_pins), "resolution": hi}
    assert changes["twelve_name_articulation"]["resolution"]["input_width"] == 10
    # Without the seed, the leaves at the articulation are jointly satisfiable.
    assert sat(rows, TWELVE, pin_for_articulation(rows), omitted=0) is not None
    _, axes, allowed = projection(double_chain(4, 7), SEVEN)
    assert allowed == full(prod(axes))
    result = {"balanced_cut_censuses": cuts,
              "chosen_matching_literal_cut": literal_balanced_cut(new, chain_size, balanced["matching"]),
              "same_physical_pattern_arity7_knot_four_is_free": True, **changes}
    if chain_size == 8:
        chosen_ten = tuple((first, first + 5) for first in range(5))
        larger = connect_matching(double_chain(10, 8), chosen_ten)
        cut = literal_balanced_cut(larger, 10, chosen_ten)
        pins = pin_for_parity(larger)
        input_width = max(len(clause) for held in literal_clauses(larger, EIGHT, pins) for clause in held)
        assert cut["least_literal_cut"] == 6 and input_width == 5
        result["larger_matching"] = {"physical_knots": larger, "matching": chosen_ten,
                                     "cut": cut, "input_width": input_width,
                                     "prefix_projections": pinned_prefixes(larger, EIGHT, pin_for_parity),
                                     "wrong_pin": wrong_pin_control(larger, EIGHT, pins)}
        used_after = private_by_maker(larger)[-1][:2]
        later = write(larger, used_after)
        result["larger_matching_one_more_write"] = {"physical_knots": later, "consumed_after_matching": used_after,
                                                     "cut": literal_balanced_cut(later, 10, chosen_ten),
                                                     "prefix_projections": pinned_prefixes(later, EIGHT, pin_for_parity,
                                                                                           start=len(later))}
        pure = connect_matching(double_chain(chain_size, 5), balanced["matching"])
        result["same_matching_pure_arity_five"] = {"physical_knots": pure,
                                                   "prefix_projections": pinned_prefixes(pure, EVEN_FIVE, pins_for_even_five),
                                                   "wrong_pin": wrong_pin_control(pure, EVEN_FIVE, pins_for_even_five(pure))}
    return result


def canonical_controls():
    result = []
    for arity, excluded in ((8, EIGHT), (7, SEVEN), (5, EVEN_FIVE)):
        rows = (tuple(range(arity)),)
        relation = physical(rows, rows[0], excluded)
        result.append({"arity": arity, "written_knots": len(rows), "forbidden_weights": sorted(excluded),
                       "canonical": canonical_check(rows, rows[0], excluded, relation)})
    rows = double_chain(2, 5)
    names = available(rows)
    relation = physical(rows, names, EVEN_FIVE)
    result.append({"arity": 5, "written_knots": len(rows), "forbidden_weights": sorted(EVEN_FIVE),
                   "canonical": canonical_check(rows, names, EVEN_FIVE, relation)})
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--canonical", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = {"small_symmetric_primitives": census(2 if args.pilot else 4),
              "selectivity_controls": release_controls(not args.pilot),
              "width_controls": width_controls(4 if args.pilot else 8)}
    if args.canonical:
        result["knotlab"] = canonical_controls()
    if args.output:
        args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
