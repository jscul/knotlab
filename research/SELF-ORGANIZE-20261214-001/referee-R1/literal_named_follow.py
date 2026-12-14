"""Literal checks of later births that use the join's own fresh names."""

import argparse
from functools import cache
from itertools import product
import json
from pathlib import Path
from time import perf_counter

from literal_histories import (
    ALLOWED_WEIGHTS,
    JOIN,
    ROOTS,
    SEED,
    advance,
    independent_order_check,
    physical_closure,
    prepare,
    survey,
)


def parity_counts(diagram, root, names):
    positions = {name: index for index, name in enumerate(names)}

    @cache
    def visit(node, first):
        if node == 0:
            return 0, 0
        if node == 1:
            free = len(names) - first
            if free == 0:
                return 1, 0
            return (1 << (free - 1),) * 2
        name, low, high = diagram.nodes[node]
        index = positions[name]
        low_even, low_odd = visit(low, index + 1)
        high_even, high_odd = visit(high, index + 1)
        even, odd = low_even + high_odd, low_odd + high_even
        if index > first:
            return ((even + odd) << (index - first - 1),) * 2
        return even, odd

    return visit(root, 0)


def choose_word(diagram, root):
    assert root != 0
    ones = set()
    while root > 1:
        name, low, high = diagram.nodes[root]
        if low == 0:
            ones.add(name)
            root = high
        else:
            root = low
    return ones


def cube(diagram, names, ones):
    root = 1
    for name in reversed(names):
        root = diagram.node(name, 0, root) if name in ones else diagram.node(name, root, 0)
    return root


def paid_filling_validation(history, live_ones):
    all_knots = [SEED, *(pair + fresh for pair, fresh in history.rows)]
    masks = [sum(1 << (n - 1) for n in names) for names in all_knots]
    paid_mask = sum(1 << (n - 1) for pair, _ in history.rows for n in pair)
    live_mask = sum(1 << (n - 1) for n in live_ones)
    checked = 0
    paid_word = paid_mask
    while True:
        checked += 1
        word = live_mask | paid_word
        if all((word & mask).bit_count() in ALLOWED_WEIGHTS for mask in masks):
            return checked, True
        if paid_word == 0:
            return checked, False
        paid_word = (paid_word - 1) & paid_mask


def outside_projection(diagram, panel, *, check_words):
    """Which outside words can extend to an entirely missing unpaid word?"""
    outside = None
    projections = []
    missing_relations = []
    for history, swaps in panel.values():
        # The only renamed live names belong to the closures.
        inside = set.union(*(physical_closure(history, six) for six in ROOTS))
        exterior = tuple(sorted(history.live - inside))
        assert all(swaps.get(n, n) == n for n in exterior)
        if outside is not None:
            assert exterior == outside
        outside = exterior
        missing = diagram.negate(history.allowed)
        missing_relations.append(missing)
        projections.append(diagram.exists(missing, inside) if inside else missing)

    counts = {}
    witnesses = {}
    for bits in product((False, True), repeat=len(projections)):
        root = 1
        for value, projection in zip(bits, projections):
            root = diagram.and_(root, projection if value else diagram.negate(projection))
        if root == 0:
            continue
        pattern = "".join("1" if bit else "0" for bit in bits)
        counts[pattern] = parity_counts(diagram, root, outside)
        if len(set(bits)) == 1:
            continue
        ones = choose_word(diagram, root)
        outside_word = sum(1 << (n - 1) for n in ones)
        assert tuple(diagram.allows(proj, outside_word) for proj in projections) == bits
        observation = {"outside_names_set_to_one": sorted(ones), "missing_extensions": {}}
        fixed_outside = cube(diagram, outside, ones)
        for (label, (history, _)), missing, expected in zip(panel.items(), missing_relations, bits):
            completion = diagram.and_(missing, fixed_outside)
            assert bool(completion) == expected
            if completion == 0:
                observation["missing_extensions"][label] = None
                continue
            full_ones = choose_word(diagram, completion)
            assert full_ones.intersection(outside) == ones
            record = {"unpaid_names_set_to_one": sorted(full_ones)}
            if check_words:
                checked, has_filling = paid_filling_validation(history, full_ones)
                assert not has_filling
                record["explicit_paid_fillings_all_rejected"] = checked
            observation["missing_extensions"][label] = record
        witnesses[pattern] = observation
    assert sum(map(sum, counts.values())) == 1 << len(outside)
    return {
        "unpaid_names_outside_both_closures": outside,
        "counts_by_history_pattern_as_even_and_odd": counts,
        "different_outcomes_witnesses": witnesses,
    }


