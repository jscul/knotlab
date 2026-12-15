"""Replay and price ordinary separations before and after spending each issue."""

import argparse
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
import gc
from itertools import combinations, combinations_with_replacement, product
import json
from math import comb, prod
from pathlib import Path
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "ONE-COMMON-LOSS-20261214-001/physical"))
from prepare import (State, Tape, apply, each, exact_factor, expand_odd_stock, issuer_groups, mixed, offers,
                     opening, ordinary, ordinary_stock, ordinary_weight_gap, parity, replay, six, verify_menu)


@dataclass(frozen=True)
class Choice:
    family: int
    a: tuple
    b: tuple
    c: tuple
    d: tuple
    other: tuple
    donors: tuple
    spare: tuple


def cross(tape, groups, tag, left, right):
    i = next(i for i, group in enumerate(groups) if left in group)
    j = next(j for j, group in enumerate(groups) if right in group)
    assert i != j
    originals = (groups[i], groups[j])
    for index in sorted((i, j), reverse=True):
        groups.pop(index)
    rest = [tuple(n for n in group if n not in (left, right)) for group in originals]
    released = [group for group in rest if len(group) == 2]
    groups.extend(group for group in rest if len(group) >= 3)
    fresh = tape.pay(tag, left, right)
    groups.append(fresh)
    return fresh, released


def stock_template(tape, original, groups, family, first, count):
    choices = []
    for i in range(count):
        k = first + i
        a, c, b, other, d = original[5 * i:5 * i + 5]
        donor = []
        for j in range(3):
            new, pairs = cross(tape, groups, f"prep_{k}_triple_{j + 1}", a[j], c[j])
            assert not pairs
            donor.append(new)
        for j in range(2):
            new, pairs = cross(tape, groups, f"prep_{k}_four_{j + 1}", b[j], other[j])
            assert not pairs
            donor.append(new)
        choices.append(Choice(family, a[3:], b[2:], c[3:], d, other[2:], tuple(donor[:4]), donor[4]))
    return choices


def prepare(sizes, counts):
    tape, independent = opening()
    parents = [independent]
    for i in range(len(sizes) - 1):
        current, *parents = parents
        children, _ = expand_odd_stock(tape, current, f"common_families_{i + 1}")
        parents.extend(children)
    parity = []
    groups = []
    choices = []
    for i, (initial, k, copies) in enumerate(zip(parents, sizes, counts, strict=True)):
        assert k % 2 == 0 and k >= 5 * copies
        stock, _ = ordinary_stock(tape, initial, k)
        family_groups = stock[:]
        choices.extend(stock_template(tape, stock, family_groups, i, len(choices) + 1, copies))
        groups.append(tuple(family_groups))
        parity.append((1 + 5 * copies) % 2)
    return tape, groups, parity, choices


def counted_groups(groups):
    return [tuple(sum(len(g) == size for g in family) for size in range(3, 7)) for family in groups]


def force_odd(tape, names, stem):
    a = tape.pay(f"{stem}_double_1", *names[:2])
    b = tape.pay(f"{stem}_double_2", *names[2:4])
    c = tape.pay(f"{stem}_cross_1", a[0], b[0])
    d = tape.pay(f"{stem}_cross_2", names[4], a[1])
    return names[5:], a[2:], b[1:], c, d


def retire_singly(tape, groups, parity, choice, w, i):
    for j, partner in enumerate(choice.donors):
        _, released = cross(tape, groups, f"use_{i}_{j + 1}", w[j], partner[0])
        assert released == ([w[4:]] if j == 3 else [])
        parity ^= (1 + len(released)) % 2
    fresh_even = tape.pay(f"redeem_{i}", *w[4:])
    return parity, [fresh_even]


def restore_main(tape, groups, parity, choice, w, i):
    start = tuple(groups)
    q = choice.donors[0]
    receipts, pairs = [], []
    for j in range(4):
        fresh, released = cross(tape, groups, f"use_{i}_{j + 1}", w[j], q[j])
        receipts.append(fresh)
        pairs.extend(released)
        parity ^= (1 + len(released)) % 2
    assert pairs == [w[4:], q[4:]]
    private = []
    for j, names in enumerate(receipts[:2], 1):
        private.append(force_odd(tape, names, f"odd_{i}_{j}"))
        groups.remove(names)
        parity ^= 1
    fresh_even = [tape.pay(f"redeem_{i}_{j}", *pair) for j, pair in enumerate(pairs, 1)]
    mapping = {**dict(zip(w, receipts[2], strict=True)), **dict(zip(q, receipts[3], strict=True))}
    assert {frozenset(mapping.get(n, n) for n in group) for group in start} == set(map(frozenset, groups))
    return parity, fresh_even, private, mapping


