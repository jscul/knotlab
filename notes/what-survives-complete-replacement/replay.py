"""Finite checks for What Survives Complete Replacement? (Python 3.9+).

The program works from the eight-letter rule. A group contains the names
left from one issue (or the seed). Within a group, permutations preserve the
relation. One tuple of counts therefore represents ALL words of those counts.
The program keeps the exact set of missing tuples, including after a division.
There is no simulation and no dependence on the research checkout.
"""

from collections import Counter
from fractions import Fraction
from itertools import combinations, product
from math import comb, log, prod


def check(test, message):
    if not test:
        raise AssertionError(message)


def allowed_at_eight(ones):
    return ones in (0, 8) or ones % 2 == 1


def ordinary(groups, parity):
    """Expected missing table only for the prescribed opening checks."""
    return {counts for counts in product(*(range(1, len(g)) for g in groups))
            if sum(counts) % 2 == parity}


def flip(sizes, missing, i, j):
    """Are there two missing words differing exactly on the specified pair?"""
    if i == j:
        # Exchange a zero and a one within the group, or flip two equal bits.
        for w in missing:
            if 0 < w[i] < sizes[i]:
                return True
            if w[i] == 0:
                v = list(w)
                v[i] += 2
                if tuple(v) in missing:
                    return True
        return False
    # Orient the first flipped letter from 0 to 1. The second may go either way.
    for w in missing:
        if w[i] < sizes[i]:
            for delta in (-1, 1):
                v = list(w)
                v[i] += 1
                v[j] += delta
                if tuple(v) in missing:
                    return True
    return False


def roles(groups):
    return {name: i for i, group in enumerate(groups) for name in group}


def issue(groups, missing, pair, fresh):
    """Join on the two actual inputs and forget them by trying all four settings."""
    where = roles(groups)
    i, j = (where[x] for x in pair)
    check(i != j or pair[0] != pair[1], "two different payers required")
    check(flip(list(map(len, groups)), missing, i, j), "refused birth")
    remaining = [tuple(x for x in group if x not in pair) for group in groups]
    check(all(remaining), "this example never exhausts a group in one birth")
    new = set()
    # A word is missing iff every setting allowed by the new eight-place
    # relation was missing in the old relation. Try even the constant sixes.
    for short in product(*(range(len(g) + 1) for g in remaining)):
        good = set()
        for x, y in product((0, 1), repeat=2):
            old = list(short)
            old[i] += x
            old[j] += y
            if tuple(old) not in missing:
                good.add(x + y)
        for k in range(7):
            if not any(allowed_at_eight(k + q) for q in good):
                new.add(short + (k,))
    check(new and len({sum(w) % 2 for w in new}) == 1, "missing-word parity")
    check(all(1 <= w[-1] <= 5 for w in new), "constant issue must be allowed")
    return remaining + [fresh], new


def opening(tape):
    groups = [tuple(range(1, 9))]
    missing = {(i,) for i in range(9) if not allowed_at_eight(i)}
    probability = Fraction(1)
    for rank, pair in enumerate(tape):
        sizes = list(map(len, groups))
        check(all(flip(sizes, missing, i, j) for i in range(len(groups))
                  for j in range(i + 1)), "opening split early")
        probability /= comb(sum(sizes), 2)
        groups, missing = issue(groups, missing, pair, tuple(range(9+6*rank, 15+6*rank)))
        check(missing == ordinary(groups, (rank+1) % 2), "opening formula")
    return groups, missing, probability


def chance(tape):
    groups, missing, price = opening(tape)
    who = roles(groups)
    sizes = list(map(len, groups))
    histogram = Counter()
    cache = {}
    for pair in combinations(sorted(who), 2):
        ij = tuple(sorted(who[x] for x in pair))
        if ij not in cache:
            check(flip(sizes, missing, *ij), "initial pair refused")
            after, table = issue(groups, missing, pair, tuple(range(33, 39)))
            counts = list(map(len, after))
            # Find the partners of one particular fresh name by literal flips.
            target = len(after) - 1
            check(flip(counts, table, target, target), "fresh pair refused")
            cache[ij] = 6 + sum(z for k, z in enumerate(counts[:-1])
                               if flip(counts, table, target, k))
        histogram[cache[ij]] += 1
    check(sum(histogram.values()) == comb(24, 2), "pair coverage")
    p = sum(Fraction(number * 30, 276 * 28 * (size - 1))
            for size, number in histogram.items())
    return tuple(sorted(sizes)), price, dict(sorted(histogram.items())), p


def check_constants():
    # Bracket the unique positive root by exact rational signs.
    def poly(x):
        return x**4 + 30*x**3 + 272*x**2 + 288*x - 5760

    a = Fraction(87382233467, 10**11)
    b = a + Fraction(1, 10**11)
    check(poly(4*a) < 0 < poly(4*b), "growth exponent")
    check(Fraction(30406, 100000) < a/(2+a) < b/(2+b) < Fraction(30407, 100000),
          "information exponent")
    # Monotone recurrence for the four positive weights on either end.
    def weights(x):
        out = [Fraction(0)]
        for r in range(3, 7):
            out.append(r * (1 + 2*out[-1]) / (4*x + 2*r))
        return out[1:]

    lo, hi = weights(b), weights(a)
    check(-hi[0] + lo[1] + lo[2] - hi[3] > Fraction(4, 100), "signal direction")
    check(log(73)/4 > 17/16, "observation budget")
    # At n=4 each of the 24 original names has the same chance of surviving.
    # Check the union bound for a finite gap, without independence of names.
    n, m = 4, 4096
    union = (8+4*n)*prod(Fraction(2*j+3, 2*j+4) for j in range(n, m))
    check(union**2 <= Fraction(16*(n+2)**3, m+2), "turnover bound")
    print("At n=4, m=4096, chance any old name remains is at most", f"{float(union):.6f}",
          "(union bound, rounded).")
    print("Growth and information exponents, weight difference and window budget checked.")


def main():
    first = chance([(1, 2), (3, 9), (4, 10), (5, 11)])
    second = chance([(1, 2), (3, 9), (4, 15), (10, 21)])
    check(first[0] == (3, 3, 6, 6, 6) and second[0] == (4, 4, 5, 5, 6), "profiles")
    check(first[1] == second[1] == Fraction(1, 28*66*120*190), "prefix prices")
    check(first[2] == {6: 6, 24: 9, 26: 108, 28: 153}, "first histogram")
    check(second[2] == {28: 276}, "second histogram")
    check(first[3] == Fraction(4993, 111090) and second[3] == Fraction(5, 126), "chances")
    for label, (profile, price, counts, p) in zip("AB", (first, second)):
        print(label, profile, "prefix probability", price, "size counts", counts,
              "two-birth probability", p)
    check_constants()
    print("Finite checks passed. The asymptotic result requires the proof.")


if __name__ == "__main__":
    main()