def primitive_payment_check(diagram, panel, pair):
    answer = {}
    for key, (history, swaps) in panel.items():
        paid = tuple(swaps.get(n, n) for n in pair)
        assert set(paid) <= history.live
        first = 9 + 6 * len(history.rows)
        fresh = tuple(range(first, first + 6))
        joint = diagram.and_(history.allowed, diagram.primitive(paid + fresh))
        possible = diagram.exists(joint, set(paid))
        answer[key] = possible != 1
    return answer


def named_line(payments, checked_pairs):
    diagram, panel, _ = prepare("B", True)
    panel = advance(diagram, panel, JOIN)
    join_names = frozenset(next(iter(panel.values()))[0].rows[-1][1])
    descendants = join_names
    observations = []
    for step, payment in enumerate((None, *payments)):
        if payment is not None:
            panel = advance(diagram, panel, payment)
            if descendants.intersection(payment):
                descendants = descendants.union(next(iter(panel.values()))[0].rows[-1][1])
        obs, menus = survey(diagram, panel, join_names, descendants - join_names)
        live = next(iter(panel.values()))[0].live
        chosen = [pair for pair in checked_pairs if set(pair) <= live]
        controls = {}
        for pair in chosen:
            assert all(swaps.get(n, n) == n for _, swaps in panel.values() for n in pair)
            measured = {label: pair in menu for label, menu in menus.items()}
            proposed = primitive_payment_check(diagram, panel, pair)
            assert measured == proposed
            controls[str(pair)] = "".join("1" if legal else "0" for legal in measured.values())
        obs["paid_to_reach_cut"] = payment if payment is not None else JOIN
        obs["unrenamed_pair_patterns_verified_by_physical_payment"] = controls
        obs["outside_missing_word_projection"] = outside_projection(diagram, panel, check_words=step == 2)
        observations.append(obs)
    return {
        "history_order": list(panel),
        "physically_paid_pairs": {key: [pair for pair, _ in history.rows] for key, (history, _) in panel.items()},
        "whole_conjunction_and_reversed_name_validation": independent_order_check(diagram, panel),
        "cuts": observations,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    start = perf_counter()
    direct_uses = named_line(((14, 45), (20, 51), (52, 57)),
                            ((22, 34), (22, 46), (22, 51), (34, 57), (46, 53), (46, 58), (53, 58), (58, 63)))
    two_joins = named_line(((14, 20), (45, 51)), ((22, 34), (22, 46), (46, 52), (46, 57), (52, 57)))
    output = {
        "meaning": "a 1 in an outside word's row means there exists a filling of closure names with no satisfying filling of paid names",
        "three_births_using_successive_products": direct_uses,
        "two_closure_joins_then_use_of_both_products": two_joins,
        "elapsed_seconds": perf_counter() - start,
    }
    with args.output.open("x") as file:
        json.dump(output, file, indent=2)
        file.write("\n")
    for case in (direct_uses, two_joins):
        for obs in case["cuts"]:
            outside_counts = obs["outside_missing_word_projection"]["counts_by_history_pattern_as_even_and_odd"]
            controls = obs["unrenamed_pair_patterns_verified_by_physical_payment"]
            print(obs["paid_to_reach_cut"], obs["part_sizes"], outside_counts, controls)
    print(f"elapsed {output['elapsed_seconds']:.3f} seconds")


if __name__ == "__main__":
    main()
