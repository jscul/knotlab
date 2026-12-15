#!/usr/bin/env python3
"""Independent exact replay of the single-hit release and sibling kernels."""

import argparse
from collections import Counter, defaultdict
from decimal import Decimal, localcontext
from fractions import Fraction
from itertools import combinations, combinations_with_replacement
from math import comb
from time import perf_counter
from typing import NamedTuple


WITHIN = ((1, 2), (3, 4))
CROSS = ((1, 2), (3, 9))
A = CROSS + ((4, 10), (5, 11))
B = CROSS + ((4, 15), (10, 21))


def labeled_birth(parts, pair, fresh, release_doubles=False):
    """A literal update using each current name, with fresh names supplied by the caller."""
    payers = set(pair)
    out = []
    for part in parts:
        if payers <= set().union(*part):
            current = []
            for group in part:
                remainder = group - payers
                hit = len(group) - len(remainder)
                if len(remainder) == 2 and (hit == 1 or (hit == 2 and release_doubles)):
                    out.append((remainder,))
                elif len(remainder) == 2 and hit == 2:
                    current.extend(frozenset({name}) for name in sorted(remainder))
                elif remainder:
                    current.append(remainder)
            out.append(tuple(current) + (fresh,))
        else:
            out.append(part)
    assert sum(map(len, (group for part in parts for group in part))) + 4 == sum(
        map(len, (group for part in out for group in part))
    )
    return tuple(out)


def labeled_path(path, release_doubles):
    parts = ((frozenset(range(1, 9)),),)
    for j, pair in enumerate(path):
        fresh = frozenset(range(9 + 6 * j, 15 + 6 * j))
        parts = labeled_birth(parts, pair, fresh, release_doubles)
    return parts


def labeled_menu(parts):
    population = sum(len(group) for part in parts for group in part)
    for part in parts:
        names = sorted(set().union(*part))
        price = Fraction(2, population * (len(names) - 1))
        for pair in combinations(names, 2):
            yield pair, price


def literal_diagnostic(parts, release_doubles):
    population = sum(len(group) for part in parts for group in part)
    fresh = frozenset(range(-6, 0))
    sizes = Counter()
    answer = Fraction()
    menu_mass = Fraction()
    for pair, price in labeled_menu(parts):
        successor = labeled_birth(parts, pair, fresh, release_doubles)
        acting = next(part for part in successor if fresh in part)
        size = sum(map(len, acting))
        sizes[size] += 1
        answer += price * Fraction(30, (population + 4) * (size - 1))
        menu_mass += price
    assert menu_mass == 1
    return sizes, answer


class Transition(NamedTuple):
    state: tuple
    old_paid: int
    issue_part_size: int
    mass: Fraction


def canonical(parts):
    return tuple(sorted(tuple(sorted(part)) for part in parts))


def mark_opening(parts):
    return canonical(tuple((len(group), True) for group in part) for part in parts)


def kernel(state, release_doubles):
    """Price pair types without ever identifying a name across observations."""
    population = sum(size for part in state for size, _ in part)
    for active, copies in Counter(state).items():
        size = sum(count for count, _ in active)
        other = list(state)
        other.remove(active)
        cost = Fraction(2 * copies, population * (size - 1))
        for i, j in combinations_with_replacement(range(len(active)), 2):
            a, a_old = active[i]
            b, b_old = active[j]
            choices = comb(a, 2) if i == j else a * b
            if not choices:
                continue
            branch = other.copy()
            main = [(6, False)]
            for k, (count, old) in enumerate(active):
                hits = (k == i) + (k == j)
                remain = count - hits
                if remain == 2 and (hits == 1 or (hits == 2 and release_doubles)):
                    branch.append(((remain, old),))
                elif remain == 2 and hits == 2:
                    main.extend([(1, old), (1, old)])
                elif remain:
                    main.append((remain, old))
            branch.append(tuple(main))
            yield Transition(canonical(branch), a_old + b_old, sum(x for x, _ in main), cost * choices)


def undivided(parts):
    return tuple(sorted(sum(len(group) for group in part) for part in parts))


def reachable(release_doubles):
    """Enumerate every anonymous opening through the two ranks of interest."""
    dist = {(((8, False),),): Fraction(1)}
    for j in range(1, 5):
        after = defaultdict(Fraction)
        for state, weight in dist.items():
            menu = tuple(kernel(state, release_doubles))
            assert sum(move.mass for move in menu) == 1
            for move in menu:
                after[move.state] += weight * move.mass
        assert sum(after.values()) == 1
        dist = after
        if j in (2, 4):
            paths = (('within', WITHIN), ('cross', CROSS)) if j == 2 else (('A', A), ('B', B))
            print('rank', j, 'reachable states', len(dist),
                  'single part probability', sum(mass for state, mass in dist.items() if len(state) == 1))
            for label, path in paths:
                parts = labeled_path(path, release_doubles)
                state = canonical(tuple((len(group), False) for group in part) for part in parts)
                print(label, 'anonymous state probability', dist[state])


