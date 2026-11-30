"""Look for a three-holder realization of two upper laws sharing two blocks."""

import argparse
from collections import Counter
from itertools import combinations, product
import json
from time import perf_counter


PLACES = tuple(range(9))
FULL = (1 << 9) - 1
CASES = []
for a, b in product(range(4), repeat=2):
    both_zero = sum(1 << pos for pos in PLACES if pos // 3 != a and pos % 3 != b)
    both_one = 1 << (3 * a + b) if max(a, b) < 3 else 0
    CASES.append((both_zero, both_one))


def covers(demands):
    for both_zero, both_one in CASES:
        forced = tuple(bool(S & both_zero) for S in demands)
        if any(forced[i] and S & both_one for i, S in enumerate(demands)):
            continue
        if sum(forced[:3]) < 2 or sum(forced[3:]) < 2:
            return False
    return True


def support_partitions():
    # Forget simultaneous renamings of the three output places. Each division
    # of the cells into three groups is generated in increasing first-cell order.
    for a, b in combinations(PLACES[1:], 2):
        group = (0, a, b)
        rest = tuple(p for p in PLACES if p not in group)
        for c, d in combinations(rest[1:], 2):
            second = (rest[0], c, d)
            third = tuple(p for p in rest if p not in second)
            yield tuple(sum(1 << p for p in subset) for subset in (group, second, third))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--first', type=int, default=280)
    parser.add_argument('--witnesses', type=int, default=6)
    args = parser.parse_args()
    start = perf_counter()
    count = Counter()
    witnesses = []
    for n, groups in enumerate(support_partitions()):
        if n >= args.first:
            break
        for splitting in range(1, FULL):
            count['colourings_examined'] += 1
            demands = tuple(x & splitting for x in groups) + tuple(x & ~splitting for x in groups)
            if not covers(demands):
                continue
            count['paired_covers'] += 1
            if any(covers(tuple(S & ~(1 << p) for S in demands)) for p in PLACES):
                continue
            count['minimal_paired_covers'] += 1
            if len(witnesses) < args.witnesses:
                witnesses.append(dict(places=[next(i for i, S in enumerate(demands) if S >> p & 1)
                                             for p in PLACES],
                                      degrees=[S.bit_count() for S in demands]))
    print(json.dumps(dict(first_partitions=args.first, counts=count, witnesses=witnesses,
                          elapsed_seconds=round(perf_counter() - start, 4)), indent=2))


if __name__ == '__main__':
    main()
