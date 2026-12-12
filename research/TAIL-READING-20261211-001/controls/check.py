#!/usr/bin/env python3
"""Exact conditional distributions for two letter weightings on fixed histories."""

import argparse
from fractions import Fraction
from itertools import product
import json
from math import prod
from pathlib import Path
import sys

from coupling import fresh_words, verify


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "LIMIT-WEIGHT-20261211-001" / "controls"))
from counts import factors_product, physical_counts

sys.path.insert(0, str(RESEARCH / "LIVE-READING-20261211-001" / "replay"))
from diagram import Diagram


def bit(word, index):
    return (word >> index) & 1


def branch_letters(word, names):
    return sum(bit(word, name) << i for i, name in enumerate(names))


def total_variation(a, b):
    n, m = sum(a), sum(b)
    return Fraction(sum(abs(x * m - y * n) for x, y in zip(a, b)), 2 * n * m)


def coarsen(counts, label, levels):
    result = [0] * levels
    for word, mass in enumerate(counts):
        result[label(word)] += mass
    return tuple(result)


def compare(a, b, width):
    return {"whole_observation": total_variation(a, b),
            "parity_of_whole_observation": total_variation(coarsen(a, lambda w: w.bit_count() % 2, 2),
                                                           coarsen(b, lambda w: w.bit_count() % 2, 2)),
            "best_single_letter": max(total_variation(coarsen(a, lambda w: bit(w, i), 2),
                                                      coarsen(b, lambda w: bit(w, i), 2)) for i in range(width))}


def direct_history(rows, seed, observed):
    """Literally visit all chronological completions of these seed letters."""
    physical = [0] * (1 << len(observed))
    sequential = physical.copy()

    def extend(at, assignment, sequence_mass):
        if at == len(rows):
            word = branch_letters(assignment, observed)
            physical[word] += 1
            sequential[word] += sequence_mass
            return
        first, second, start, *others = rows[at]
        q = 1 + len(others)
        assert tuple(range(start + 1, start + q)) == tuple(others)
        pair = bit(assignment, first) + 2 * bit(assignment, second)
        allowed = fresh_words(q, pair)
        h = 1 << (q - 1)
        scaled_weight = (h * (h + 1)) // len(allowed)
        for out in allowed:
            extend(at + 1, assignment | (out << start), sequence_mass * scaled_weight)

    extend(1, seed, 1)
    common_denominator = prod((1 << (len(row) - 3)) * ((1 << (len(row) - 3)) + 1) for row in rows[1:])
    assert sum(sequential) == common_denominator
    return tuple(physical), tuple(sequential)


def check_legality(rows):
    diagram = Diagram()
    seen, used = set(), set()
    allowed = 1
    for i, row in enumerate(rows):
        old = set(row[:2]) if i else set()
        fresh = set(row) - old
        assert old <= seen and not fresh & used
        allowed = diagram.both(allowed, diagram.weight(row, (0, *range(1, len(row), 2), len(row))))
        for n in old:
            allowed = diagram.hide(allowed, n)
        seen.difference_update(old)
        seen.update(fresh)
        used.update(fresh)
        assert allowed not in (0, 1)
        assert diagram.both(diagram.negate(allowed), diagram.parity(seen, (i + 1) % 2)) == 0


def cross_history(arity, births):
    rows = [tuple(range(arity))]
    for pair in ((0, 1), (2, arity), (3, arity + 1), (arity + (arity - 2), arity + (arity - 2) + 1))[:births]:
        start = max(rows[-1]) + 1
        rows.append((*pair, *range(start, start + arity - 2)))
    return tuple(rows)


def cross_controls(arity, births):
    rows = cross_history(arity, births)
    check_legality(rows)
    observations = tuple(name for row in rows[2:] for name in row[2:])
    seeds = (0, 1 << 2, (1 << arity) - 1)
    results, direct = {}, {}
    for seed in seeds:
        actual = direct_history(rows, seed, observations)
        pins = {name: bit(seed, name) for name in rows[0]}
        assert actual[0] == physical_counts(rows, observations, pins)
        direct[seed] = actual
    for label, seed in (("one_earlier_letter_changes", seeds[1]), ("all_earlier_letters_complemented", seeds[2])):
        results[label] = {name: compare(direct[0][i], direct[seed][i], len(observations))
                          for i, name in enumerate(("complete_counts", "successive_uniform"))}
    complete_seed = physical_counts(rows, rows[0])
    successive_seed = physical_counts(rows[:1], rows[0])
    assert all(bool(a) == bool(b) for a, b in zip(complete_seed, successive_seed))
    return {"rows": rows, "observed_names": observations, "comparisons": results,
            "completion_totals_by_seed": [sum(direct[s][0]) for s in seeds],
            "unconditioned_seed_protocol_difference": total_variation(complete_seed, successive_seed),
            "one_seed_protocol_difference": total_variation(direct[0][0], direct[0][1])}


