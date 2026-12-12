#!/usr/bin/env python3
"""Exact rational and physical controls for the free-completion contraction."""

import argparse
from collections import Counter
from fractions import Fraction
from itertools import combinations
import json
from math import comb, prod
from pathlib import Path
import sys

from counts import all_signed_counts, literal_assignment_counts, occurrences, physical_counts


sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "LIVE-READING-20261211-001" / "replay"))
from diagram import Diagram


A = Fraction(2, 5)
B = Fraction(5, 4)


def subsets(names):
    for size in range(len(names) + 1):
        yield from combinations(names, size)


def formula_bound(arity, loose, joined_in, chosen_in, chosen_out):
    """Sum absolute Fourier coefficients, combining the full subset first."""
    joined = arity - loose
    q = Fraction(4, 2**arity)
    even, odd = 0, 0
    for earlier in range(joined_in + 1):
        for later in range(joined - joined_in + 1):
            weight = comb(joined_in, earlier) * comb(joined - joined_in, later) * B**earlier * A**later
            if (earlier + later) % 2 == 0:
                even += weight
            else:
                odd += weight
    chosen = chosen_in + chosen_out
    numerator = q * (odd if chosen % 2 else even)
    if chosen == loose:
        numerator += (1 - 2 * q) * B**joined_in * A**(joined - joined_in)
    alpha = numerator / (A**chosen_in * B**chosen_out)
    beta = q * (even - 1)
    return alpha, beta


def contraction(max_arity):
    summaries = []
    for arity in range(6, max_arity + 1, 2):
        records = []
        for loose in range(1, arity + 1):
            for joined_in in range(min(2, arity - loose) + 1):
                for chosen_in in range(min(2 - joined_in, loose) + 1):
                    for chosen_out in range(min(2, loose - chosen_in) + 1):
                        if chosen_in + chosen_out:
                            case = (loose, joined_in, chosen_in, chosen_out)
                            alpha, beta = formula_bound(arity, *case)
                            records.append((alpha + beta, case, alpha, beta))
        bound, case, alpha, beta = max(records)
        assert bound <= Fraction(39089, 40000) < 1
        summaries.append({"arity": arity, "cases": len(records), "max_sum": bound,
                          "loose_joined_in_chosen_in_chosen_out": case, "alpha": alpha, "beta": beta,
                          "max_without_denominator_sensitivity": max(record[2] for record in records)})
    arity = 12
    tail = ((1 + A**-2) * Fraction(4, 2**arity) * (1 + B)**2 * (1 + A)**(arity - 3)
            + B**2 * A**(arity - 6))
    assert tail < Fraction(3, 4)
    return {"individual_arities": summaries, "tail_bound_at_12": tail,
            "per_unit_arity_tail_ratios": ((1 + A) / 2, A)}


def incoming(row, index):
    return frozenset(row[:2]) if index else frozenset()


def verify_growth(rows):
    diagram = Diagram()
    current = 1
    free = set()
    used = set()
    for index, row in enumerate(rows):
        compact = Diagram()
        current = diagram.copy_to(current, compact)
        diagram = compact
        old = incoming(row, index)
        fresh = set(row) - old
        assert len(old) == (2 if index else 0) and old <= free and not used.intersection(fresh)
        constraint = diagram.weight(row, (0, *range(1, len(row), 2), len(row)))
        current = diagram.both(current, constraint)
        for name in sorted(old):
            current = diagram.hide(current, name)
        free.difference_update(old)
        free.update(fresh)
        used.update(fresh)
        assert current not in (0, 1)
        # If every word of one parity is allowed, forgetting any name is free.
        half = diagram.parity(free, (index + 1) % 2)
        assert diagram.both(diagram.negate(current), half) == 0, (index, row)
        if index < 3:
            assert all(diagram.hide(current, name) == 1 for name in free)
    return len(rows)


def powers_of_sign(counts, positions):
    return sum(count * (-1)**((mask & positions).bit_count() % 2) for mask, count in enumerate(counts))