def conditioned(parts, gap, release_doubles, pilot=False):
    population = sum(len(group) for part in parts for group in part)
    dist = {mark_opening(parts): Fraction(1)}
    counts = []
    for j in range(gap):
        after = defaultdict(Fraction)
        for state, weight in dist.items():
            old = sum(size for part in state for size, is_old in part if is_old)
            total = Fraction()
            for successor, spent, _, chance in kernel(state, release_doubles):
                total += chance
                if (pilot and spent == 2) or (not pilot and old - spent <= 2 * (gap - j - 1)):
                    after[successor] += weight * chance
            assert total == 1
        dist = after
        counts.append(len(dist))
    prob_e = sum(dist.values())
    if pilot:
        return prob_e, None, counts
    assert prob_e > 0
    joined = Fraction()
    for state, weight in dist.items():
        assert not any(old for part in state for _, old in part)
        total = Fraction()
        for _, _, size, chance in kernel(state, release_doubles):
            total += chance
            joined += weight * chance * Fraction(30, (population + 4 * (gap + 1)) * (size - 1))
        assert total == 1
    return prob_e, joined / prob_e, counts


def information(weight, p, q):
    def entropy(prob):
        x = Decimal(prob.numerator) / Decimal(prob.denominator)
        return -(x * x.ln() + (1 - x) * (1 - x).ln()) / Decimal(2).ln()
    with localcontext() as context:
        context.prec = 55
        z = Decimal(weight.numerator) / Decimal(weight.denominator)
        return entropy(weight * p + (1 - weight) * q) - z * entropy(p) - (1 - z) * entropy(q)


def display_rank_two(release_doubles, pilot):
    within = labeled_path(WITHIN, release_doubles)
    cross = labeled_path(CROSS, release_doubles)
    assert undivided(within) == undivided(cross) == (16,)
    assert mark_opening(within) == (((4, True), (6, True), (6, True)),)
    assert mark_opening(cross) == (((5, True), (5, True), (6, True)),)
    assert Fraction(comb(6, 2) * 2, comb(12, 2)) == Fraction(5, 11)
    for tag, parts in [('within', within), ('cross', cross)]:
        sizes, d = literal_diagnostic(parts, release_doubles)
        print(tag, 'next issue part sizes', dict(sorted(sizes.items())), 'P(D)', d)
    for gap in ((3,) if pilot else (8, 9)):
        e_a, d_a, counts_a = conditioned(within, gap, release_doubles, pilot)
        e_b, d_b, counts_b = conditioned(cross, gap, release_doubles, pilot)
        share = 5 * e_a / (5 * e_a + 6 * e_b)
        print('rank 2 gap', gap, 'pilot' if pilot else 'complete')
        print('within', counts_a, 'retained probability', e_a, 'P(D|E)', d_a)
        print('cross', counts_b, 'retained probability', e_b, 'P(D|E)', d_b)
        if not pilot:
            print('P(within|E)', share, 'difference', d_a - d_b, 'bits', information(share, d_a, d_b))


def display_rank_four(release_doubles, pilot):
    for tag, path, want in [('A', A, (3, 3, 6, 6, 6)), ('B', B, (4, 4, 5, 5, 6))]:
        parts = labeled_path(path, release_doubles)
        assert undivided(parts) == (24,)
        assert tuple(size for size, old in mark_opening(parts)[0]) == want
        sizes, d = literal_diagnostic(parts, release_doubles)
        print(tag, 'next issue part sizes', dict(sorted(sizes.items())), 'P(D)', d)
        gap = 3 if pilot else 12
        e, d, counts = conditioned(parts, gap, release_doubles, pilot)
        print(tag, 'rank 4 gap', gap, counts, 'retained probability', e, 'P(D|E)', d)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--pilot', action='store_true')
    opts = parser.parse_args()
    started = perf_counter()
    for release_doubles in (False, True):
        print('SIBLING' if release_doubles else 'SINGLE-HIT RELEASE')
        reachable(release_doubles)
        display_rank_two(release_doubles, opts.pilot)
        display_rank_four(release_doubles, opts.pilot)
    print('seconds', perf_counter() - started)


if __name__ == '__main__':
    main()
