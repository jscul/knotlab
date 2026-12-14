"""Full division count before an exterior deadline. All comparisons are rational."""

import argparse
from collections import Counter
from fractions import Fraction as F
from functools import cache
from itertools import combinations_with_replacement
from math import comb


def supplier_prices(rate):
    prices = [F(1), F(1), F(1)]
    for size in (3, 4):
        def from_double(double):
            singles = 2 * (size - double)
            return (singles * prices[size - 1] + double * prices[size - 2]) / (
                rate + singles + double
            )
        prices.append(max(from_double(0), from_double(2 * (size // 2))))

    # A double on the companion six gives ten companion slots until one is hit.
    after_double = max(
        (12 + 80 * prices[3] + 90 * prices[4]) / (13 * (rate + 28) - 182),
        (8 * prices[3] + 20 * prices[4]) / (rate + 28),
    )
    # A single on the companion only renews this state on its new six.
    together = max(
        (12 + 48 * prices[3] + 30 * after_double) / (9 * rate + 90),
        8 * prices[3] / (rate + 8),
    )
    five = max(10 * together / (rate + 10),
               (2 * together + 4 * prices[3]) / (rate + 6))
    virgin = max(12 * five / (rate + 12), 6 * together / (rate + 6))
    return (*prices, five, virgin)


@cache
def pairs(free, groups):
    """Numbers of physical pairs giving each next inventory in a complete part."""
    result = Counter()
    sizes = (free, *groups)
    for i, j in combinations_with_replacement(range(len(sizes)), 2):
        ways = comb(sizes[i], 2) if i == j else sizes[i] * sizes[j]
        if ways:
            left = list(sizes)
            left[i] -= 1
            left[j] -= 1
            result[left[0], (*sorted(left[1:]), 6)] += ways
    population = sum(sizes)
    assert sum(result.values()) == comb(population, 2)
    return result


def bound(start, rate, depth):
    prices = supplier_prices(rate)
    six = prices[6]
    free, initial = start
    always_complete = 1 if not free else 2

    @cache
    def after(singleton, groups):
        steps = len(groups) - len(initial)
        population = sum(groups) + singleton
        if steps >= depth or (steps > always_complete and min(groups) <= 2):
            return sum(prices[r] for r in groups) + F(population, rate - 4) * six
        weighted = sum(ways * after(*next_state)
                       for next_state, ways in pairs(singleton, groups).items())
        return F(population, (population + rate) * comb(population, 2)) * weighted

    return after(free, initial)


def ceiling(value, scale=10**6):
    units = -(-value.numerator * scale // value.denominator)
    return f"{units // scale}.{units % scale:06}"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    depth = 3 if args.pilot else 10
    rates = (8, 12) if args.pilot else (8, 12, 16, 20, 22, 26)
    assert supplier_prices(8)[6] < F(39, 343)
    for name, start in (("ten", (0, (4, 6))), ("twelve", (1, (5, 6)))):
        costs = {rate: bound(start, rate, depth) for rate in rates}
        base = costs[8]
        print(name, "deadline 8", ceiling(base))
        for m in rates[1:]:
            slow = F((m - 6) * (m - 7), (m - 1) * (m - 8))
            mixed = slow * base + (1 - slow) * costs[m]
            print(name, m, "deadline", ceiling(costs[m]), "receipt", ceiling(mixed))


if __name__ == "__main__":
    main()