def untouched_birth():
    rows = cross_history(6, 2)
    boundary = rows[1][2:]
    later_chain = [*rows, (3, 4, 14, 15, 16, 17), (14, 15, 18, 19, 20, 21)]
    check_legality(later_chain)
    controls = []
    for roster in (rows, later_chain):
        x, y = (direct_history(roster, seed, boundary) for seed in (0, 4))
        eq_probabilities = [Fraction(sum(table[::2]), sum(table)) for table in (x[0], y[0], x[1], y[1])]
        assert eq_probabilities == [Fraction(45, 77), Fraction(10, 19), Fraction(5, 9), Fraction(5, 9)]
        assert total_variation(x[0], y[0]) == Fraction(85, 1463)
        assert total_variation(x[1], y[1]) == 0
        controls.append({"rows": roster, "complete_count_first_name_zero": eq_probabilities[:2],
                         "successive_uniform_first_name_zero": eq_probabilities[2:],
                         "complete_count_variation": total_variation(x[0], y[0]),
                         "successive_uniform_variation": total_variation(x[1], y[1])})
    return controls


def weighted_counts(rows, observed, pins):
    """Eliminate physical names with a local integer weight for the successive law."""
    factors = []
    for row in rows:
        scope = tuple(name for name in row if name not in pins)
        positions = {name: i for i, name in enumerate(scope)}
        h = 1 << (len(row) - 3)
        table = []
        for word in range(1 << len(scope)):
            full = sum((pins[name] if name in pins else bit(word, positions[name])) << i for i, name in enumerate(row))
            first_pair = full & 3
            permitted = fresh_words(len(row) - 2, first_pair)
            table.append((h + 1 if first_pair in (1, 2) else h) if full >> 2 in permitted else 0)
        factors.append((scope, tuple(table)))
    hidden = {name for scope, _ in factors for name in scope} - set(observed)
    while hidden:
        neighborhoods = {n: set().union(*(scope for scope, _ in factors if n in scope)) for n in hidden}
        name = min(hidden, key=lambda n: (len(neighborhoods[n]), n))
        scope = tuple(sorted(neighborhoods[name] - {name}))
        chosen = [f for f in factors if name in f[0]]
        factors = [f for f in factors if name not in f[0]]
        values = factors_product(chosen, (*scope, name))
        half = 1 << len(scope)
        factors.append((scope, tuple(a + b for a, b in zip(values[:half], values[half:]))))
        hidden.remove(name)
    return factors_product(factors, observed)


def part(shape):
    rows, children = [], {}
    next_pair = 2

    def create(entering, branches):
        nonlocal next_pair
        if branches is None:
            return
        names = tuple(range(next_pair, next_pair + len(branches) * 2))
        pairs = tuple(zip(names[::2], names[1::2]))
        next_pair += len(names)
        rows.append((*entering, *names))
        children[entering] = pairs
        for p, child in zip(pairs, branches):
            create(p, child)

    create((0, 1), shape)
    return tuple(rows), children


def level(children, root, depth):
    if not depth:
        return root
    return tuple(name for child in children.get(root, ()) for name in level(children, child, depth - 1))


def moments(tables):
    totals = tuple(sum(table) for table in tables)
    mass = sum(totals)
    mean_signed = totals[0] + totals[3] - totals[1] - totals[2]
    absolute, centered, oriented = 0, 0, 0
    for f00, f01, f10, f11 in zip(*tables):
        signed = f00 + f11 - f01 - f10
        absolute += abs(signed)
        centered += abs(signed * mass - mean_signed * (f00 + f01 + f10 + f11))
        oriented += abs(f00 - f11)
    return {"free_input_equal_to_mixed_ratio": Fraction(totals[0], totals[1]),
            "mean_absolute_parity_bias": Fraction(absolute, mass),
            "centered_parity_error": Fraction(centered, mass**2),
            "mean_absolute_orientation_bias": Fraction(oriented, mass)}


def summarize(tables, width):
    equal = compare(tables[0], tables[3], width)
    even_vs_odd = total_variation(tuple(x + y for x, y in zip(tables[0], tables[3])), tables[1])
    all_mixed = [w for w in range(1 << width) if all(((w >> j) & 3) in (1, 2) for j in range(0, width, 2))]
    force_mixed = [Fraction(sum(t[w] for w in all_mixed), sum(t)) for t in tables]
    return {"orientation_comparison": equal, "equal_mixture_vs_mixed": even_vs_odd,
            "max_conditional_variation": max(total_variation(a, b) for a in tables for b in tables),
            "all_observed_pairs_mixed_given_each_input": force_mixed}


