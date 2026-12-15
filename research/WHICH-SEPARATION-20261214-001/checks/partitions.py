"""Independent exact enumeration for the two-triples, two-plus-four control."""

import argparse
from collections import Counter, defaultdict
from itertools import combinations


def all_partitions(items):
    if not items:
        yield ()
        return
    first, *rest = items
    for others_count in range(len(rest) + 1):
        for others in combinations(rest, others_count):
            group = (first, *others)
            tail = [i for i in rest if i not in others]
            for remaining in all_partitions(tail):
                yield (group, *remaining)


def source():
    words = set()
    for a in range(1, 7):
        for b in range(1, 7):
            for r in range(4):
                for t in range(1, 15):
                    word = a + (b << 3) + (r << 6) + (t << 8)
                    if word.bit_count() % 2 and (r in (1, 2) or t.bit_count() % 2 == 0):
                        words.add(word)
    return words


def sections(pair, common, original):
    left, right = pair
    flip = (1 << left) | (1 << right)
    exterior_mask = 4095 - sum(1 << i for i in common) - flip
    slices = [defaultdict(set), defaultdict(set)]
    for w in original:
        if w & (1 << left) or w ^ flip not in original:
            continue
        parity = 1 - int(bool(w & (1 << right)))
        common_word = sum(1 << j for j, i in enumerate(common) if w & (1 << i))
        slices[parity][w & exterior_mask].add(common_word)
    return [[set(s) for s in set(map(frozenset, sectors.values()))] for sectors in slices]


def count(pair):
    common = [i for i in range(6, 12) if i not in pair]
    original = source()
    actual_0, actual_1 = sections((0, 3), common, original)
    _, rival_1 = sections(pair, common, original)
    flags = Counter()
    for partition in all_partitions(list(range(len(common)))):
        masks = [sum(1 << i for i in part) for part in partition]
        fibers = defaultdict(set)
        for w in range(1 << len(common)):
            key = sum(((w & mask).bit_count() % 2) << j for j, mask in enumerate(masks))
            fibers[key].add(w)
        witnessed = [
            [key for key, fiber in fibers.items() if any(fiber <= s for s in side)]
            for side in (actual_0, actual_1, rival_1)
        ]
        evens = [j for j, g in enumerate(partition) if len(g) % 2 == 0]
        for length in range(len(evens) + 1):
            for restricted in combinations(evens, length):
                forbidden = sum(1 << j for j in restricted)
                flags[tuple(any(key & forbidden == 0 for key in side) for side in witnessed)] += 1
    return flags


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    # Within each group the labels have identical roles in the source.
    # A and B are interchangeable.  Their one actual cross is excluded.
    classes = [
        ((6, 7), 1), ((6, 8), 8), ((8, 9), 6),
        ((0, 6), 12), ((0, 8), 24), ((0, 1), 6), ((0, 4), 8),
    ]
    results = Counter()
    for pair, multiplicity in classes[:1] if args.pilot else classes:
        local = count(pair)
        for flags, n in local.items():
            results[flags] += n * multiplicity
        print(pair, multiplicity, "winning tests per pair", local[(True, False, True)])
    print("total", sum(results.values()))
    print(sorted(results.items()))