def take_arm(common, prepared, parity, choices, mask, same_main):
    tape = Tape(common.rows)
    groups = [list(family) for family in prepared]
    parity = parity[:]
    isolated = []
    issued = []
    for i, (choice, z) in enumerate(zip(choices, mask, strict=True), 1):
        a, b = (choice.c[0], choice.d[0]) if z else (choice.a[0], choice.b[0])
        w, released = cross(tape, groups[choice.family], f"choice_{i}", a, b)
        assert released == [choice.c[1:] if z else choice.a[1:]]
        issued.append(w)
        isolated.extend(released)
    after_choices = tuple(tuple(group) for group in groups)
    choice_totals = parity[:]
    choice_cut = len(tape.rows)
    fresh_even = []
    private = []
    substitutions = [dict() for _ in prepared]
    for i, (choice, w) in enumerate(zip(choices, issued, strict=True), 1):
        sector, total = groups[choice.family], parity[choice.family]
        if same_main:
            total, redeemed, pads, mapping = restore_main(tape, sector, total, choice, w, i)
            private.extend(pads)
            substitutions[choice.family].update(mapping)
        else:
            total, redeemed = retire_singly(tape, sector, total, choice, w, i)
        parity[choice.family] = total
        fresh_even.extend(redeemed)
    return (tape, groups, parity, isolated, fresh_even, private, choice_cut, after_choices, choice_totals, substitutions)


def physical_parts(state):
    return frozenset(p.names for p in state.parts)


def condensed(tape):
    state = State.seed()
    snapshots = []
    for row in tape.rows:
        state.step(*row.pair, row.issue)
        snapshots.append(tuple(sorted(map(len, state.parts))))
    return state, snapshots


def ordered_parts(parts, main, separated, redeemed=(), private=()):
    ordered = [*main, *(frozenset(p) for p in separated), *(frozenset(r) for r in redeemed), *private]
    assert len(ordered) == len(set(ordered)) and set(ordered) <= parts
    other = sorted(parts.difference(ordered), key=min)
    return [tuple(sorted(group)) for group in [*ordered, *other]]


def match_parts(left, right):
    bijection = {}
    for a, b in zip(left, right, strict=True):
        assert len(a) == len(b)
        overlap = set(a).intersection(b)
        bijection.update((n, n) for n in overlap)
        bijection.update(zip(sorted(set(a).difference(overlap)), sorted(set(b).difference(overlap)), strict=True))
    assert len(bijection) == len(set(bijection.values())) == sum(map(len, left))
    return sorted(bijection.items())


def pair_classes(stage, part):
    groups = issuer_groups(stage, part)
    for a, b in combinations_with_replacement(groups, 2):
        if a is b:
            if len(a) >= 2:
                yield a[:2], comb(len(a), 2)
        else:
            yield (a[0], b[0]), len(a) * len(b)


def exact_event(state, physical):
    """Probability of the frozen two-consecutive-payment loss-and-use event."""
    n = len(physical.live)
    future = six(max(physical.live) + 7)
    total = Fraction()
    rows = []
    for part in sorted(state.parts, key=lambda p: min(p.names)):
        size = len(part)
        hit_pattern = 0
        part_total = Fraction()
        tested = 0
        for pair, multiplicity in pair_classes(physical, part.names):
            tested += multiplicity
            result = state.copy()
            move = result.step(*pair, future)
            old = part.names.difference(pair)
            survivors = [(p.names & old, len(p)) for p in move.parts if p.names & old]
            survivors.sort(key=lambda item: len(item[0]))
            if len(survivors) != 2 or len(survivors[0][0]) != 2 or len(survivors[1][0]) <= 2:
                continue
            b, c = len(survivors[1][0]), survivors[1][1]
            assert b == size - 4
            hit_pattern += multiplicity
            part_total += Fraction(2 * multiplicity, n * (size - 1)) * Fraction(b * (2 * c - b - 1), (n + 4) * (c - 1))
        assert tested == comb(size, 2)
        rows.append((size, hit_pattern, part_total))
        total += part_total
    return rows, total


