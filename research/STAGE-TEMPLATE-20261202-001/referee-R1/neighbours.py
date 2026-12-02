"""Paired arm G ablation, keeping original offer eligibility fixed at each hole.

Read only the written patterns and archived seed rows through the referee's
own gate_controls module. Check the complete stage, just the covers sharing
two blocks, and the remaining outside covers on exactly the same permuted pool.
"""
import argparse
import itertools as it
import json
import random
import resource
import time
from functools import lru_cache

from gate_controls import HERE, PATTERNS, SLOTS, PLACE_MASK, actual, faithful, ref_rows


def refill_checker(outside, hole, initial_held):
    triple_at = tuple(actual(hole, slot) for slot in SLOTS)
    required = SLOTS.index(hole)

    @lru_cache(65536)
    def accepted(mask):
        return faithful(outside | {t for i, t in enumerate(triple_at) if mask & (1 << i)})

    def run(order):
        held = initial_held
        mask = 1 << required
        while True:
            before = mask
            for idx in order:
                bit = 1 << idx
                if bit & mask or not (PLACE_MASK[idx] & held):
                    continue
                if accepted(mask | bit):
                    mask |= bit
                    held |= PLACE_MASK[idx]
            if before == mask:
                return mask

    return run


def compare(name, seed_limit):
    pattern = PATTERNS[name]
    target = sum(1 << SLOTS.index(t) for t in pattern)
    archived = ref_rows(name, False)[:seed_limit]
    output = []
    for i, hole in enumerate(pattern):
        double = {p for p in pattern if sum(x == y for x, y in zip(p, hole)) == 2}
        others = set(pattern) - double - {hole}
        near_laws = {actual(p, l) for p, l in it.product(double, pattern)}
        other_laws = {actual(p, l) for p, l in it.product(others, pattern)}
        all_laws = near_laws | other_laws
        held_distinctions = set(it.chain.from_iterable(all_laws)) | set(actual(hole, hole))
        eligible = sum(1 << (3*g + s) for g in range(3) for s in range(3)
                       if 1 + 9*g + 3*hole[g] + s in held_distinctions)
        with_all = refill_checker(all_laws, hole, eligible)
        just_two = refill_checker(near_laws, hole, eligible)
        without_two = refill_checker(other_laws, hole, eligible)
        local = refill_checker(set(), hole, eligible)
        row = {'hole': list(hole), 'two-block neighbours': len(double), 'seeds': 0,
               'containment (all, two-block only, two-block removed, local)': [0]*4,
               'different named outcomes, all vs two-block only': 0,
               'different named outcomes, local vs two-block removed': 0,
               'different containment, all vs two-block only': 0,
               'different containment, local vs two-block removed': 0,
               'archive disagreement on size, exact return or containment': 0}
        for source in archived:
            if source['cover index'] != i:
                continue
            order = [j for j, slot in enumerate(SLOTS) if slot != hole]
            random.Random(source['seed']).shuffle(order)
            masks = [run(order) for run in (with_all, just_two, without_two, local)]
            full, pair, other, empty = masks
            contains = [(mask & target) == target for mask in masks]
            row['seeds'] += 1
            for j, flag in enumerate(contains):
                row['containment (all, two-block only, two-block removed, local)'][j] += flag
            row['different named outcomes, all vs two-block only'] += full != pair
            row['different named outcomes, local vs two-block removed'] += empty != other
            row['different containment, all vs two-block only'] += contains[0] != contains[1]
            row['different containment, local vs two-block removed'] += contains[2] != contains[3]
            row['archive disagreement on size, exact return or containment'] += (
                source['laws on the blocks'] != full.bit_count() or
                source['the removed cover by name'] != (full == target) or
                source['holds the removed cover'] != contains[0])
        output.append(row)
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot', action='store_true')
    args = parser.parse_args()
    start = time.perf_counter()
    rows = {name: compare(name, 8 if args.pilot else None) for name in PATTERNS}
    seconds = round(time.perf_counter() - start, 3)
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    for name, items in rows.items():
        print(name, [sum(x[k] for x in items) for k in (
            'seeds', 'different named outcomes, all vs two-block only', 'different named outcomes, local vs two-block removed',
            'different containment, all vs two-block only', 'different containment, local vs two-block removed',
            'archive disagreement on size, exact return or containment')])
    print(seconds, rss)
    if not args.pilot:
        (HERE / 'neighbours.json').write_text(json.dumps({'results': rows, 'seconds': seconds, 'maximum RSS KiB': rss}, indent=2) + '\n')


if __name__ == '__main__':
    main()
