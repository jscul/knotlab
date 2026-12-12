#!/usr/bin/env python3
"""Exact short-history census for the frozen missing-word instrument."""

import argparse
from collections import Counter
from dataclasses import dataclass, field
from functools import lru_cache
from itertools import combinations, permutations, product
import json
from pathlib import Path
import time


VARIANTS = {
    "every_four": (4, True, True),
    "some_four": (4, False, True),
    "some_three": (3, False, True),
    "every_four_without_deletion": (4, True, False),
}


def elements(mask):
    """Visit the set-bit indices in increasing order."""
    while mask:
        first = mask & -mask
        yield first.bit_length() - 1
        mask ^= first


@dataclass
class Record:
    size: int
    links: tuple
    arity: int
    slots: tuple = field(init=False)
    available: tuple = field(init=False)
    free_mask: int = field(init=False)
    name_count: int = field(init=False)

    def __post_init__(self):
        slots = [[] for _ in range(self.size)]
        for name, (first, second) in enumerate(self.links):
            slots[first].append(name)
            slots[second].append(name)
        free = []
        name = len(self.links)
        for owner, names in enumerate(slots):
            gaps = self.arity - len(names)
            assert gaps >= 0
            names.extend(range(name, name + gaps))
            free.append(tuple(range(name, name + gaps)))
            name += gaps
        self.slots = tuple(tuple(names) for names in slots)
        self.available = tuple(free)
        self.free_mask = ((1 << name) - 1) ^ ((1 << len(self.links)) - 1)
        self.name_count = name


def connected(size, links):
    components = list(range(size))
    for first, second in links:
        before = components[first]
        after = components[second]
        if before != after:
            components = [after if value == before else value for value in components]
    return len(set(components)) == 1


def complete_readings(record):
    """A reading is (measured name mask, tuple of missing words as masks)."""
    readings = {}
    every_name = (1 << record.name_count) - 1
    for colors in range(0, 1 << record.size, 2):
        hidden = 0
        tree = []
        word = 0
        for index, (first, second) in enumerate(record.links):
            first_color = (colors >> first) & 1
            second_color = (colors >> second) & 1
            if first_color != second_color:
                hidden |= 1 << index
                tree.append((first, second))
            elif first_color:
                word |= 1 << index
        if len(tree) != record.size - 1 or not connected(record.size, tree):
            continue
        for owner in elements(colors):
            word |= sum(1 << name for name in record.available[owner])
        measured = every_name ^ hidden
        readings[measured] = tuple(sorted((word, measured ^ word)))
    return readings


def hidden_component_readings(record):
    """Enumerate every hidden-name set and test each connected component."""
    readings = {}
    every_name = (1 << record.name_count) - 1
    knot_masks = [sum(1 << name for name in names) for names in record.slots]
    for hidden in range(1 << len(record.links)):
        measured = every_name ^ hidden
        if measured.bit_count() < 3:
            continue
        neighbors = [[] for _ in range(record.size)]
        for name in elements(hidden):
            first, second = record.links[name]
            neighbors[first].append(second)
            neighbors[second].append(first)
        pending = (1 << record.size) - 1
        missing = set()
        proper_support = False
        while pending:
            root = next(elements(pending))
            colors = {root: 0}
            todo = [root]
            incidences = 0
            zeros = ones = 0
            while todo:
                owner = todo.pop()
                pending &= ~(1 << owner)
                incidences += len(neighbors[owner])
                if colors[owner]:
                    ones |= knot_masks[owner] & measured
                else:
                    zeros |= knot_masks[owner] & measured
                for other in neighbors[owner]:
                    if other not in colors:
                        colors[other] = 1 - colors[owner]
                        todo.append(other)
            if incidences != 2 * (len(colors) - 1) or zeros & ones:
                continue
            if (zeros | ones) != measured:
                proper_support = True
                break
            missing.update((zeros, ones))
        if missing and not proper_support and len(missing) != 1 << measured.bit_count():
            readings[measured] = tuple(sorted(missing))
    return readings


