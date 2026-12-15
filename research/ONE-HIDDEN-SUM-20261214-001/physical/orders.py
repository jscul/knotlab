"""Literal replays of six issue orders with the same source replacement."""

import argparse
from dataclasses import replace
from fractions import Fraction
from functools import cache
from itertools import combinations, product
import gc
import json
from math import prod
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "ONE-COMMON-LOSS-20261214-001/physical"))
from prepare import Decisions, State, Tape, apply, degree, each, exact_factor, expand_odd_stock, mixed, offers, opening, ordinary, parity, seed, six


def pair_prepare(tape, source, stem, preserve, watches):
    first = tape.pay(f"{stem}_double_1", *source[:2])
    if preserve:
        second = tape.pay(f"{stem}_double_2", *source[2:4])
        name = f"{stem}_preserve_cross"
        tape.pay(name, first[0], second[0])
        watches[name] = source[4], first[1]
        return source[4:]
    other = source[2]
    for i in range(4):
        latest = tape.pay(f"{stem}_single_{i + 1}", first[i], other)
        other = latest[0]
    return first[4:]


def prefix():
    tape, start = opening()
    a = tape.pay("source_A", *start[:2])
    b = tape.pay("source_B", *start[2:4])
    tape.pay("source_J", a[0], b[0])
    watches = {"source_J": (start[4], a[5])}
    ready = tape.pay("source_redeem", *start[4:])
    halves, _ = expand_odd_stock(tape, ready, "expand_root")
    left, _ = expand_odd_stock(tape, halves[0], "expand_left")
    right, _ = expand_odd_stock(tape, halves[1], "expand_right")
    leaves = (*left, *right)
    chosen = [pair_prepare(tape, group, f"entrance_{i + 1}", i < 2, watches) for i, group in enumerate(leaves)]
    return tape, leaves, tuple(chosen), watches, (a[0], a[4])


def resolve(tape, pairs, stem):
    return tuple(tape.pay(f"{stem}_redeem_{i + 1}", *pair) for i, pair in enumerate(pairs))


def next_receipts(rows, issues, keep, stem):
    tape = Tape(rows)
    watches = {}
    pairs = tuple(pair_prepare(tape, group, f"{stem}_{i + 1}", keep[i], watches) for i, group in enumerate(issues))
    output = resolve(tape, pairs, stem)
    return tape.rows[len(rows):], output, watches


def score_rows(rows, issues, stem):
    tape, watches = Tape(rows), {}
    for i, group in enumerate(issues):
        pair_prepare(tape, group, f"{stem}_{i + 1}", True, watches)
    return tape.rows[len(rows):], watches


def run(diagram, stage, native, rows, watches, check_degrees=False):
    prices = []
    observed = {}
    for row in rows:
        assert set(row.pair) <= set(stage.live), (row, stage.live)
        assert offers(diagram, stage, row.pair), row
        part = native.part_of(row.pair[0])
        assert row.pair[1] in part.names
        n, s = len(stage.live), len(part)
        if check_degrees or "redeem" in row.tag or row.tag in watches:
            assert all(degree(diagram, stage, name) == s - 1 for name in row.pair)
        after = apply(diagram, stage, row.pair, row.issue)
        native.step(*row.pair, row.issue)
        if row.tag in watches:
            watch = watches[row.tag]
            assert set(watch) <= set(after.live)
            observed[row.tag] = {"pair": watch, "before_after": (offers(diagram, stage, watch), offers(diagram, after, watch))}
        prices.append({"label": row.tag, "paid": row.pair, "issue": row.issue, "N": n, "s": s,
                       "price": str(Fraction(2, n * (s - 1)))})
        stage = after
    return stage, {"watches": observed, "rows": prices,
                   "price": str(prod(Fraction(row["price"]) for row in prices))}


def port_root(destination, origin, node):
    @cache
    def copy(n):
        if n < 2:
            return n
        var, lower, higher = origin.nodes[n]
        return destination.node(var, copy(lower), copy(higher))

    return copy(node)


def record_cut(diagram, stage, native, groups, expected, rival):
    missing = diagram.negate(stage.allowed)
    formulas = [tuple(each(diagram, (mixed(diagram, group), parity(diagram, group, i))) for i in (0, 1)) for group in groups]
    names = {n for group in groups for n in group}
    exterior = tuple(sorted(set(stage.live).difference(names)))
    patterns, whole_sections, exterior_witnesses = [], [], []
    for choice in product((0, 1), repeat=4):
        looked_up = each(diagram, [table[p] for table, p in zip(formulas, choice, strict=True)])
        if diagram.conjoin(missing, looked_up):
            patterns.append(choice)
            bad = diagram.forget(diagram.conjoin(stage.allowed, looked_up), names)
            if bad != 1:
                whole_sections.append(choice)
                word = diagram.witness(diagram.negate(bad), exterior)
                exterior_witnesses.append({"parities": choice,
                                           "ones": [n for n, bit in zip(exterior, word, strict=True) if bit == "1"]})
    zero = (0, 0, 0, 0)
    expected_patterns = {zero, *(tuple(int(i == j) for i in range(4)) for j in range(4) if rival and expected[j])}
    assert set(patterns) == set(whole_sections) == expected_patterns
    actual_sixes = ()
    if not rival:
        actual_sixes = tuple(sorted(tuple(sorted(p.names)) for p in native.parts if len(p) == 6))
        assert actual_sixes == tuple(sorted(groups))
        for group in groups:
            assert exact_factor(diagram, stage, group, ordinary(diagram, (group,), 0)) == 30
    largest = max(native.parts, key=lambda part: (len(part), -min(part.names)))
    anchor = min(largest.names)
    literally_counted = degree(diagram, stage, anchor)
    assert literally_counted == len(largest) - 1
    return {"output_groups": groups, "parity_patterns": patterns, "whole_sections_at_fixed_exterior": whole_sections,
            "exterior_witnesses_by_pattern": exterior_witnesses,
            "available_names": tuple(sorted(stage.live)), "complete_part_sizes": tuple(sorted(map(len, native.parts))),
            "all_actual_six_parts": actual_sixes, "largest_part_witness": {"anchor": anchor, "partners": literally_counted}}