def masks_for(live, owners, rows):
    positions = tuple(sorted(owners))
    allowed = []
    for size in range(1, min(4, len(owners)) + 1):
        candidates = [names for names in combinations(positions, size)
                      if max(Counter(owners[n] for n in names if n not in incoming(rows[owners[n]], owners[n])).values(), default=0) <= 2]
        if size == 1 or len(candidates) < 8:
            allowed.extend(candidates)
        else:
            allowed.extend(candidates[j * (len(candidates) - 1) // 7] for j in range(8))
    for j, names in live.items():
        if 1 <= len(names) <= 4:
            local = names.difference(incoming(rows[j], j))
            if len(local) <= 2:
                allowed.append(tuple(sorted(names)))
    return sorted(set(allowed), key=lambda names: (len(names), names))


def validate_deletion(rows, indices, choose, live, owners):
    chosen = frozenset(choose)
    earliest = min(owners[n] for n in choose)
    physical = rows[earliest]
    selected_here = chosen & live[earliest]
    external = chosen - selected_here
    joined = tuple(sorted(set(physical) - live[earliest]))
    loose, k = len(live[earliest]), len(selected_here)
    old = incoming(physical, earliest)
    joined_in = len(old.intersection(joined))
    chosen_in = len(old & selected_here)
    chosen_out = k - chosen_in
    original = physical_counts(tuple(rows[j] for j in indices), choose)
    actual = Fraction(powers_of_sign(original, (1 << len(choose)) - 1), sum(original))
    smaller = tuple(rows[j] for j in indices if j != earliest)
    names = (*joined, *sorted(external))
    counts = physical_counts(smaller, names)
    total = sum(counts)
    assert total > 0
    transform = all_signed_counts(counts)

    per_assign = 1 << len(joined)
    external_mask = ((1 << len(external)) - 1) << len(joined)
    normalizer, signed_constant = 0, 0
    for c in (0, 1):
        at = c * (per_assign - 1)
        normalizer += sum(counts[at::per_assign])
        signed_constant += (-1)**(k * c) * powers_of_sign(counts[at::per_assign], external_mask >> len(joined))
    raw_num = -int(k == loose) * transform[external_mask | (per_assign - 1)] + Fraction(2, 2**loose) * signed_constant
    raw_den = total + Fraction(2, 2**loose) * normalizer
    assert actual == raw_num / raw_den, (indices, choose, actual, raw_num, raw_den)

    q = Fraction(4, 2**len(physical))
    expanded_num = -int(k == loose) * transform[external_mask | (per_assign - 1)]
    expanded_den = total
    for mask in range(per_assign):
        if mask.bit_count() % 2 == k % 2:
            expanded_num += q * transform[external_mask | mask]
        if mask.bit_count() % 2 == 0:
            expanded_den += q * transform[mask]
    assert (expanded_num, expanded_den) == (raw_num, raw_den)

    all_owners = {n: j for j in indices if j != earliest for n in rows[j] if n in names}
    assert set(all_owners) == set(names)
    for test in (set(names), set(joined)):
        outgoing = Counter(all_owners[n] for n in test if n not in incoming(rows[all_owners[n]], all_owners[n]))
        assert max(outgoing.values(), default=0) <= 2
    weight = prod(A if n in incoming(rows[owners[n]], owners[n]) else B for n in choose)
    alpha, beta = formula_bound(len(physical), loose, joined_in, chosen_in, chosen_out)
    assert abs(actual) <= alpha * weight and alpha + beta < 1
    return (len(physical), loose, joined_in, chosen_in, chosen_out)


def deletion_controls(rows, indices_cases):
    counted = Counter()
    for indices in indices_cases:
        present = occurrences(tuple(rows[j] for j in indices))
        live = {j: {name for name in rows[j] if present[name] == 1} for j in indices}
        owners = {name: j for j, available in live.items() for name in available}
        for choose in masks_for(live, owners, rows):
            counted[validate_deletion(rows, indices, choose, live, owners)] += 1
    return {"induced_sets": len(indices_cases), "moments": counted.total(),
            "case_arity_loose_joined_in_chosen_in_chosen_out_multiplicity": [(*key, value) for key, value in sorted(counted.items())]}


def equal(counts):
    return Fraction(counts[0] + counts[3], sum(counts))


def distribution(counts):
    return tuple(Fraction(n, sum(counts)) for n in counts)


def total_variation(first, second):
    return sum(abs(a - b) for a, b in zip(distribution(first), distribution(second))) / 2


def chain(seed, input_pair, arity, length, first_fresh):
    rows = []
    pair = input_pair
    for index in range(length):
        start = first_fresh + (arity - 2) * index
        new = tuple(range(start, start + arity - 2))
        rows.append((*pair, *new))
        pair = new[:2]
    return (seed, *rows)


def verify_chain(arity, depth):
    seed = tuple(range(arity))
    rows = chain(seed, seed[:2], arity, depth, arity)
    ratio = Fraction(1)
    saved = []
    for step in range(depth + 1):
        continuation = rows[1:step + 1]
        if continuation:
            tail = physical_counts(continuation, seed[:2])
            ratio = 1 + ratio / (2**(arity - 4) * (ratio + 1))
            assert tail[0] == tail[3] and tail[1] == tail[2] and Fraction(tail[0], tail[1]) == ratio
        counts = physical_counts(rows[:step + 1], seed[:2])
        seed_equal = equal(physical_counts((seed,), seed[:2]))
        actual = equal(counts)
        assert actual == ratio * seed_equal / (ratio * seed_equal + 1 - seed_equal)
        saved.append({"births": step, "tail_equal_to_mixed": ratio, "complete_count_seed_pair_equal": actual,
                      "successive_uniform_seed_pair_equal": seed_equal})
    return {"legal_prefixes": verify_growth(rows), "last_cutoffs": saved}


def paired(names):
    return tuple(zip(names[::2], names[1::2]))


def fully_paired(arity, layers):
    seed = tuple(range(arity))
    terminal = paired(seed)
    rows = [seed]
    levels = [(1, terminal)]
    for _ in range(layers):
        following = []
        for pair in terminal:
            start = max(rows[-1]) + 1
            fresh = tuple(range(start, start + arity - 2))
            rows.append((*pair, *fresh))
            following.extend(paired(fresh))
        terminal = tuple(following)
        levels.append((len(rows), terminal))
    return tuple(rows), tuple(levels)


def paired_transfer(arity, layers):
    seed_equal, seed_mixed = 1, 1
    child_pairs = arity // 2 - 1
    totals = []
    for _ in range(layers):
        same, mixed = seed_equal, seed_mixed
        even = sum(comb(child_pairs, k) * mixed**k * same**(child_pairs - k) for k in range(0, child_pairs + 1, 2))
        odd = sum(comb(child_pairs, k) * mixed**k * same**(child_pairs - k) for k in range(1, child_pairs + 1, 2))
        seed_equal, seed_mixed = (2**child_pairs * odd + same**child_pairs, 2**child_pairs * even)
        totals.append((seed_equal, seed_mixed))
    return totals


def paired_controls(arity, layers):
    rows, levels = fully_paired(arity, layers)
    seed = rows[0]
    seed_base = physical_counts((seed,), seed)
    results = []
    for level, (same, mixed) in enumerate(paired_transfer(arity, layers), 1):
        end, terminal = levels[level]
        roster = rows[:end]
        free = physical_counts(roster, seed)
        for word, base in enumerate(seed_base):
            mass = prod(same if ((word >> (2 * j)) & 3) in (0, 3) else mixed for j in range(arity // 2))
            assert free[word] == base * mass
        zeros = tuple((name, 0) for pair in terminal for name in pair)
        split = tuple((name, value) for pair in terminal for name, value in zip(pair, (0, 1)))
        zero_counts = physical_counts(roster, seed, zeros)
        record = {"complete_layers": level, "knots": end, "seed_words_free": sum(x > 0 for x in free),
                  "seed_words_zero_pins": sum(x > 0 for x in zero_counts),
                  "seed_pair_equal_free": equal(physical_counts(roster, seed[:2]))}
        if arity == 6:
            forced = physical_counts(roster, seed, split)
            assert {word for word, count in enumerate(forced) if count} == {word for word in range(64)
                    if all((word >> at) & 3 in (1, 2) for at in (0, 2, 4))}
            record.update(seed_words_mixed_pins=sum(x > 0 for x in forced), seed_pair_equal_mixed_pins=0)
        if level > 1:
            assert {i for i, n in enumerate(zero_counts) if n} == {i for i, n in enumerate(seed_base) if n}
            earlier = levels[level - 1][0]
            ragged = rows[:earlier] + rows[earlier:end:2]
            alternate = physical_counts(ragged, seed)
            record.update(ragged_knots=len(ragged), free_distribution_difference=total_variation(free, alternate))
        results.append(record)
    disconnected = None
    if layers >= 2:
        disconnected = rows[:1] + rows[levels[1][0]:levels[2][0]]
        assert distribution(physical_counts(disconnected, seed)) == distribution(seed_base)
    return {"legal_prefixes": verify_growth(rows), "layer_checks": results,
            "disconnected_exhaustion_first_cut_knots": len(disconnected) if disconnected else 0}


def delayed_controls(lengths):
    seed = tuple(range(6))
    rows = chain(seed, (2, 3), 6, max(lengths), 6)
    child = (0, 1, 200, 201, 202, 203)
    result = []
    for depth in lengths:
        before = rows[:depth + 1]
        p = equal(physical_counts(before, (0, 1)))
        after = equal(physical_counts((*before, child), (0, 1)))
        earlier = equal(physical_counts((seed, child, *before[1:-1]), (0, 1)))
        assert after == 9 * p / (8 + p)
        assert after - p >= Fraction(6, 215)
        result.append({"births_before_target_touch": depth, "target_equal_before": p, "target_equal_after": after,
                       "target_equal_if_touched_earlier_at_same_knot_count": earlier,
                       "verified_legal_prefixes": verify_growth((*before, child))})
    return result


def mixed_history(varying):
    base = tuple(range(6))
    arities = (8, 10, 6) if varying else (6, 6, 6)
    rows = [base]
    for pair, arity in zip(((0, 1), (2, 6), (3, 7)), arities):
        start = max(rows[-1]) + 1
        rows.append((*pair, *range(start, start + arity - 2)))
    return tuple(rows)


def multi_maker_controls(pilot):
    result = {}
    for varying in (False, True):
        rows = mixed_history(varying)
        early = tuple(sorted(set(rows[0]) | set(rows[1])))
        direct = literal_assignment_counts(rows[:2], early)
        assert physical_counts(rows[:2], early) == direct
        cases = [(0,), (1,), (0, 1), (0, 1, 2)] if pilot else list(subsets(tuple(range(len(rows)))))[1:]
        stats = deletion_controls(rows, cases)
        final = physical_counts(rows, early)
        result["varying_arities" if varying else "six_names"] = {
            "rows": rows, "legal_prefixes": verify_growth(rows), "deletion": stats,
            "assignment_words_compared_literally": len(direct),
            "earlier_full_assignment_total_variation": total_variation(direct, final)}
    rows, _ = fully_paired(6, 2)
    # Holder 1 has both child knots 4 and 5 present, with its parent omitted.
    result["both_loose_incoming_and_isolated"] = deletion_controls(rows, [(1, 4, 5), (1, 4), (1,)])
    return result


def source_failure_chance(fresh_counts):
    records = []
    for q in fresh_counts:
        row = tuple(range(q + 2))
        fresh = row[2:]
        rows = [row]
        for index, pair in enumerate(paired(fresh)):
            arity = 8 if index % 2 else 6
            start = max(rows[-1]) + 1
            rows.append((*pair, *range(start, start + arity - 2)))
        bound = 3 * Fraction(3, 4)**(q // 2)
        for end in (1, len(rows)):
            for second in (0, 1):
                pins = ((0, 0), (1, second))
                counts = physical_counts(rows[:end], fresh, pins)
                bad = sum(count for mask, count in enumerate(counts)
                          if all(((mask >> j) & 3) in (0, 3) for j in range(0, q, 2)))
                odds = Fraction(bad, sum(counts))
                assert odds <= bound
                if end == 1:
                    want = Fraction(2**(q // 2), 2**(q - 1)) if second else Fraction(1, 2**(q - 1) + 1)
                    assert odds == want
                records.append({"fresh_names": q, "incoming_mixed": bool(second), "knots_in_count": end,
                                "all_child_pairs_equal": odds, "uniform_upper_bound": bound})
    return records


def negative_controls():
    isolated = (tuple(range(6)),)
    isolated_pair = physical_counts(isolated, (0, 1))
    actual = Fraction(powers_of_sign(isolated_pair, 3), sum(isolated_pair))
    assert actual == Fraction(1, 17)
    seed, child = mixed_history(False)[:2]
    selected = (2, 3, 6, 7)
    exposed_by_wrong_deletion = tuple(sorted(set(seed) & set(child)))
    remaining_selected = (2, 3, *exposed_by_wrong_deletion)
    assert len(remaining_selected) == 4 and all(n in seed for n in remaining_selected)
    return {"isolated_pair_moment": actual, "if_denominator_omitted": Fraction(1, 16),
            "wrong_deletion": {"physical_knots": (seed, child), "initial_selected": selected,
                               "selected_outgoing_in_seed_after_deleting_later_knot": sorted(remaining_selected)}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    results = {"contraction": contraction(8 if args.pilot else 24), "multi_maker": multi_maker_controls(args.pilot),
               "paired_at_six": paired_controls(6, 1 if args.pilot else 3),
               "paired_at_eight": paired_controls(8, 1 if args.pilot else 3),
               "pair_chains": {r: verify_chain(r, 3 if args.pilot else 12) for r in (6, 8)},
               "delays": delayed_controls((2,) if args.pilot else (4, 12, 24)),
               "source_failure_chance": source_failure_chance((4,) if args.pilot else (4, 6, 8, 10, 12, 14)),
               "negative_controls": negative_controls()}
    if args.output:
        args.output.write_text(json.dumps(results, indent=2, default=str) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
