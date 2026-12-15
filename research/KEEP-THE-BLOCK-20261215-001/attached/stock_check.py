"""Check the own-turn stock inequality by summing unordered pair classes."""

from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations, product
from math import comb, lcm
from sys import argv


@lru_cache(None)
def value(r, w):
    y1, y8 = {3: (9567, 8606), 4: (9912, 9427), 5: (9889, 8761)}[r]
    left, right = F(y1, 10000), F(y8, 10000)
    if w <= 8:
        return left + F(w - 1, 7) * (right - left)
    if w < 24:
        return right + F(w - 8, 16) * (value(r, 24) - right)
    return F(23, 50) + F(15, 2 * w)


def verify(limit):
    fees = F(24, 455) * F(43, 20)
    guard = F(7, 4) + fees
    # Put the stock balances in integer units. The guard fee keeps its own
    # (size-dependent) denominator, and is included after the pair sums.
    den = lcm(*(value(r, w).denominator for r in (3, 4, 5)
                for w in range(1, limit + 7)))
    stocks = {(r, w): int(den * value(r, w)) for r in (3, 4, 5)
              for w in range(1, limit + 7)}
    minimum = None
    minimum_state = None
    rosters = rows = 0
    for r in (3, 4, 5):
        # Choose three counts; the fourth is fixed by W and divisibility.
        for w in range(r - 2, limit + 1):
            cost = w - (r - 2)
            for n3, n4, n5 in product(range(cost + 1), range(cost // 2 + 1),
                                      range(cost // 3 + 1)):
                left = cost - n3 - 2 * n4 - 3 * n5
                if left < 0 or left % 4:
                    continue
                roster = (n3, n4, n5, left // 4)
                sizes = tuple(k for k, count in zip(range(3, 7), roster)
                              for _ in range(count))
                g = r + sum(sizes)
                rosters += 1
                # Candidate/other and other/other pairs are disjoint. Two
                # distinct entries of sizes remain distinct even at equal k.
                old = stocks[r, w]
                if r > 3:
                    outsider = stocks[r - 1, w + 3]
                else:
                    outsider = max(stocks[k, w + k + 1] for k in (3, 4, 5))
                slack_per_outsider = (r * (old - outsider)
                                      + sum(sizes) * (old - stocks[r, w + 3]))
                assert slack_per_outsider >= 0
                credit = comb(g, 2) * old
                for k in sizes:
                    credit -= comb(k, 2) * stocks[r, w - k + 2]
                    if r > 3 or k > 3:
                        new_r = r - 1 if r > 3 else k - 1
                        credit -= r * k * stocks[new_r, w + 2]
                cross_ways = sum(i * j for i, j in combinations(sizes, 2))
                credit -= cross_ways * stocks[r, w + 2]
                for x in range(g % 2, 17 + g % 2, 2):
                    c = x + g
                    fee = fees if r == 3 else F(0)
                    if r == 4:
                        fee = (guard if x >= 16 else
                               guard * (c - 4) / (c - 4 + F(14, 5)))
                    surplus = F(credit + x * slack_per_outsider, den) - comb(r, 2) * fee
                    norm = surplus / (comb(g, 2) + g * x)
                    assert norm > 0, (r, w, roster, x, norm)
                    if minimum is None or norm < minimum:
                        minimum = norm
                        minimum_state = (r, w, roster, x)
                    rows += 1
    print(f"{rosters} rosters, {rows} rows. Least normalized surplus {minimum} at {minimum_state}.")
    print(f"Launch {max(value(r, r + 2) for r in (3, 4, 5))}, J ratio {(2 + fees) / F(43, 20)}.")


if __name__ == '__main__':
    verify(int(argv[1]) if len(argv) > 1 else 27)
