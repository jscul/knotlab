"""Test every unchanged-issue private tape in the six old continuing slots."""

import argparse
import itertools
from collections import Counter
from functools import cache
from math import comb


ACTUAL = (0, 3)
ALL_NAMES = tuple(range(12))
MAIN_OLD = tuple(range(6, 12))


def source(word):
    a = word & 7
    b = (word >> 3) & 7
    r = (word >> 6) & 3
    t = (word >> 8) & 15
    return (
        word.bit_count() % 2 == 1
        and 0 < a < 7
        and 0 < b < 7
        and 0 < t < 15
        and (0 < r < 3 or t.bit_count() % 2 == 0)
    )


def expanded(word, names):
    return sum(((word >> i) & 1) << name for i, name in enumerate(names))


@cache
def fixed_exteriors(pair, receipt_parity, common):
    others = tuple(n for n in ALL_NAMES if n not in pair and n not in common)
    residuals = [expanded(x, common) for x in range(1 << len(common))]
    p, q = pair
    orientations = ((1 << p), (1 << q)) if receipt_parity == 0 else (0, (1 << p) | (1 << q))
    tables = set()
    for exterior in range(1 << len(others)):
        outside = expanded(exterior, others)
        table = 0
        for x, inside in enumerate(residuals):
            base = outside | inside
            if all(source(base | orientation) for orientation in orientations):
                table |= 1 << x
        if table:
            tables.add(table)
    return tuple(tables)


def partitions(n):
    """Restricted-growth order, returned as bit masks on the ordered inputs."""
    blocks = []

    def next_name(i):
        if i == n:
            yield tuple(blocks)
            return
        bit = 1 << i
        for k in range(len(blocks)):
            blocks[k] |= bit
            yield from next_name(i + 1)
            blocks[k] ^= bit
        blocks.append(bit)
        yield from next_name(i + 1)
        blocks.pop()

    yield from next_name(0)


@cache
def test_shapes(n):
    shapes = []
    for blocks in partitions(n):
        fibers = {}
        for x in range(1 << n):
            parity = sum(((x & block).bit_count() % 2) << i for i, block in enumerate(blocks))
            fibers[parity] = fibers.get(parity, 0) | (1 << x)
        even_blocks = [i for i, block in enumerate(blocks) if block.bit_count() % 2 == 0]
        for choice in range(1 << len(even_blocks)):
            forced_zero = expanded(choice, even_blocks)
            admitted = tuple(mask for p, mask in fibers.items() if p & forced_zero == 0)
            shapes.append((blocks, forced_zero, admitted))
    return tuple(shapes)


def viable(tables, fibers):
    return any(fiber & ~table == 0 for table in tables for fiber in fibers)


def census(pilot):
    pairs = [(6, 7)] if pilot else list(itertools.combinations(ALL_NAMES, 2))
    checks = Counter()
    information = {}
    for rival in pairs:
        if rival == ACTUAL:
            continue
        common = tuple(n for n in MAIN_OLD if n not in rival)
        tables = (
            fixed_exteriors(ACTUAL, 0, common),
            fixed_exteriors(ACTUAL, 1, common),
            fixed_exteriors(rival, 1, common),
        )
        # The initial rival must itself be a legal physical birth.
        assert fixed_exteriors(rival, 0, common) or tables[2]
        yes = []
        for blocks, forced, fibers in test_shapes(len(common)):
            scores = tuple(viable(options, fibers) for options in tables)
            checks[scores] += 1
            if scores == (True, False, True):
                yes.append((blocks, forced))
        if yes:
            information[rival] = yes[0], len(yes)
    return checks, information


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    checks, first = census(args.pilot)
    print("pairs", 1 if args.pilot else comb(12, 2) - 1)
    print("unlabelled and labelled partitions by number of common names")
    for n in ((4,) if args.pilot else (4, 5, 6)):
        print(n, sum(1 for _ in partitions(n)), len(test_shapes(n)))
    print("actual even, actual odd, changed odd; counts")
    for scores, count in sorted(checks.items()):
        print(tuple(map(int, scores)), count)
    print("total", sum(checks.values()), "winning pairs", len(first))
    for pair, (witness, count) in first.items():
        print(pair, witness, count)
