#!/usr/bin/env python3
"""Exhaust exact pair statistics and compare all matching six-name menus."""

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, permutations, product
import json
from math import factorial, prod
from pathlib import Path
import sys
import time

from physical_stats import brute_moments, constant_expansion, exact_moments, expanded_correlations, incidence


PREVIOUS = Path(__file__).resolve().parents[2] / "LIVE-READING-20261211-001" / "census"
sys.path.insert(0, str(PREVIOUS))
from check import SIX, available, create, full, key, pair_classes, physical, true_rows, verdict


FRESH_BY_PARITY = (tuple(word for word in range(16) if word.bit_count() in (1, 3)),
                   tuple(word for word in range(16) if word.bit_count() == 2))


def edge(first, second):
    return (first, second) if first < second else (second, first)


@dataclass
class HistoryClass:
    rows: tuple
    chronologies: int = 1
    another_chronology: tuple | None = None


@dataclass
class Table:
    history: HistoryClass
    names: tuple
    omitted_words: int
    menu: set
    states: int
    numerators: dict
    hidden_assignments: int
    hidden_profiles: int
    correlations: dict
    twins: tuple
    internal: tuple
    features: tuple


def flip(table, width, name_index):
    one = true_rows(width, name_index)
    shift = 1 << name_index
    return ((table & one) >> shift) | ((table & (full(width) ^ one)) << shift)


def menu_on_words(names, missing):
    once = [flip(missing, len(names), index) for index in range(len(names))]
    return {(names[first], names[second]) for first, second in combinations(range(len(names)), 2)
            if missing & flip(once[first], len(names), second)}