def event_from_main_groups(families, n):
    result = Fraction()
    for family in families:
        s = sum(map(len, family))
        triple_names = 3 * sum(len(g) == 3 for g in family)
        b = s - 4
        result += Fraction(2 * triple_names * (s - triple_names), n * (s - 1)) * Fraction(b * (s + 7), (n + 4) * (s + 1))
    return result


def next_comparisons(tape, diagram, stage, state, choices, mask):
    rows = []
    for choice, z in zip(choices, mask, strict=True):
        pair = choice.b[1], choice.spare[0]
        watch = choice.b[2], choice.spare[1]
        second = choice.spare[1], choice.spare[2]
        assert offers(diagram, stage, pair) and offers(diagram, stage, watch)
        n, s = len(stage.live), len(state.part_of(pair[0]))
        fresh = six(9 + 6 * len(tape.rows))
        after = apply(diagram, stage, pair, fresh)
        assert offers(diagram, after, watch) == z and offers(diagram, after, second)
        reference = state.copy()
        movement = reference.step(*pair, fresh)
        parts = physical_parts(reference)
        verify_menu(diagram, after, parts)
        old = movement.old.names.difference(pair)
        loss = comb(len(old), 2) - sum(comb(len(old.intersection(p)), 2) for p in parts)
        pair_separated = frozenset(choice.b[2:]) in parts
        assert pair_separated != z and loss == (0 if z else 2 * (s - 4))
        rows.append({"common_pair": pair, "common_watch": watch, "common_second_pair": second,
                     "watch_before_after": (True, z), "B_other_two_separate": pair_separated,
                     "old_meetings_lost": loss, "named_first_price": Fraction(2, n * (s - 1)),
                     "named_second_price": Fraction(2, (n + 4) * (len(reference.part_of(second[0])) - 1))})
    return rows


def test_arm(common, prepared, initial_totals, choices, mask, same_main):
    result = take_arm(common, prepared, initial_totals, choices, mask, same_main)
    tape, groups, totals, separated, even, private, choice_cut, early_groups, early_totals, maps = result
    prefix = Tape(tape.rows[:choice_cut])
    pre_d, pre, pre_parts, _ = replay(prefix)
    early_mains = [frozenset(n for g in family for n in g) for family in early_groups]
    for main, family, total in zip(early_mains, early_groups, early_totals, strict=True):
        assert main in pre_parts
        exact_factor(pre_d, pre, main, ordinary(pre_d, family, total))
    for pair in separated:
        assert frozenset(pair) in pre_parts
        assert exact_factor(pre_d, pre, pair, ordinary(pre_d, (pair,), 1)) == 2
    before_parts = ordered_parts(pre_parts, early_mains, separated)
    cut_reference, _ = condensed(prefix)
    before_comparisons = next_comparisons(prefix, pre_d, pre, cut_reference, choices, mask)
    before_event = exact_event(cut_reference, pre)
    assert before_event[1] == event_from_main_groups(early_groups, len(pre.live))
    early_n = len(pre.live)
    del pre_d, pre
    gc.collect()
    d, local, parts, ledger = replay(tape)
    reference, snapshots = condensed(tape)
    assert physical_parts(reference) == parts
    main = [frozenset(n for g in family for n in g) for family in groups]
    for part, entries, target in zip(main, groups, totals, strict=True):
        assert part in parts
        exact_factor(d, local, part, ordinary(d, entries, target))
    for pairs in separated:
        assert frozenset(pairs) in parts
        assert exact_factor(d, local, pairs, ordinary(d, (pairs,), 1)) == 2
    for receipt in even:
        assert frozenset(receipt) in parts
        assert exact_factor(d, local, receipt, ordinary(d, (receipt,), 0)) == 30
    pad_parts = []
    for pad in private:
        names = frozenset(n for g in pad for n in g)
        assert len(names) == 22 and names in parts
        formula = each(d, [parity(d, names, 1), *(mixed(d, g) for g in pad if len(g) > 1)])
        assert exact_factor(d, local, names, formula) == 1614480
        pad_parts.append(names)
    main_bijections = []
    if same_main:
        assert totals == early_totals
        for i, (old, new, rename) in enumerate(zip(early_groups, groups, maps, strict=True)):
            assert {frozenset(rename.get(n, n) for n in g) for g in old} == set(map(frozenset, new))
            main_bijections.append(sorted((n, rename.get(n, n)) for n in early_mains[i]))
    counts = counted_groups(groups)
    after_event = exact_event(reference, local)
    assert after_event[1] == event_from_main_groups(groups, len(local.live))
    if same_main:
        assert before_event[1] * early_n * (early_n + 4) == after_event[1] * len(local.live) * (len(local.live) + 4)
    record = {"mask_Z": mask, "whole_size": len(local.live), "main_sizes": tuple(map(len, main)),
              "totals_mod_2": totals, "size_after_choices": early_n, "groups_after_choices_3_to_6": counted_groups(early_groups),
              "groups_after_complete_use_3_to_6": counts, "matched_menu_trace": snapshots[len(common.rows):],
              "retirement_inputs": [row.pair for row in tape.rows[choice_cut:]], "suffix": ledger[len(common.rows):],
              "suffix_global_price": prod(row[-1] for row in ledger[len(common.rows):]),
              "separated_selection_pairs": separated, "redeemed_even_sixes": even,
              "private_odd_filter_parts": [sorted(p) for p in pad_parts], "restored_main_bijections": main_bijections,
              "parts_after_choices": before_parts,
              "parts_after_complete_use": ordered_parts(parts, main, separated, even, pad_parts),
              "event_per_part_before_retirement": before_event,
              "next_watched_tests_before_retirement": before_comparisons,
              "event_per_part": after_event,
              "next_watched_tests": next_comparisons(tape, d, local, reference, choices, mask),
              **verify_menu(d, local, parts)}
    assert all(reference.part_of(choice.spare[0]).names == main[choice.family] for choice in choices)
    return record


