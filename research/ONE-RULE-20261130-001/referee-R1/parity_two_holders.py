"""Literal finite reduction for block parity on nine distinctions.

List every meeting pattern of signed ternary laws with at most two holders
per distinction. Treat absent distinctions as free. All three-block choices
are included, so the meeting patterns need only be listed up to renaming.
"""

import argparse
import json
from collections import Counter
from functools import reduce
from itertools import combinations, permutations, product
from operator import and_
from pathlib import Path


DISTINCTIONS = tuple(range(9))
FULL = (1 << 512) - 1
ONES = [sum(1 << state for state in range(512) if (state >> x) & 1) for x in DISTINCTIONS]


def partitions():
    """Order the three blocks by their least distinction."""
    for pair in combinations(DISTINCTIONS[1:], 2):
        first = (0, *pair)
        rest = sorted(set(DISTINCTIONS) - set(first))
        for pair2 in combinations(rest[1:], 2):
            second = (rest[0], *pair2)
            yield (first, second, tuple(sorted(set(rest) - set(second))))


def word_masks(partition):
    is_odd = [ONES[a] ^ ONES[b] ^ ONES[c] for a, b, c in partition]
    return tuple(
        (is_odd[0] if i & 4 else FULL ^ is_odd[0])
        & (is_odd[1] if i & 2 else FULL ^ is_odd[1])
        & (is_odd[2] if i & 1 else FULL ^ is_odd[2]) for i in range(8)
    )


def meeting_patterns(count):
    """A shared distinction joins two laws. Add one-holder places up to three."""
    pairs = tuple(combinations(range(count), 2))
    locations = {pair: i for i, pair in enumerate(pairs)}
    orders = [tuple(locations[tuple(sorted((p[a], p[b])))] for a, b in pairs)
              for p in permutations(range(count))]
    slots = [3] * count
    multiplicities = [0] * len(pairs)
    seen = set()

    def visit(i, shared):
        if shared + sum(slots) // 2 < 3 * count - len(DISTINCTIONS):
            return
        if i == len(pairs):
            row = tuple(multiplicities)
            if 3 * count - shared <= len(DISTINCTIONS) and row not in seen:
                seen.update(tuple(row[j] for j in order) for order in orders)
                yield [(a, b) for (a, b), n in zip(pairs, row, strict=True) for _ in range(n)]
            return
        a, b = pairs[i]
        for n in range(min(slots[a], slots[b]) + 1):
            multiplicities[i] = n
            slots[a] -= n
            slots[b] -= n
            yield from visit(i + 1, shared + n)
            slots[b] += n
            slots[a] += n

    yield from visit(0, 0)


def allowed_tables(count, meetings, signed):
    """For a signed law fix its first sign positive and try all four choices."""
    rows = [[] for _ in range(count)]
    for x, (a, b) in enumerate(meetings):
        rows[a].append(x)
        rows[b].append(x)
    fresh = len(meetings)
    for row in rows:
        while len(row) < 3:
            row.append(fresh)
            fresh += 1
    choices = []
    for a, b, c in rows:
        options = []
        for signs in range(4 if signed else 1):
            x = ONES[a]
            y = ONES[b] ^ (FULL if signs & 1 else 0)
            z = ONES[c] ^ (FULL if signs & 2 else 0)
            options.append((x | y | z) & (FULL ^ (x & y & z)))
        choices.append(options)
    for signs in product(*choices):
        yield reduce(and_, signs, FULL)


def run(counts):
    classes = [(p, word_masks(p)) for p in partitions()]
    assert len(classes) == 280
    totals = {}
    for count in counts:
        stats = Counter()
        stats['partitions with any missing word'] = 0
        minimum = 64
        signed = count < 6
        for meetings in meeting_patterns(count):
            stats['meeting patterns'] += 1
            for allowed in allowed_tables(count, meetings, signed):
                stats['law and sign choices'] += 1
                for partition, masks in classes:
                    # Global complement exchanges each even/odd block word
                    # with its opposite, so four counts determine eight.
                    four_counts = [(allowed & mask).bit_count() for mask in masks[:4]]
                    least = min(four_counts)
                    minimum = min(minimum, least)
                    stats['all partitions'] += 1
                    if least == 0:
                        stats['partitions with any missing word'] += 1
        totals[count] = dict(stats, **{'arbitrary signs': signed, 'least states per block word': minimum})
    return {'laws by count': totals, 'total checks of partitions': sum(s['all partitions'] for s in totals.values())}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--laws', nargs='+', type=int, default=list(range(7)))
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    report = run(args.laws)
    text = json.dumps(report, indent=2) + '\n'
    if args.output:
        args.output.write_text(text)
    else:
        print(text, end='')


if __name__ == '__main__':
    main()
