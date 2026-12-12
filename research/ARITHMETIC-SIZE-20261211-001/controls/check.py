#!/usr/bin/env python3
"""Exact physical controls for sign-basis size and chronological queries."""

import argparse
from fractions import Fraction as F
import json
from pathlib import Path
import sys


ODD = Path(__file__).resolve().parents[2] / "ODD-EXCEPTIONS-20261211-001" / "controls"
sys.path.insert(0, str(ODD))
from messages import bit, e8, exception_test, from_test, literal_counts, ownership, restrict

from identities import (ONE, add, minus_one, monomial, multiply, raw_coefficients,
                        rows_and_multipliers, scale, squarefree_coefficients)
from query_control import make_birth, menu_ancestry, replay_queries


def support_pins(rules, values=None):
    exterior = {name for name, holders in ownership(rules).items() if len(holders) == 1}
    holders = [tuple(name for name in row.names if name in exterior) for row in rules]
    if values is None:
        # Every row has a mixed pinned word, so any allowed completion would make all rows odd.
        assert all(len(row) >= 3 for row in holders)
        values = [1] * len(rules)
        values[0] = 2
    pins = {}
    for row, ones in zip(holders, values):
        assert 0 <= ones <= len(row)
        pins.update(dict(zip(row, (1,) * ones + (0,) * (len(row) - ones))))
    assert exterior == set(pins)
    return pins


def wire(poly):
    return [[term, str(value)] for term, value in sorted(poly.items())]


def omission_counts(rules, pins):
    counts = [literal_counts(rules[:v] + rules[v + 1:], exterior=(), pins=pins)[0] for v in range(len(rules))]
    assert all(counts)
    return counts


def bridge():
    # The first table forbids words from both full parity classes. Only its 00 slice is pinned.
    A = from_test((0, 6, 3, 4), lambda w: not (w & 3 == 0 and bit(w, 2) != bit(w, 3) or w == 3))
    B = from_test((1, 3, 4, 5), lambda w: (w & 7).bit_count() % 2 != 0 or bit(w, 3) == 0)
    C = from_test((2, 5), lambda w: w.bit_count() % 2 == 0)
    assert {w.bit_count() % 2 for w in range(16) if w not in A.allowed} == {0, 1}
    rules = (A, B, C)
    pins = {0: 0, 1: 0, 6: 0, 2: 1}
    assert literal_counts(rules, pins=pins) == [0]
    positive = literal_counts(rules, pins=pins | {2: 0})[0]
    assert positive == 2
    rows, detail = rows_and_multipliers(rules, pins)
    plain, before_corrections, repair = raw_coefficients(rows, translated_check=True)
    p, q, r = 3, 4, 5
    plus = scale(add(ONE, monomial((p, q))), F(1, 2))
    a, c = minus_one(plus), scale(add(ONE, monomial((r,))), F(1, 2))
    target = add(multiply(plus, minus_one(c)), multiply(a, a), multiply(plus, multiply(c, c)))
    explicit = {p: monomial((q, q), F(-1, 4)), q: scale(ONE, F(-1, 4)), r: scale(plus, F(-1, 4))}
    assert before_corrections == target and repair == explicit
    assert before_corrections != ONE
    return {**detail, "physical_rows": [rule.names for rule in rules], "pinned_values": sorted(pins.items()),
            "original_allowed_local_masks": [sorted(rule.allowed) for rule in rules],
            "possible_after_one_pinned_bit_flip_completions": positive, "raw_with_corrections": plain,
            "completions_after_each_single_holder_omission": omission_counts(rules, pins),
            "ordinary_square_axiom_coefficients": {n: wire(p) for n, p in repair.items()},
            "ordinary_sum_before_square_axioms": wire(before_corrections),
            "specialized_squarefree": squarefree_coefficients(rows)}


def articulation(rules, pins):
    diagram, root, visible, _, _ = menu_ancestry(rules, catalog=False)
    assert not diagram.evaluate(root, pins) and set(pins) == set(visible)
    alternate, info = exception_test(rules, (1,) * len(rules), pins)
    assert not alternate and literal_counts(rules, pins=pins) == [0]
    incompatible, = info[0]["failed"]
    assert incompatible == (0, 0, ((1,), (2,)))
    assert 0 in restrict(rules, pins)[0].allowed
    flipped = literal_counts(rules, pins=pins | {5: 1})[0]
    assert flipped == 4
    rows, detail = rows_and_multipliers(rules, pins)
    raw, _, _ = raw_coefficients(rows, translated_check=True)
    repaired = squarefree_coefficients(rows)
    return {**detail, "physical_rows": [rule.names for rule in rules], "pinned_values": sorted(pins.items()),
            "locally_allowed_exception_and_two_failed_parts": incompatible, "raw_with_corrections": raw,
            "possible_after_one_pinned_bit_flip_completions": flipped,
            "completions_after_each_single_holder_omission": omission_counts(rules, pins),
            "specialized_squarefree": repaired}


def cycle_record(stem):
    rules = [e8(tuple(range(1, 9)))]
    for _ in range(stem - 1):
        previous = rules[-1].names
        make_birth(rules, previous[2:4] if len(rules) > 1 else previous[:2])
    make_birth(rules, (3, rules[-1].names[2]))
    return rules


def growth_counts(stem):
    rules = cycle_record(stem)
    pins = support_pins(rules)
    diagram, root, visible, _, _ = menu_ancestry(rules, catalog=False)
    assert not diagram.evaluate(root, pins) and set(pins) == set(visible)
    orders = (tuple(range(len(rules))), tuple(range(0, len(rules), 2)) + tuple(range(1, len(rules), 2)))
    controls = []
    for name, order in zip(("physical_order", "even_indices_then_odd"), orders):
        rows, detail = rows_and_multipliers(rules, pins, enumerate_physically=stem <= 3, priority=order)
        assert detail["blocks"] == 1
        sizes = squarefree_coefficients(rows, expand_example=stem <= 5)
        assert sizes["sign_multipliers_are_monomials"]
        controls.append({"holder_order": order, "choice": name, **sizes})
    return {"physical_rows": len(rules), "hidden_names": 2 * stem, "orders": controls}


def query_examples(fork, pins, pilot):
    result = {"articulation": replay_queries(fork, pins)}
    if not pilot:
        split = [e8(tuple(range(1, 9)))]
        for pair in ((1, 2), (3, 9), (4, 10), (5, 11), (6, 12), (7, 8), (13, 14)):
            make_birth(split, pair)
        result["two_released_pairs"] = replay_queries(split)
        assert len(result["two_released_pairs"]["choices_at_branching_holders"]) == 2
        for pair in ((39, 40), (45, 46)):
            make_birth(split, pair)
        deeper = replay_queries(split, first_hidden_names_only=14)
        examples = deeper["examples_by_failed_holder"]
        for branch, other_names in ((6, (45, 46)), (7, (39, 40))):
            assert any(branch in sample["visited_holders"] and
                       not set(other_names).intersection(sample["query_order"]) for sample in examples.values())
        result["extended_released_pairs"] = deeper
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    fork = [e8(tuple(range(1, 9)))]
    for pair in ((1, 2), (3, 4)):
        make_birth(fork, pair)
    pins = support_pins(fork, (0, 2, 2))
    data = {"general_K2": bridge(), "physical_E8_articulation": articulation(fork, pins),
            "growing_E8_block": [growth_counts(stem) for stem in ((3,) if args.pilot else (3, 5, 7, 9))],
            "chronological_queries": query_examples(fork, pins, args.pilot)}
    if args.output:
        args.output.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