def run_suite(sizes, counts, pilot=False, same_main=False):
    begin = perf_counter()
    common, groups, parity, choices = prepare(sizes, counts)
    masks = list(product((False, True), repeat=len(choices)))
    if pilot:
        masks = [masks[0], masks[-1]]
    rows = []
    for mask in masks:
        rows.append(test_arm(common, groups, parity, choices, mask, same_main))
        gc.collect()
    baseline = rows[0]
    for row in rows:
        assert row["retirement_inputs"] == baseline["retirement_inputs"]
        assert row["matched_menu_trace"] == baseline["matched_menu_trace"]
        assert row["suffix_global_price"] == baseline["suffix_global_price"]
        assert [s[-1] for s in row["suffix"]] == [s[-1] for s in baseline["suffix"]]
        assert [t["named_first_price"] for t in row["next_watched_tests"]] == [t["named_first_price"] for t in baseline["next_watched_tests"]]
        for key in ("parts_after_choices", "parts_after_complete_use"):
            mapping = match_parts(baseline[key], row[key])
            alignment = dict(mapping)
            if key == "parts_after_choices":
                assert all(alignment[n] == n for pair in row["retirement_inputs"] for n in pair if n in alignment)
            else:
                assert all(alignment[n] == n for test in row["next_watched_tests"]
                           for field in ("common_pair", "common_watch", "common_second_pair") for n in test[field])
            row[key + "_bijection"] = mapping
    same_counts = {}
    for row in rows:
        multiplicity = tuple(sum(z for c, z in zip(choices, row["mask_Z"], strict=True) if c.family == i)
                             for i in range(len(sizes)))
        expected = same_counts.setdefault(multiplicity, row["event_per_part"][1])
        assert row["event_per_part"][1] == expected
        for k in ("groups_after_choices_3_to_6", "groups_after_complete_use_3_to_6"):
            assert [tuple(a - b for a, b in zip(g, h, strict=True)) for g, h in zip(baseline[k], row[k], strict=True)] == [
                (m, -m, -m, m) for m in multiplicity]
    return {"sizes": sizes, "counts": counts, "same_main_after_use": same_main,
            "ordinary_weight_difference_X_minus_Z": ordinary_weight_gap(),
            "prescribed_common_prefix": [(x.tag, x.pair, x.issue) for x in common.rows], "rows": rows,
            "seconds": round(perf_counter() - begin, 3)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--blocks", type=int, default=2)
    parser.add_argument("--families", type=int, nargs="+")
    parser.add_argument("--return-main", action="store_true")
    args = parser.parse_args()
    if args.families:
        sizes, counts = tuple(args.families), (1,) * len(args.families)
    else:
        k = 5 * args.blocks
        sizes, counts = (k + k % 2,), (args.blocks,)
    result = run_suite(sizes, counts, args.pilot, args.return_main)
    print(json.dumps(result, default=str, separators=(",", ":")), flush=True)


if __name__ == "__main__":
    main()
