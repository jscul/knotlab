"""Check the local binary identities by old orientations and Hamming weight."""

import argparse
from collections import Counter
from itertools import product
from math import comb


def old_pair(parity):
    return ((0, 1), (1, 0)) if parity else ((0, 0), (1, 1))


def accepts(weight):
    return weight in (0, 8) or weight % 2


def joined_sixes(left, right):
    return any(accepts(left + hidden) and accepts(right + hidden) for hidden in range(3))


def check_readings():
    forced = Counter()
    for first in range(7):
        for second_tail in range(6):
            support = tuple(v for v in range(2) if joined_sixes(first, second_tail + v))
            forced[support] += comb(6, first) * comb(5, second_tail)
    assert forced == {(0,): 960, (1,): 960, (0, 1): 128}
    one = sum(len(support) * count for support, count in forced.items())
    joined = 0
    for (left, nl), (right, nr) in product(forced.items(), repeat=2):
        for fresh in range(7):
            if any(accepts(x + y + fresh) for x, y in product(left, right)):
                joined += nl * nr * comb(6, fresh)
    assert (one, one * one, joined) == (2176, 4_734_976, 152_313_856)
    return one, one * one, joined


def reverse_three(original_size, residual_weight, b_tail, c_tail, k_weight, mask):
    """Undo the last cross and each earlier double by all old continuations."""
    if k_weight in (0, 6):
        return False
    for b1, c1 in old_pair(1 ^ (k_weight % 2)):
        bw, cw = b_tail + b1, c_tail + c1
        if bw in (0, 6) or cw in (0, 6):
            return False
        for b_old, c_old in product(old_pair(1 ^ (bw % 2)), old_pair(1 ^ (cw % 2))):
            total = residual_weight + sum(b_old) + sum(c_old)
            if total in (0, original_size) or not (mask & (1 << (total % 2))):
                return False
    return True


def formula(original_size, s_weight, b_weight, c_weight, k_weight, mask):
    packet = (b_weight + c_weight + k_weight) % 2
    effective = 1 ^ (s_weight % 2) ^ packet
    return bool(
        0 < b_weight < 5
        and 0 < c_weight < 5
        and 0 < k_weight < 6
        and (0 < s_weight < original_size - 4 or packet == 0)
        and (mask & (1 << effective))
    )


def check_decoder(sizes):
    comparisons = 0
    for size in sizes:
        for cell in product(range(size - 3), range(6), range(6), range(7), range(4)):
            direct = reverse_three(size, *cell)
            closed = formula(size, *cell)
            assert direct == closed, (size, cell, direct, closed)
            comparisons += 1
    return comparisons


def check_comparisons(largest):
    comparisons = 0
    for q in range(2, largest + 1):
        for value in range(q):
            spent = set()
            for step in range(1, q):
                first, second = (step - 1, 1), (step, 2)
                assert first not in spent and second not in spent
                spent.add(first if value >= step else second)
                comparisons += 1
            assert {column for column, slot in spent} == set(range(q)) - {value}
    return comparisons


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    counts = check_readings()
    comparisons = check_decoder((5,) if args.pilot else (5, 6))
    stages = check_comparisons(4 if args.pilot else 64)
    print(f"Allowed reading {counts[0]}, independent pair {counts[1]}, joined {counts[2]}")
    print(f"Decoder weight and exterior cases checked {comparisons}")
    print(f"Column stages checked for available rival names {stages}")


if __name__ == "__main__":
    main()
