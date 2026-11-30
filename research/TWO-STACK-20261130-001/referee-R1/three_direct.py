"""Exact one-block cover counts for composing direct three-place laws."""

import argparse
from collections import Counter
from itertools import combinations, product
import json
from time import perf_counter


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--first", type=int, default=27,
                        help="number of possible first laws to enumerate")
    args = parser.parse_args()
    start = perf_counter()
    laws = tuple(product(range(3), repeat=3))
    # A minority is at one of three named places or absent (encoded as 3).
    minority = tuple(product(range(4), repeat=3))
    forbidden = []
    for law in laws:
        forbidden.append(sum(1 << i for i, word in enumerate(minority)
                             if len({bit == value for bit, value in zip(law, word)}) == 1))
    full = (1 << len(minority)) - 1
    counts = {}
    for size in range(1, 6):
        tested = 0
        covered = 0
        capped = 0
        classes = Counter()
        for first in range(min(args.first, len(laws))):
            for tail in combinations(range(first + 1, len(laws)), size - 1):
                tested += 1
                choice = (first,) + tail
                excluded = 0
                for i in choice:
                    excluded |= forbidden[i]
                if excluded != full:
                    continue
                covered += 1
                degree = [[0, 0, 0] for _ in range(3)]
                for i in choice:
                    for block, place in enumerate(laws[i]):
                        degree[block][place] += 1
                if max(max(group) for group in degree) > 3:
                    continue
                capped += 1
                if any(all_mask(forbidden[i] for i in choice if i != removed) == full
                       for removed in choice):
                    continue
                profile = tuple(sorted(''.join(map(str, sorted(group))) for group in degree))
                classes[' '.join(profile)] += 1
        counts[size] = dict(tested=tested, cover_all_64=covered,
                            cover_within_three_holders=capped, minimal_profiles=classes)
    print(json.dumps(dict(first_laws=args.first, counts=counts,
                          elapsed_seconds=round(perf_counter() - start, 4)), indent=2))


def all_mask(values):
    result = 0
    for value in values:
        result |= value
    return result


if __name__ == "__main__":
    main()