def literal_readings(record):
    """Build the literal allowed assignment table, then project it directly."""
    assignment_count = 1 << record.name_count
    all_assignments = (1 << assignment_count) - 1
    shifts = [1 << name for name in range(record.name_count)]
    zero = []
    for shift in shifts:
        if shift < 8:
            zero.append(all_assignments // ((1 << shift) + 1))
        else:
            half = shift // 8
            pattern = b"\xff" * half + b"\x00" * half
            zero.append(int.from_bytes(pattern * (assignment_count // (2 * shift)), "little"))
    one = [all_assignments ^ mask for mask in zero]
    clauses = []
    for names in record.slots:
        all_zero = all_one = all_assignments
        for name in names:
            all_zero &= zero[name]
            all_one &= one[name]
        clauses.append(all_assignments ^ (all_zero | all_one))

    def product_except(omitted):
        allowed = all_assignments
        for index, clause in enumerate(clauses):
            if index != omitted:
                allowed &= clause
        return allowed

    def forget(table, name):
        shift = shifts[name]
        return table | ((table & zero[name]) << shift) | ((table & one[name]) >> shift)

    def projection(table, hidden):
        for name in elements(hidden):
            table = forget(table, name)
        return table

    def constrained_projections(hidden, table, first):
        if table == all_assignments:
            return
        yield hidden, table
        for name in range(first, len(record.links)):
            yield from constrained_projections(hidden | (1 << name), forget(table, name), name + 1)

    allowed = product_except(-1)
    omissions = [product_except(owner) for owner in range(record.size)]
    every_name = (1 << record.name_count) - 1
    complete = {}
    all_readings = {}
    for hidden, projected in constrained_projections(0, allowed, 0):
        measured = every_name ^ hidden
        if measured.bit_count() < 3 or not projected:
            continue
        if any(forget(projected, name) != all_assignments for name in elements(measured)):
            continue
        missing_representatives = all_assignments ^ projected
        for name in elements(hidden):
            missing_representatives &= zero[name]
        missing = tuple(elements(missing_representatives))
        all_readings[measured] = missing
        if all(projection(omission, hidden) == all_assignments for omission in omissions):
            complete[measured] = missing
    return complete, all_readings


def choices(record, readings, every):
    """Return legal owner pairs and legal owners for a one-input birth."""
    owners = [owner for owner, names in enumerate(record.available) if names]
    offered = set()
    for first, second in combinations(owners, 2):
        x, y = record.available[first][0], record.available[second][0]
        supports = (all(((word >> x) ^ (word >> y)) & 1 for word in missing)
                    for missing in readings.values())
        if readings and (all(supports) if every else any(supports)):
            offered.add((first, second))
    paired = {owner for pair in offered for owner in pair}
    return offered, set(owners) - paired


def local_choices(record):
    owners = [owner for owner, names in enumerate(record.available) if names]
    adjacent = [set() for _ in range(record.size)]
    for first, second in record.links:
        adjacent[first].add(second)
        adjacent[second].add(first)
    different = set(combinations(owners, 2))
    sharing = {(first, second) for first, second in different if second in adjacent[first]}
    sharing_without_common_third = {(first, second) for first, second in sharing
                                    if not (adjacent[first] & adjacent[second])}
    return {
        "different_owners": different,
        "owners_share_name": sharing,
        "owners_share_name_without_common_third": sharing_without_common_third,
    }


@lru_cache(maxsize=200_000)
def canonical(size, links):
    """Exact canonical relabelling; refinement only prunes impossible permutations."""
    adjacent = [[] for _ in range(size)]
    for first, second in links:
        adjacent[first].append(second)
        adjacent[second].append(first)
    colors = tuple(len(neighbors) for neighbors in adjacent)
    while True:
        signatures = [(colors[owner], tuple(sorted(colors[other] for other in neighbors)))
                      for owner, neighbors in enumerate(adjacent)]
        by_signature = {signature: rank for rank, signature in enumerate(sorted(set(signatures)))}
        refined = tuple(by_signature[signature] for signature in signatures)
        if refined == colors:
            break
        colors = refined
    classes = [[owner for owner, color in enumerate(colors) if color == label]
               for label in sorted(set(colors))]
    best_links = None
    best_order = None
    for parts in product(*(permutations(owners) for owners in classes)):
        order = tuple(owner for part in parts for owner in part)
        new_index = [0] * size
        for index, owner in enumerate(order):
            new_index[owner] = index
        recoded = tuple(sorted(tuple(sorted((new_index[first], new_index[second])))
                               for first, second in links))
        if best_links is None or recoded < best_links:
            best_links, best_order = recoded, order
    return best_links, best_order


def literal_history(path, arity):
    """Use the first still-available name for each owner, with sequential integers."""
    available = [list(range(arity))]
    clauses = [list(range(arity))]
    next_name = arity
    for owners in path:
        inputs = [available[owner].pop(0) for owner in owners]
        fresh = list(range(next_name, next_name + arity - len(inputs)))
        next_name += len(fresh)
        available.append(fresh)
        clauses.append(inputs + fresh)
    return {"birth_owners": path, "physical_knots": clauses, "available_by_owner": available}


@dataclass
class Population:
    paths: int
    witness: tuple
    birth_order: tuple


def run_variant(variant, max_size, literal_size):
    arity, every, deletion = VARIANTS[variant]
    reached = {(): Population(1, (), (0,))}
    entries = []
    examples = {}
    for size in range(1, max_size + 1):
        started = time.monotonic()
        next_reached = {}
        statistics = Counter()
        widths = Counter()
        readings_histogram = Counter()
        for links, histories in sorted(reached.items()):
            record = Record(size, links, arity)
            complete = complete_readings(record)
            all_readings = (hidden_component_readings(record)
                            if (not deletion or size <= literal_size) else None)
            if size <= literal_size:
                literal_complete, literal_all = literal_readings(record)
                assert complete == literal_complete, (variant, links, "complete")
                assert all_readings == literal_all, (variant, links, "all")
                statistics["literal_crosschecks"] += 1
            readings = complete if deletion else all_readings
            offered, one_input = choices(record, readings, every)
            statistics["owner_pair_offers"] += len(offered)
            statistics["one_input_owners"] += len(one_input)
            statistics["two_input_only_states"] += bool(offered and not one_input)
            statistics["one_input_only_states"] += bool(one_input and not offered)
            statistics["terminal_states"] += not offered and not one_input
            statistics["without_readings"] += not readings
            if not deletion:
                end_to_end, unary_end_to_end = choices(record, complete, every)
                statistics["deletion_variant_differences"] += offered != end_to_end or one_input != unary_end_to_end
                statistics["deletion_reading_differences"] += readings != complete
            width_set = tuple(sorted({measured.bit_count() for measured in readings}))
            widths[width_set] += 1
            readings_histogram[len(readings)] += 1
            for label, comparator in local_choices(record).items():
                for direction, differing_pairs in (("extra_word_rule_offers_vs_", offered - comparator),
                                                    ("word_rule_refusals_vs_", comparator - offered)):
                    counter_name = direction + label
                    statistics[counter_name + "_pairs"] += len(differing_pairs)
                    statistics[counter_name + "_states"] += bool(differing_pairs)
                    if differing_pairs and counter_name not in examples:
                        pair = min(differing_pairs)
                        example = literal_history(histories.witness, arity)
                        example["tested_owners"] = sorted(histories.birth_order[owner] for owner in pair)
                        examples[counter_name] = example
            if size == max_size:
                continue
            for move in sorted(offered | {(owner,) for owner in one_input}):
                new_links = links + tuple((owner, size) for owner in move)
                canonical_links, order = canonical(size + 1, new_links)
                if canonical_links in next_reached:
                    next_reached[canonical_links].paths += histories.paths
                else:
                    new_move = tuple(sorted(histories.birth_order[owner] for owner in move))
                    before = histories.birth_order + (size,)
                    next_reached[canonical_links] = Population(
                        histories.paths,
                        histories.witness + (new_move,),
                        tuple(before[owner] for owner in order),
                    )
        entries.append({
            "knots": size,
            "physical_states": len(reached),
            "chronological_histories": sum(histories.paths for histories in reached.values()),
            "readings_per_state": dict(sorted(readings_histogram.items())),
            "width_sets": {",".join(map(str, key)): value for key, value in sorted(widths.items())},
            "statistics": dict(sorted(statistics.items())),
        })
        print(variant, size, len(reached), entries[-1]["chronological_histories"],
              f"{time.monotonic() - started:.3f}s", flush=True)
        reached = next_reached
    return {"levels": entries, "first_local_rule_differences": examples}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-size", type=int, default=8)
    parser.add_argument("--literal-size", type=int, default=5)
    parser.add_argument("--variant", choices=VARIANTS, action="append")
    parser.add_argument("--output", type=Path)
    arguments = parser.parse_args()
    variants = arguments.variant or VARIANTS
    result = {variant: run_variant(variant, arguments.max_size, arguments.literal_size)
              for variant in variants}
    if arguments.output:
        arguments.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
