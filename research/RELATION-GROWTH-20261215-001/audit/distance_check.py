"""Independent replay by eliminating each paid pair when it is used."""

import argparse
from collections import Counter
from fractions import Fraction
from itertools import combinations_with_replacement, product
from math import comb, log2, prod
from time import perf_counter


def pair_classes(sizes):
    for i, j in combinations_with_replacement(range(len(sizes)), 2):
        price_count = comb(sizes[i], 2) if i == j else sizes[i] * sizes[j]
        if price_count:
            yield i, j, price_count


def sections(sizes, i, j):
    remainder = list(sizes)
    remainder[i] -= 1
    remainder[j] -= 1
    for zero_zero in product(*(range(s + 1) for s in remainder)):
        w = list(zero_zero)
        w[i] += 1
        one_zero = tuple(w)
        w[j] += 1
        one_one = tuple(w)
        w[i] -= 1
        zero_one = tuple(w)
        yield zero_zero, one_zero, zero_one, one_one


def pay(sizes, missing, i, j):
    remainder = list(sizes)
    remainder[i] -= 1
    remainder[j] -= 1
    after = set()
    for a, b, c, d in sections(sizes, i, j):
        if a in missing and d in missing:
            after.update(a + (t,) for t in (1, 3, 5))
        if b in missing and c in missing:
            after.update(a + (t,) for t in (2, 4))
    return tuple(remainder) + (6,), after


def offers(sizes, missing, i, j):
    return any((a in missing and d in missing) or (b in missing and c in missing)
               for a, b, c, d in sections(sizes, i, j))


def issue_part_size(sizes, missing):
    newest = len(sizes) - 1
    return sizes[newest] + sum(size for i, size in enumerate(sizes[:newest])
                               if size and offers(sizes, missing, i, newest))


def reach(schedule):
    sizes = (8,)
    missing = {(2,), (4,), (6,)}
    for i, j in schedule:
        sizes, missing = pay(sizes, missing, i, j)
    return sizes, missing


def choose(n, k):
    return comb(n, k) if 0 <= k <= n else 0


def count_reading(sizes, missing):
    total = 2 ** sum(sizes)
    excluded = sum(prod(choose(s, w) for s, w in zip(sizes, word)) for word in missing)
    reading = Counter()
    for i, j, multiplicity in pair_classes(sizes):
        disagree_missing = 0
        for word in missing:
            outside = prod(choose(s, w) for k, (s, w) in enumerate(zip(sizes, word))
                           if k not in (i, j))
            if i == j:
                inside = 2 * choose(sizes[i] - 2, word[i] - 1)
            else:
                inside = sum(choose(sizes[i] - 1, word[i] - bit)
                             * choose(sizes[j] - 1, word[j] - (1 - bit))
                             for bit in (0, 1))
            disagree_missing += outside * inside
        reading[total // 2 - disagree_missing] += multiplicity
    return excluded, tuple(sorted(reading.items()))


def price(bins, n):
    n_first = sum(bins.values())
    return sum(Fraction(count, n_first) * Fraction(30, (n + 4) * (size - 1))
               for size, count in bins.items())


def every_pair_offered(sizes, missing):
    return all(offers(sizes, missing, i, j) for i, j, _ in pair_classes(sizes))


def four_payments(sizes, missing):
    # Opening rank two. The final question concerns the last two of four payments.
    tables = Counter()
    final_bins = Counter()
    fourth_count = fifth_count = 0
    assert every_pair_offered(sizes, missing)
    for i, j, third_mass in pair_classes(sizes):
        s3, h3 = pay(sizes, missing, i, j)
        assert every_pair_offered(s3, h3)
        tables[count_reading(s3, h3)[1]] += third_mass
        hosts_after_fourth = Counter()
        for p, q, fourth_mass in pair_classes(s3):
            s4, h4 = pay(s3, h3, p, q)
            fourth_count += 1
            assert every_pair_offered(s4, h4)
            hosts_after_fourth[issue_part_size(s4, h4)] += fourth_mass
            for k, l, fifth_mass in pair_classes(s4):
                s5, h5 = pay(s4, h4, k, l)
                fifth_count += 1
                host = issue_part_size(s5, h5)
                final_bins[host] += third_mass * fourth_mass * fifth_mass
        assert hosts_after_fourth == {24: 190}
    assert sum(final_bins.values()) == 120 * 190 * 276
    return tables, final_bins, (fourth_count, fifth_count)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--pilot', action='store_true')
    options = parser.parse_args()
    start = perf_counter()
    openings = {name: reach([(0, 0), pair])
                for name, pair in [('within', (0, 0)), ('cross', (0, 1))]}
    if options.pilot:
        s, h = openings['within']
        u, g = pay(s, h, 0, 1)
        v, d = pay(u, g, 0, 2)
        print(count_reading(s, h)[0], count_reading(u, g)[0], issue_part_size(v, d))
        return
    laws = {}
    for label, (s, h) in openings.items():
        tables, bins, reps = four_payments(s, h)
        laws[label] = tables
        print(label, count_reading(s, h), sorted(bins.items()), reps, price(bins, 24))
    within, cross = laws['within'], laws['cross']
    answer = 0.0
    prior = Fraction(5, 11)
    for row in within.keys() | cross.keys():
        x, y = Fraction(within[row], 120), Fraction(cross[row], 120)
        mix = prior * x + (1 - prior) * y
        if x:
            answer += prior * x * log2(x / mix)
        if y:
            answer += (1 - prior) * y * log2(y / mix)
    print('rank three, disagreement table bits', answer)
    for label, schedule in [('A', [(0, 0), (0, 1), (0, 1), (0, 1)]),
                            ('B', [(0, 0), (0, 1), (0, 2), (1, 3)])]:
        s, h = reach(schedule)
        bins = Counter()
        for i, j, mass in pair_classes(s):
            v, d = pay(s, h, i, j)
            bins[issue_part_size(v, d)] += mass
        print(label, count_reading(s, h), sorted(bins.items()), price(bins, 24))
    print('seconds', round(perf_counter() - start, 3))


if __name__ == '__main__':
    main()
