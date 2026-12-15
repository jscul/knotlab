"""Exact pair menus and the three-service timing comparison in one complete part."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import cache
from itertools import combinations, product
from math import comb, prod


def within(n, k, total):
    """Pair counts at the four issue-part sizes for a same-side payment."""
    return [(6, k), (total, k * (k - 3) // 2), (total + 2, k * (n - k)),
            (total + 4, comb(n - k, 2))]


def ordinary(n, k):
    counts = within(n, k, n)
    assert sum(count for _, count in counts) == comb(n, 2)
    return sum(F(count, size - 1) for size, count in counts) / (n - 1)


def root(a, ka, b, kb):
    """All first pairs in the four-entry, exactly-two-ones part."""
    total = a + b + 2
    counts = within(a, ka, total) + within(b, kb, total)
    counts += [(total + 2, (a - ka) * (b - kb)),
               (total, ka * (b - kb) + kb * (a - ka)),
               (total - 2, ka * kb)]
    for n, k in ((a, ka), (b, kb)):
        counts.extend([(n + 5, 2 * (n - k)), (n + 3, 2 * k)])
    counts.append((6, 1))
    assert sum(count for _, count in counts) == comb(total, 2)
    return sum(F(count, size - 1) for size, count in counts) / (total - 1)


def ordinary_one_fresh(n, k):
    return (6*F(k, n+1) + 6*F(n-6-k, n+3)) / (n-1)


def root_one_fresh(a, ka, b, kb):
    total = a+b+2
    within_side = F(ka, total+1) + F(a-6-ka, total+3)
    across_sides = F(kb, total-1) + F(b-kb, total+1)
    return 6 * (within_side + across_sides + F(2, a+4)) / (total-1)


def post(n, fours, other_fours, spent):
    """After a free fourth in the designated triple, leaving the other intact."""
    total = 2*n + 2
    population = total + 4 + 12 * spent
    more = 2 * F(1, 3) if spent else 0  # the two even sixes after redemption
    inside = [(3 * F(1, 5) + more + root(n + 2, k, n, 3), weight)
              for k, weight in ((3, fours), (0, n - 3 - fours))]
    across = [(4 * F(1, 5) + more + ordinary(total, k), weight)
              for k, weight in ((6, other_fours), (3, n - 3 - other_fours))]
    single = 3 * F(1, 5) + more + ordinary(n + 3, 0) + ordinary(n + 1, 3)
    classes = inside + across + [(single, 2)]
    assert sum(w for _, w in classes) == total - 6
    double = 5 * F(1, 5) + more + ordinary(total - 2, 0)
    norm = F(60, (population + 4) * (population + 8))
    success = F(6 * (total - 6), population * (total - 1))
    both = F(18, population * (total - 1))
    mean = sum(v * w for v, w in classes) / (total - 6)
    direct = (fours * root_one_fresh(n+2, 3, n, 3)
              + (n-3-fours) * root_one_fresh(n+2, 0, n, 3)
              + other_fours * ordinary_one_fresh(total, 6)
              + (n-3-other_fours) * ordinary_one_fresh(total, 3)
              + 2 * ordinary_one_fresh(n+3, 0))
    reached = (F(fours, total+1) + F(other_fours, total-1))
    reached_then_double = (F(fours, (total+1)*(total+3))
                           + F(other_fours, (total-1)*(total+1)))
    return {
        'probability_this_only': success, 'probability_both': both,
        'probability_neither': 1 - 2*success - both,
        'D_given_this_only': mean * norm, 'D_and_this_only': mean * norm * success,
        'D_given_both': double * norm, 'D_and_both': double * norm * both,
        'D_given_inside': sum(v*w for v, w in inside) * norm / (n-3),
        'D_given_across': sum(v*w for v, w in across) * norm / (n-3),
        'D_given_raw': single * norm,
        'D_and_one_fresh_given_this_only': direct * norm / (total - 6),
        'linked_fourth_using_issue_given_this_only':
            F(36, (population+4)*(total-6)) * reached,
        'linked_fourth_using_issue_then_double_given_this_only':
            18 * norm * reached_then_double / (total-6),
    }


def sign_certificate():
    values = []
    for n in range(6, 17):
        total = 2*n + 2
        normalizer = (5*(2*n+1)**2*(2*n+3)**2*(2*n+5)*(2*n+7)*(n+4)*(n+6))
        delta = ordinary(total, 6) - ordinary(total, 3)
        delta -= root(n+2, 3, n, 3) - root(n+2, 0, n, 3)
        values.append(delta * normalizer)
    coefficients = []
    while values:
        coefficients.append(values[0])
        values = [right-left for left, right in zip(values, values[1:])]
    return coefficients


def private_counts():
    # The first two crosses give protected actual groups T3,B4,F6,G6.
    current = Counter({(((3, 0), (4, 0), (6, 0), (6, 0)), 0): 1})
    for rank in (1, 2, 3):
        following = Counter()
        for (groups, old_rank), ways in current.items():
            for i, j in combinations(range(len(groups)), 2):
                a, b = groups[i], groups[j]
                new_losses = (a[0] == 3) + (b[0] == 3)
                if new_losses > 1 or (old_rank and new_losses):
                    continue
                rest = [g for k, g in enumerate(groups) if k not in (i, j)]
                for n, mark in (a, b):
                    if n > 3:
                        rest.append((n - 1, 1 if new_losses else mark))
                rest.append((6, 2 if new_losses else 0))
                key = tuple(sorted(rest)), rank if new_losses else old_rank
                following[key] += a[0] * b[0] * ways
        current = following
    target = {(3, 4, 4, 6, 6, 6): 'U', (3, 4, 5, 5, 6, 6): 'V'}
    counts = defaultdict(Counter)
    for (groups, rank), ways in current.items():
        if rank and groups[0] == (3, 1):
            form = target.get(tuple(g[0] for g in groups))
            if form:
                previous_uses = 6 - next(n for n, role in groups if role == 2)
                counts[form][rank, previous_uses] += ways
    return counts


def shuffle(left_rank, right_rank, spent):
    length = 8 if spent else 3
    @cache
    def finish(i, j, first):
        if i == j == length:
            return (F(first == 1), F(first == 2))
        reached = int(i >= left_rank) + int(j >= right_rank)
        retirement_pairs = (int(i >= 7) + int(j >= 7)) if spent else 0
        redemptions = (int(i == 8) + int(j == 8)) if spent else 0
        population = 40 + 4*(i + j)
        main = population - 2*(reached + retirement_pairs) - 4*redemptions
        result = [F(0), F(0)]
        for side, taken, source in ((1, i, left_rank), (2, j, right_rank)):
            if taken == length:
                continue
            menu = 2 if spent and taken == 7 else main
            price = F(2, population * (menu - 1))
            order = first or (side if taken + 1 == source else 0)
            following = finish(i + (side == 1), j + (side == 2), order)
            for k in range(2):
                result[k] += price * following[k]
        return tuple(result)
    return finish(0, 0, 0)


def chronological(mode):
    spent = mode != 'intact_or_used'
    counts = defaultdict(Counter)
    for form, entries in private_counts().items():
        whole = {'U': 3, 'V': 2}[form]
        patterns = [whole-1, comb(whole, 2) + 2*whole*(whole-1), 3*whole*(whole-1)]
        for (rank, uses), ways in entries.items():
            if mode == 'retire_whole' and uses != 0:
                continue
            counts[form][rank] += ways * (patterns[uses] if spent else 1)
    print('preparation counts before common slot factor', dict(counts))
    weight = [F(0), F(0)]
    for a, b in product(counts['U'], counts['V']):
        ways = counts['U'][a] * counts['V'][b]
        for side, price in enumerate(shuffle(a, b, spent)):
            weight[side] += ways * price
    if spent:
        retire = prod([36, 30, 24, 18])**2
        weight = [w * retire for w in weight]
    print('probability of either assignment of U,V starting at 40', 2*sum(weight))
    print('U primary earlier given one of each', weight[0]/sum(weight))
    return weight[0] / sum(weight)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--pilot', action='store_true')
    args = parser.parse_args()
    if args.pilot:
        print(dict(private_counts()))
    else:
        print('positive forward differences from n=6:', *sign_certificate())
        for spent in (False, True):
            n = 43 if spent else 29
            print('arm size', n)
            u, v = post(n, 8, 4, spent), post(n, 4, 8, spent)
            for k in u:
                print(k, u[k], v[k])
            diff = u['D_given_this_only'] - v['D_given_this_only']
            print('U minus V, two-row D after f', diff)
            direct_gap = u['D_and_one_fresh_given_this_only'] - v['D_and_one_fresh_given_this_only']
            s = 2*n+2
            N = s + 4 + 12*spent
            assert direct_gap == F(-60*216*4, (N+4)*(N+8)*(s-6)*(s-1)*(s+1)*(s+3)*(s+5))
            print('U minus V with both issues used', direct_gap)
            for mode in (('retire_whole', 'retire_all') if spent else ('intact_or_used',)):
                print('prepared comparison', mode)
                p = chronological(mode)
                print('early minus late with chronological order hidden', (2*p - 1)*diff)