def verify_paired_formula(rows, children, depth, complete):
    root = (0, 1)
    root_row = rows[0]
    pieces = []
    for pair in children[root]:
        subgroup = {pair}
        for parent in children:
            if parent in subgroup:
                subgroup.update(children[parent])
        piece_rows = tuple(row for row in rows[1:] if row[:2] in subgroup)
        visible = level(children, pair, depth - 1)
        if pair in tuple(zip(visible[::2], visible[1::2])):
            mass = physical_counts(piece_rows, pair) if piece_rows else (1, 1, 1, 1)
            table = tuple(tuple(mass[w] if v == w else 0 for v in range(4)) for w in range(4))
        elif not piece_rows:
            assert not visible
            table = ((1, 1, 1, 1),)
        else:
            table = tuple(zip(*(physical_counts(piece_rows, visible, {pair[0]: j & 1, pair[1]: j >> 1}) for j in range(4))))
        pieces.append(table)
    support = 0
    for reverse_words in product(*reversed(pieces)):
        words = tuple(reversed(reverse_words))
        n = prod(sum(word) for word in words)
        parity = prod(word[0] + word[3] - word[1] - word[2] for word in words)
        c0, c3 = prod(word[0] for word in words), prod(word[3] for word in words)
        even, odd = (n + parity) // 2, (n - parity) // 2
        assert (odd + c0, even, even, odd + c3) == tuple(array[support] for array in complete)
        support += 1
    assert support == len(complete[0]) and len(root_row) == 2 + 2 * len(pieces)
    return support


def paired_controls(shape, depths):
    rows, children = part(shape)
    controls = []
    for depth in depths:
        observed = level(children, (0, 1), depth)
        assert observed
        pins = [{0: j & 1, 1: j >> 1} for j in range(4)]
        complete = tuple(physical_counts(rows, observed, p) for p in pins)
        sequential = tuple(weighted_counts(rows, observed, p) for p in pins)
        assert len(set(sum(array) for array in sequential)) == 1
        assert complete[1] == complete[2] and sequential[1] == sequential[2]
        checked = verify_paired_formula(rows, children, depth, complete)
        controls.append({"observed_depth": depth, "observed_names": observed, "message_rows_checked": checked,
                         "complete_counts": {**summarize(complete, len(observed)), **moments(complete),
                                             "full_physical_assignments_by_entering_word": tuple(sum(t) for t in complete)},
                         "successive_uniform": {**summarize(sequential, len(observed)),
                                                "common_integer_probability_denominator": sum(sequential[0])},
                         "one_input_protocol_difference": total_variation(complete[0], sequential[0])})
    return {"conditional_part_knots": rows, "observations": controls}


def additional_descendants(shape):
    rows, children = part(shape)
    frontier = level(children, (0, 1), 1)
    full = tuple(sorted({n for row in rows for n in row} - {0, 1}))
    assert set(frontier) <= set(full)
    checks = {}
    for label, counter in (("complete_counts", physical_counts), ("successive_uniform", weighted_counts)):
        pins = [{0: j & 1, 1: j >> 1} for j in range(4)]
        small = tuple(counter(rows, frontier, p) for p in pins)
        large = tuple(counter(rows, full, p) for p in pins)
        before = tuple(total_variation(x, y) for x in small for y in small)
        after = tuple(total_variation(x, y) for x in large for y in large)
        assert before == after
        checks[label] = {"comparisons": len(before), "max_conditional_variation": max(before)}
    return {"first_frontier_names": frontier, "all_names_at_or_beyond_frontier": full, "checks": checks}


def weighted_local_obstruction():
    weights = tuple(7**word.bit_count() * 3**(4 - word.bit_count()) for word in range(16))
    even = sum(weights[word] for word in fresh_words(4, 1))
    with_constant = sum(weights[word] for word in fresh_words(4, 0))
    assert (even, with_constant) == (5128, 4953)
    for mask in range(1, 16):
        for fixed in range(16):
            remaining = [word for word in range(16) if word & ~mask == fixed & ~mask]
            contrast = abs(Fraction(sum((-1)**((word & mask).bit_count() % 2) * weights[word] for word in remaining),
                                    sum(weights[word] for word in remaining)))
            assert contrast == Fraction(2, 5)**mask.bit_count()
    return {"weights": "abstract product with probability 7/10 of one per letter",
            "constant_under_equal_input": Fraction(weights[0], with_constant),
            "constant_under_mixed_input": Fraction(weights[0], even),
            "strictly_excess_constant_mass": Fraction(weights[0], with_constant) - Fraction(weights[0], even)}


def regular(levels):
    shape = None
    for _ in range(levels):
        shape = (shape, shape)
    return shape


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    leaf = (None, None)
    asymmetric = (leaf, (None, None, None))
    small = {"matching": [verify(q) for q in ((4,) if args.pilot else (4, 6, 8, 10))],
             "cross_e6": cross_controls(6, 2 if args.pilot else 4),
             "untouched_birth": untouched_birth(),
             "abstract_weighted_local_obstruction": weighted_local_obstruction(),
             "asymmetric_6_6_8": paired_controls(asymmetric, (1,) if args.pilot else (1, 2))}
    if not args.pilot:
        small.update(cross_e8=cross_controls(8, 3), paired_with_terminal=paired_controls((leaf, None), (1, 2)),
                     paired_regular=paired_controls(regular(3), (1, 2, 3)),
                     paired_e8_root=paired_controls((leaf, (None, None, None), None), (1, 2)),
                     paired_frontier_and_descendants=additional_descendants(asymmetric))
    if args.output:
        args.output.write_text(json.dumps(small, indent=2, default=str) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