def inspect(diagram, stage, native, prefix_rows, groups, expected, rival, stem, checked):
    subsequent, watches = score_rows(prefix_rows, groups, stem)
    final, scoring = run(diagram, stage, native.copy(), subsequent, watches, checked)
    tags = tuple(watches)
    masks = tuple(scoring["watches"][name]["before_after"][1] for name in tags)
    assert all(scoring["watches"][name]["before_after"][0] for name in tags)
    assert masks == (expected if rival else (False,) * 4)
    assert tuple(offers(diagram, final, watches[name]) for name in tags) == masks
    controls = []
    for source, other in product(tags, repeat=2):
        if source == other or not (scoring["watches"][source]["before_after"][1] and scoring["watches"][other]["before_after"][1]):
            continue
        paid_one = apply(diagram, final, watches[source], six(1201))
        assert not offers(diagram, paid_one, watches[other])
        controls.append([watches[source], watches[other]])
    return {"ending_watch_mask": masks, "all_positive_watch_pairs_exclude_each_other": controls, **scoring}


def compare_actual(catalog, key, diagram, stage):
    store = catalog.setdefault(key, Decisions())
    identical = port_root(store, diagram, stage.allowed), tuple(sorted(stage.live))
    assert catalog.setdefault((key, "identity"), identical) == identical


def arm(mask, rival, checked, erase_all, catalog):
    tape, leaves, pending, old_watches, rival_pair = prefix()
    sensitive = iter(pending[:2])
    insensitive = iter(pending[2:])
    order = tuple(next(sensitive if flag else insensitive) for flag in mask)
    if rival:
        tape.rows = [replace(row, pair=rival_pair) if row.tag == "source_J" else row for row in tape.rows]
    new = resolve(tape, order, "first")
    diagram, native = Decisions(), State.seed()
    first, ledger = run(diagram, seed(diagram), native, tape.rows, old_watches, checked)
    earlier = ledger["watches"]["source_J"]["before_after"]
    assert earlier == (True, rival)
    assert all(ledger["watches"][f"entrance_{i + 1}_preserve_cross"]["before_after"] == earlier for i in range(2))
    result = {"rival": rival, "four_original_leaves": leaves, "pending_pairs_by_type": pending,
              "older_pair_order": order, "prefix": ledger, "first_cut": record_cut(diagram, first, native, new, mask, rival)}
    if not rival:
        compare_actual(catalog, "first", diagram, first)
    result["first_probe"] = inspect(diagram, first, native, tape.rows, new, mask, rival, "first_question", checked)

    keep = (True, True, False, False)
    suffix, second_outputs, watches = next_receipts(tape.rows, new, keep, "second")
    suffix_state = native.copy()
    second, continued = run(diagram, first, suffix_state, suffix, watches, checked)
    reduced = tuple(a and b for a, b in zip(mask, keep, strict=True))
    assert all(continued["watches"][f"second_{i + 1}_preserve_cross"]["before_after"] == (True, rival and mask[i]) for i in range(2))
    result["common_second_preparation"] = continued
    result["second_cut"] = record_cut(diagram, second, suffix_state, second_outputs, reduced, rival)
    if not rival:
        compare_actual(catalog, "second", diagram, second)
    together = [*tape.rows, *suffix]
    result["second_probe"] = inspect(diagram, second, suffix_state, together, second_outputs, reduced, rival, "second_question", checked)
    if erase_all:
        zero = (False,) * 4
        erasure, third_outputs, blank_watches = next_receipts(together, second_outputs, zero, "erase_all")
        third, ending = run(diagram, second, suffix_state, erasure, blank_watches, checked)
        result["common_erase_all"] = ending
        result["third_cut"] = record_cut(diagram, third, suffix_state, third_outputs, zero, rival)
        if not rival:
            compare_actual(catalog, "third", diagram, third)
        result["third_probe"] = inspect(diagram, third, suffix_state, [*together, *erasure], third_outputs, zero, rival, "third_question", checked)
    return result


def run_suite(pilot, include_erasure):
    catalog = {}
    patterns = [tuple(i in marked for i in range(4)) for marked in combinations(range(4), 2)]
    endings = []
    actual_prices = None
    for mask in patterns[:1] if pilot else patterns:
        erase_all = include_erasure and (all(mask[:2]) or not any(mask[:2]))
        row = {"order_mask": tuple(map(int, mask))}
        for rival, tag in ((False, "actual"), (True, "rival")):
            row[tag] = arm(mask, rival, pilot, erase_all, catalog)
            gc.collect()
        prices = tuple(row["actual"][key]["price"] for key in ("prefix", "first_probe", "common_second_preparation", "second_probe"))
        if actual_prices is None:
            actual_prices = prices
        assert prices == actual_prices
        endings.append(sum(row["rival"]["second_probe"]["ending_watch_mask"]))
        print(json.dumps(row, separators=(",", ":")), flush=True)
    if not pilot:
        assert sorted(endings) == [0, 1, 1, 1, 1, 2]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--erase", action="store_true")
    args = parser.parse_args()
    run_suite(args.pilot, args.erase)


if __name__ == "__main__":
    main()
