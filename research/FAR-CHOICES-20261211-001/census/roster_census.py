#!/usr/bin/env python3
"""Exhaust short records in the four-name rule with unrestricted unary births."""

import argparse
from collections import Counter, deque
import json
from pathlib import Path
import sys
import time


PREVIOUS_CENSUS = Path(__file__).resolve().parents[2] / "WORD-GROWTH-20261211-001" / "census"
sys.path.insert(0, str(PREVIOUS_CENSUS))

from census import (Population, Record, canonical, complete_readings, hidden_component_readings,
                    literal_history, literal_readings)


def neighbors(size, links):
    adjacent = [[] for _ in range(size)]
    for first, second in links:
        adjacent[first].append(second)
        adjacent[second].append(first)
    return adjacent


def step_counts(adjacent, root):
    result = {root: 0}
    queue = deque([root])
    while queue:
        owner = queue.popleft()
        for other in adjacent[owner]:
            if other not in result:
                result[other] = result[owner] + 1
                queue.append(other)
    return result


def separating_links(size, links):
    separated = []
    for index, (first, second) in enumerate(links):
        remaining = neighbors(size, links[:index] + links[index + 1:])
        if second not in step_counts(remaining, first):
            separated.append(index)
    return tuple(separated)


def physical_roster(record, readings):
    """Test the actual names, including same-owner pairs, by the missing-word rule."""
    available = sorted(name for names in record.available for name in names)
    words = [word for missing in readings.values() for word in missing]
    return {(name,) for name in available} | {
        (x, y) for index, x in enumerate(available) for y in available[index + 1:]
        if words and all(((word >> x) ^ (word >> y)) & 1 for word in words)
    }


def separating_roster(record):
    joins = tuple(record.links[index] for index in separating_links(record.size, record.links))
    separated = neighbors(record.size, joins)
    result = {(name,) for names in record.available for name in names}
    for first, names in enumerate(record.available):
        for second, steps in step_counts(separated, first).items():
            if first < second and steps % 2:
                result.update(tuple(sorted((x, y))) for x in names for y in record.available[second])
    return result


def owner_moves(record, roster):
    owners = {name: owner for owner, names in enumerate(record.available) for name in names}
    return {tuple(sorted(owners[name] for name in choice)) for choice in roster}


def census(max_size, literal_size):
    reached = {(): Population(1, (), (0,))}
    levels = []
    first = {}
    for size in range(1, max_size + 1):
        start = time.monotonic()
        stats = Counter()
        widths = Counter()
        readings_histogram = Counter()
        choice_histogram = Counter()
        next_reached = {}
        for links, paths in sorted(reached.items()):
            record = Record(size, links, 4)
            complete = complete_readings(record)
            omission_free = hidden_component_readings(record)
            physical = physical_roster(record, complete)
            without = physical_roster(record, omission_free)
            simpler = separating_roster(record)
            assert complete, (size, links, "no complete reading")
            assert physical == simpler, (size, links, "separating test differs", physical ^ simpler)
            assert physical == without, (size, links, "omission-free roster differs", physical ^ without)
            assert complete == omission_free, (size, links, "omission-free readings differ")
            if size <= literal_size:
                literal_complete, literal_all = literal_readings(record)
                assert complete == literal_complete, (size, links, "literal complete")
                assert omission_free == literal_all, (size, links, "literal omission-free")
                stats["literal_checks"] += 1

            moves = owner_moves(record, physical)
            stats["physical_unary_choices"] += sum(len(move) == 1 for move in physical)
            stats["physical_pair_choices"] += sum(len(move) == 2 for move in physical)
            stats["unary_only_records"] += all(len(move) == 1 for move in moves)
            widths[tuple(sorted({measured.bit_count() for measured in complete}))] += 1
            readings_histogram[len(complete)] += 1
            choice_histogram[len(physical)] += 1

            ordinary = neighbors(size, links)
            for owner, names in enumerate(record.available):
                if not names:
                    continue
                ordinary_steps = step_counts(ordinary, owner)
                for other in range(owner + 1, size):
                    if not record.available[other] or ordinary_steps[other] <= 1:
                        continue
                    pair = (owner, other)
                    label = None
                    if pair in moves:
                        label = "first_accepted_nonadjacent_pair"
                    elif ordinary_steps[other] % 2:
                        label = "first_refused_pair_at_odd_step_separation"
                    if label and label not in first:
                        first[label] = literal_history(paths.witness, 4)
                        first[label]["pair_owners"] = sorted(paths.birth_order[i] for i in pair)
                        first[label]["ordinary_steps"] = ordinary_steps[other]

            if size == max_size:
                continue
            for move in sorted(moves):
                child_links = links + tuple((owner, size) for owner in move)
                recoded, order = canonical(size + 1, child_links)
                if recoded in next_reached:
                    next_reached[recoded].paths += paths.paths
                else:
                    before = paths.birth_order + (size,)
                    witness = paths.witness + (tuple(sorted(paths.birth_order[i] for i in move)),)
                    next_reached[recoded] = Population(paths.paths, witness, tuple(before[i] for i in order))

        checks = {
            "separating_roster_equality": len(reached),
            "omission_free_roster_equality": len(reached),
            "omission_free_reading_equality": len(reached),
        }
        histories = sum(paths.paths for paths in reached.values())
        levels.append({"knots": size, "physical_records": len(reached), "chronological_histories": histories,
                       "checks": checks, "statistics": dict(stats),
                       "reading_widths": {",".join(map(str, key)): value for key, value in sorted(widths.items())},
                       "readings_per_record": dict(sorted(readings_histogram.items())),
                       "choices_per_record": dict(sorted(choice_histogram.items()))})
        print(size, len(reached), histories, f"{time.monotonic() - start:.3f}s", flush=True)
        reached = next_reached
    return {"levels": levels, "first_decision_examples": first}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-size", type=int, default=8)
    parser.add_argument("--literal-size", type=int, default=7)
    parser.add_argument("--output", type=Path)
    arguments = parser.parse_args()
    result = census(arguments.max_size, arguments.literal_size)
    if arguments.output:
        arguments.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