def set_bits(mask, width):
    for i, byte in enumerate(mask.to_bytes(((1 << width) + 7) // 8, "little")):
        while byte:
            bit = byte & -byte
            yield 8 * i + bit.bit_length() - 1
            byte ^= bit


def forget_index(word, bit_index):
    return word & ((1 << bit_index) - 1) | ((word >> (bit_index + 1)) << bit_index)


def child_words(rows, names, absent, pair):
    left, right = sorted(names.index(name) for name in pair)
    width = len(names)
    joint_flip = flip(flip(absent, width, left), width, right)
    both_missing = absent & joint_flip & (full(width) ^ true_rows(width, left))
    survivors = tuple(name for name in names if name not in pair)
    updated = bytearray((1 << (width + 2)) // 8)
    for word in set_bits(both_missing, width):
        rest = forget_index(forget_index(word, right), left)
        actual_parity = word >> right & 1
        for fresh in FRESH_BY_PARITY[actual_parity]:
            new_word = rest | (fresh << len(survivors))
            updated[new_word // 8] |= 1 << (new_word % 8)
    child = create(rows, pair, 6)
    return child, available(child), int.from_bytes(updated, "little")


@lru_cache(maxsize=320)
def successor(rows, names, absent, pair):
    child, child_names, missing = child_words(rows, names, absent, pair)
    assert missing
    return child[-1][2:], menu_on_words(child_names, missing)


def twin_blocks(names, colors):
    pending = set(names)
    blocks = []
    while pending:
        first = min(pending)
        silent = {second for second in pending if second != first and
                  all(colors[edge(first, other)] == colors[edge(second, other)]
                      for other in names if other not in (first, second))}
        member = tuple(sorted(silent | {first}))
        blocks.append(member)
        pending.difference_update(member)
    return tuple(blocks)


def rational(value):
    return value.numerator, value.denominator


def make_table(history):
    rows = history.rows
    names = available(rows)
    possible = physical(rows, names, SIX)
    assert verdict(possible, names)["offer"]
    omitted_words = full(len(names)) ^ possible
    states, numerators, examined, profiles = exact_moments(rows)
    colors = expanded_correlations(rows, states, numerators)
    blocks = twin_blocks(names, colors)
    internal = tuple(rational(colors[block[:2]]) if len(block) > 1 else (0, 0) for block in blocks)
    features = tuple((len(block), internal[index],
                      tuple(sorted((rational(colors[edge(block[0], other[0])]), len(other), internal[j])
                                   for j, other in enumerate(blocks) if j != index)))
                     for index, block in enumerate(blocks))
    return Table(history, names, omitted_words, menu_on_words(names, omitted_words), states, numerators, examined,
                 profiles, colors, blocks, internal, features)


def maps(first, second):
    for order in permutations(range(len(second.twins))):
        if tuple(second.features[index] for index in order) != first.features:
            continue
        if all(first.correlations[edge(first.twins[i][0], first.twins[j][0])]
               == second.correlations[edge(second.twins[order[i]][0], second.twins[order[j]][0])]
               for i, j in combinations(range(len(order)), 2)):
            yield order


def named_groups(table, pair=(), fresh=()):
    groups = tuple(tuple(name for name in block if name not in pair) for block in table.twins)
    return (*groups, fresh) if fresh else groups


def grouped_menu(menu, groups):
    result = defaultdict(dict)
    for i, first in enumerate(groups):
        for j in range(i, len(groups)):
            second = groups[j]
            possible = combinations(first, 2) if i == j else product(first, second)
            for left, right in possible:
                pair = edge(left, right)
                present = pair in menu
                result[i, j].setdefault(present, pair)
                if len(result[i, j]) == 2:
                    break
    return result


def difference(first, first_groups, second, second_groups):
    corresponding = grouped_menu(second, second_groups)
    for types, options in grouped_menu(first, first_groups).items():
        for present, pair in options.items():
            if (not present) in corresponding[types]:
                return present, pair, corresponding[types][not present]
    return None


def fill_map(first, second, anchors=None):
    matched = dict(anchors or {})
    for source, destination in zip(first, second, strict=True):
        assert len(source) == len(destination)
        assigned = {matched[name] for name in source if name in matched}
        assert assigned <= set(destination)
        unplaced = [name for name in source if name not in matched]
        remaining = [name for name in destination if name not in assigned]
        matched.update(zip(unplaced, remaining, strict=True))
    return matched


def place_pair(first_groups, pair, second_groups, next_pair):
    paired = {}
    for source, destination in zip(first_groups, second_groups, strict=True):
        first = sorted(set(source) & set(pair))
        second = sorted(set(destination) & set(next_pair))
        paired.update(zip(first, second, strict=True))
    return paired


def extends_physically(first, second, permutation):
    first_private, first_hidden = incidence(first.history.rows)
    second_private, second_hidden = incidence(second.history.rows)
    by_name = {name: holder for holder, names in enumerate(second_private) for name in names}
    fixed = {}
    for holder, names in enumerate(first_private):
        targets = {by_name[permutation[name]] for name in names}
        if len(targets) > 1:
            return False
        if targets:
            fixed[holder] = next(iter(targets))
    if len(fixed) != len(set(fixed.values())):
        return False
    in_order = sorted(set(range(len(first_private))) - fixed.keys())
    out_of_order = sorted(set(range(len(second_private))) - set(fixed.values()))
    for placements in permutations(out_of_order):
        substitution = dict(fixed) | dict(zip(in_order, placements, strict=True))
        if sorted((edge(substitution[left], substitution[right]), count) for (left, right), count in first_hidden) == list(second_hidden):
            return True
    return False


def twin_generators(table):
    for block in table.twins:
        for first, second in zip(block, block[1:]):
            swap = dict(zip(table.names, table.names, strict=True))
            swap.update({first: second, second: first})
            yield swap


def maker_choices(table, blocks):
    by_name = {name: i for i, members in enumerate(blocks) for name in members}
    result = defaultdict(list)
    for pair, count, _ in pair_classes(table.history.rows):
        pair = tuple(sorted(pair))
        if pair in table.menu:
            family = tuple(sorted(by_name[name] for name in pair))
            result[family].append((pair, count))
    assert sum(count for members in result.values() for _, count in members) == len(table.menu)
    return result


def serialize(table):
    return {"physical_knots": table.history.rows, "chronologies": table.history.chronologies,
            "alternate_chronology": table.history.another_chronology,
            "available_names": table.names, "offered_pairs": len(table.menu), "total_complete_assignments": table.states,
            "hidden_assignments": table.hidden_assignments, "hidden_count_profiles": table.hidden_profiles,
            "holder_pair_signed_sums": [(x, y, count) for (x, y), count in sorted(table.numerators.items())],
            "twin_blocks_of_exact_table": table.twins}


def named_collision(a, b, mapping):
    return {"first": serialize(a), "second": serialize(b), "old_name_map": sorted(mapping.items()),
            "first_current_menu": sorted(a.menu), "second_current_menu": sorted(b.menu),
            "exact_correlations_in_first_labels": [(x, y, rational(c)) for (x, y), c in sorted(a.correlations.items())]}


def compare_tables(tables):
    bins = defaultdict(list)
    for table in tables:
        bins[tuple(sorted(table.features))].append(table)
    stats = Counter({field: 0 for field in ("distinct_record_pairs_requiring_exact_matching",
                                           "distinct_physical_records_with_identical_statistics",
                                           "records_with_block_permuting_statistical_symmetries",
                                           "quotient_maps_with_a_nonphysical_lift",
                                           "quotient_maps_permitting_a_current_menu_mismatch",
                                           "common_moves_permitting_a_successor_mismatch")})
    stats["necessary_invariant_classes"] = len(bins)
    stats["classes_with_more_than_one_record_before_exact_matching"] = sum(len(group) > 1 for group in bins.values())
    first = {}
    physical_twins = {}
    for same_fingerprint in bins.values():
        for source in same_fingerprint:
            gen = list(twin_generators(source))
            fails = next((generator for generator in gen if not extends_physically(source, source, generator)), None)
            stats["inside_twin_transposition_generators"] += len(gen)
            physical_twins[source.history.rows] = fails is None
            if fails and "self_table_map_not_physical" not in first:
                first["self_table_map_not_physical"] = named_collision(source, source, fails)
        for index, source in enumerate(same_fingerprint):
            for target in same_fingerprint[index:]:
                is_self = source is target
                if not is_self:
                    stats["distinct_record_pairs_requiring_exact_matching"] += 1
                exact_maps = tuple(maps(source, target))
                if not exact_maps:
                    continue
                stats["matching_record_pairs_including_self"] += 1
                if not is_self:
                    stats["distinct_physical_records_with_identical_statistics"] += 1
                    if "distinct_matched_tables" not in first:
                        perm = fill_map(source.twins, tuple(target.twins[j] for j in exact_maps[0]))
                        first["distinct_matched_tables"] = named_collision(source, target, perm)
                if is_self and len(exact_maps) > 1:
                    stats["records_with_block_permuting_statistical_symmetries"] += 1
                for mapping in exact_maps:
                    other_blocks = tuple(target.twins[j] for j in mapping)
                    stats["exact_twin_quotient_maps"] += 1
                    stats["covered_visible_bijections"] += prod(factorial(len(block)) for block in other_blocks)
                    source_groups = named_groups(source)
                    witness = difference(source.menu, source_groups, target.menu, other_blocks)
                    if witness:
                        stats["quotient_maps_permitting_a_current_menu_mismatch"] += 1
                        if "first_current_menu_collision" not in first:
                            offered, pair, other_pair = witness
                            anchors = place_pair(source_groups, pair, other_blocks, other_pair)
                            collision = named_collision(source, target, fill_map(source_groups, other_blocks, anchors))
                            collision.update(first_pair=pair, second_pair=other_pair, first_pair_offered=offered)
                            first["first_current_menu_collision"] = collision
                    proposal = fill_map(source_groups, other_blocks)
                    if extends_physically(source, target, proposal) and all(physical_twins[x.history.rows] for x in (source, target)):
                        stats["quotient_maps_with_all_lifts_physical"] += 1
                    else:
                        stats["quotient_maps_with_a_nonphysical_lift"] += 1
                        if "self_table_map_not_physical" not in first and is_self and not extends_physically(source, target, proposal):
                            first["self_table_map_not_physical"] = named_collision(source, target, proposal)

                    old_move_types = maker_choices(source, source_groups)
                    new_move_types = maker_choices(target, other_blocks)
                    for kind, source_moves in old_move_types.items():
                        for (pair, number), (other_pair, other_number) in product(source_moves, new_move_types.get(kind, ())):
                            stats["maker_representative_common_move_checks"] += 1
                            consumed = Counter(kind)
                            distinct_lifts = prod(factorial(len(block) - consumed[i]) * factorial(consumed[i])
                                                  for i, block in enumerate(source_groups))
                            stats["covered_bijection_and_common_write_choices"] += distinct_lifts * number * other_number
                            fresh_a, future_a = successor(source.history.rows, source.names, source.omitted_words, pair)
                            fresh_b, future_b = successor(target.history.rows, target.names, target.omitted_words, other_pair)
                            next_first = named_groups(source, pair, fresh_a)
                            second_left = tuple(tuple(name for name in block if name not in other_pair) for block in other_blocks)
                            next_second = (*second_left, fresh_b)
                            failure = difference(future_a, next_first, future_b, next_second)
                            if failure:
                                stats["common_moves_permitting_a_successor_mismatch"] += 1
                                if "first_successor_menu_collision" not in first:
                                    offered, next_pair, next_other = failure
                                    moved = place_pair(source_groups, pair, other_blocks, other_pair)
                                    remaining = fill_map(next_first, next_second, place_pair(next_first, next_pair, next_second, next_other))
                                    old_map = moved | {name: partner for name, partner in remaining.items() if name in source.names}
                                    collision = named_collision(source, target, old_map)
                                    collision.update(first_new_knot=(*pair, *fresh_a), second_new_knot=(*other_pair, *fresh_b),
                                                     first_successor_menu=sorted(future_a), second_successor_menu=sorted(future_b),
                                                     successor_pair=next_pair, mapped_successor_pair=next_other,
                                                     first_successor_pair_offered=offered)
                                    first["first_successor_menu_collision"] = collision
    stats["exact_table_classes"] = len(tables) - stats["distinct_physical_records_with_identical_statistics"]
    # A class with more than two records needs its actual transitive closure, not pair subtraction.
    if stats["distinct_physical_records_with_identical_statistics"]:
        merged = 0
        for group in bins.values():
            reps = []
            for table in group:
                if not any(next(maps(leader, table), None) is not None for leader in reps):
                    reps.append(table)
            merged += len(reps)
        stats["exact_table_classes"] = merged
    return dict(stats), first


def audit(max_size, depth_literal):
    root = (tuple(range(6)),)
    stage = {(): HistoryClass(root)}
    levels = []
    evidence = {}
    extrema = defaultdict(dict)
    negative_example = None
    max_denominator = 0
    for size in range(1, max_size + 1):
        started = time.monotonic()
        tables = [make_table(state) for state in stage.values()]
        counts, witnesses = compare_tables(tables)
        for label, witness in witnesses.items():
            evidence.setdefault(label, witness)
        coverage = Counter({name: 0 for name in ("at_least_two_per_holder", "at_least_two_per_holder_chronologies",
                                               "below_two_per_holder", "below_two_per_holder_chronologies")})
        reached = {}
        for table in tables:
            rows = table.history.rows
            private, links = incidence(rows)
            max_denominator = max(max_denominator, table.states)
            statistics_class = "at_least_two_per_holder" if all(len(names) >= 2 for names in private) else "below_two_per_holder"
            coverage[statistics_class] += 1
            coverage[statistics_class + "_chronologies"] += table.history.chronologies
            coverage["records_with_unobserved_holder"] += any(not names for names in private)
            coverage["records_with_one_visible_while_none_are_unobserved"] += all(private) and any(len(names) == 1 for names in private)
            coverage["records_with_statistical_twins_across_holders"] += any(
                sum(bool(set(block).intersection(names)) for names in private) > 1 for block in table.twins)
            coverage["literal_moments_hidden_assignments"] += table.hidden_assignments
            if statistics_class == "at_least_two_per_holder":
                counted, numerators, negative = constant_expansion(rows)
                assert (counted, numerators) == (table.states, table.numerators)
                coverage["independent_constant_expansions"] += 1
                if any(negative.values()):
                    coverage["records_with_negative_odd_holder_contribution"] += 1
                    if negative_example is None:
                        negative_example = {"record": serialize(table), "negative_signed_sums": negative}
            elif all(private) and "dropping_visibility_needs_new_terms" not in evidence:
                counted, truncated, _ = constant_expansion(rows, omit_single_visible_terms=True)
                assert counted == table.states
                first = next((holders for holders in table.numerators if table.numerators[holders] != truncated[holders]), None)
                if first is not None:
                    evidence["dropping_visibility_needs_new_terms"] = {"record": serialize(table), "holders": first,
                        "actual_signed_sum": table.numerators[first], "two_visible_formula_signed_sum": truncated[first]}
            if size <= depth_literal:
                counted, numerators, visible, other, scanned = brute_moments(rows)
                assert (counted, numerators) == (table.states, table.numerators)
                coverage["literal_full_assignments_checked"] += scanned
                if any(Fraction(numerators[owners], counted) != value for owners, value in other.items()):
                    evidence.setdefault("uniform_visible_words_changes_statistics", {"record": serialize(table),
                        "distinct_allowed_visible_words": visible,
                        "uniform_visible_statistics": [(x, y, rational(c)) for (x, y), c in sorted(other.items())]})
            for (left, right), value in table.numerators.items():
                kind = "same_holder" if left == right else f"share_{dict(links).get((left, right), 0)}"
                weight = Fraction(value, table.states)
                restricted = extrema[statistics_class].setdefault(kind, {})
                for which, sign in (("min", -1), ("max", 1)):
                    if which not in restricted or sign * weight > sign * restricted[which][0]:
                        restricted[which] = weight, {"knots": rows, "holders": (left, right),
                                                     "signed_sum": value, "total": table.states}

            for pair, _, _ in pair_classes(rows):
                pair = tuple(sorted(pair))
                if size <= depth_literal or (size < max_size and pair in table.menu):
                    child, after, successor_absent = child_words(rows, table.names, table.omitted_words, pair)
                    assert bool(successor_absent) == (pair in table.menu)
                    if size <= depth_literal:
                        literal_absent = full(len(after)) ^ physical(child, after, SIX)
                        assert literal_absent == successor_absent
                        coverage["literal_successor_truth_table_controls"] += 1
                    if size < max_size and successor_absent:
                        child_key = key(child)
                        if child_key not in reached:
                            reached[child_key] = HistoryClass(child, table.history.chronologies)
                        else:
                            reached[child_key].chronologies += table.history.chronologies
                            if reached[child_key].another_chronology is None and child != reached[child_key].rows:
                                reached[child_key].another_chronology = child
        levels.append({"knots": size, "chronological_histories_within_holder_renaming_removed": sum(t.history.chronologies for t in tables),
                       "physical_records_up_to_isomorphism": len(tables), "coverage": dict(coverage),
                       "comparison": counts, "records": [serialize(t) for t in tables]})
        stage = reached
        print(size, len(tables), levels[-1]["chronological_histories_within_holder_renaming_removed"],
              counts["exact_table_classes"], f"{time.monotonic() - started:.3f}s", flush=True)
    split_threshold = {"share_0": (None, Fraction(1, 512)), "share_1": (Fraction(1, 512), Fraction(1, 192)),
                       "share_2": (Fraction(1, 192), Fraction(1, 32)), "same_holder": (Fraction(1, 32), None)}
    minimum_margin = Fraction(1)
    for relation in extrema.values():
        for kind, edges in relation.items():
            if kind not in split_threshold:
                continue
            low, high = split_threshold[kind]
            if low is not None:
                minimum_margin = min(minimum_margin, edges["min"][0] - low)
            if high is not None:
                minimum_margin = min(minimum_margin, high - edges["max"][0])
    assert minimum_margin > Fraction(1, 1600)
    extrema = {family: {kind: {which: (rational(value), detail) for which, (value, detail) in choices.items()}
                        for kind, choices in shapes.items()} for family, shapes in extrema.items()}
    return {"levels": levels, "first_witnesses": evidence, "negative_part_of_expansion": negative_example,
            "exact_correlation_ranges": extrema, "tested_link_class_cutoffs": ["1/512", "1/192", "1/32"],
            "smallest_cutoff_margin_in_census": rational(minimum_margin),
            "max_complete_assignments_used_as_denominator_bound": max_denominator}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-size", type=int, choices=range(1, 7), default=6)
    parser.add_argument("--literal-size", type=int, choices=range(1, 5), default=3)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = audit(args.max_size, args.literal_size)
    if args.output:
        args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
