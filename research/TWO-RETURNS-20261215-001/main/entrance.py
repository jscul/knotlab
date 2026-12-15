"""Complete necessary reduced descriptions at 14 and exact entrances from 10 and 12."""

from argparse import ArgumentParser
from collections import Counter
from functools import cache
from itertools import combinations
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]
                        / "TWO-COUNTS-20261212-001/reduced"))
from shapes import all_shapes
from test import masks, missing


@cache
def target_sections(n, i, j):
    """The old-paying-zero corner of the two sections of a target and optional pair."""
    full, bits = masks(n)
    zeros = full ^ (bits[i] | bits[j])
    survivors = set(range(n)) - {i, j}
    pairs = [()] if n == 10 else combinations(sorted(survivors), 2)
    tables = set()
    for opposite_pair in pairs:
        target = survivors.difference(opposite_pair)
        shell = zeros
        if opposite_pair:
            u, v = opposite_pair
            shell &= bits[u] ^ bits[v]
        for u, v in combinations(sorted(target), 2):
            holder = target - {u, v}
            all_zero, all_one, parity = full, full, 0
            for slot in holder:
                all_zero &= full ^ bits[slot]
                all_one &= bits[slot]
                parity ^= bits[slot]
            mixed = shell & (full ^ (all_zero | all_one))
            two_sum = bits[u] ^ bits[v]
            even_issue = mixed & (full ^ (two_sum ^ parity))
            odd_issue = mixed & two_sum & (full ^ parity)
            tables.add((even_issue, odd_issue))
    return tables


def preceding(n, limit):
    actual = Counter()
    candidates = Counter()
    mass = 5640 * (2 if n == 12 else 1)
    full, bits = masks(n)
    for rank, shape in enumerate(all_shapes(n), 1):
        if limit and rank > limit:
            break
        table = missing(shape, range(n))
        for i, j in combinations(range(n), 2):
            zeros = full ^ (bits[i] | bits[j])
            opposite = (table >> (1 << i)) & (table >> (1 << j)) & zeros
            equal = table & (table >> ((1 << i) + (1 << j))) & zeros
            if 30*opposite.bit_count() + 32*equal.bit_count() != mass:
                continue
            candidates[shape] += 1
            if (opposite, equal) in target_sections(n, i, j):
                actual[shape] += 1
    print("size", n, "mass candidates", sum(candidates.values()),
          "exact payments", sum(actual.values()), "shapes", len(actual))
    for shape, count in sorted(actual.items()):
        print(count, shape)


def at_target():
    good = [s for s in all_shapes(14)
            if missing(s, range(14)).bit_count() == 5640]
    print("size 14, shapes of mass 5640", good)


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("--size", type=int, choices=(10, 12, 14), required=True)
    parser.add_argument("--limit", type=int, default=0)
    args = parser.parse_args()
    if args.size == 14:
        at_target()
    else:
        preceding(args.size, args.limit)
