#!/usr/bin/env python3
"""One-payment register and allocation checks for the single-hit release rule."""

import argparse
from collections import Counter
from fractions import Fraction
from itertools import combinations_with_replacement, count
from math import comb
from time import perf_counter

from finite import labeled_birth, labeled_menu


def words(sizes, labels):
    return tuple(frozenset(next(labels) for _ in range(size)) for size in sizes)


def physical_groups(parts):
    return {group for part in parts for group in part}


def tracked_step(collections, pair, fresh, restart=True):
    """Auxiliary register, optionally following only a preexisting collection."""
    untouched = []
    combined = []
    singly_hit = False
    released = []
    for collection in collections:
        updated = []
        joined = False
        for group in collection:
            rest = group.difference(pair)
            hits = len(group) - len(rest)
            if hits == 0:
                updated.append(group)
            elif hits == 1:
                joined = True
                singly_hit = True
                if len(rest) == 2:
                    released.append(rest)
                else:
                    updated.append(rest)
            # A double drops this group from the register.
        if joined:
            combined.extend(updated)
        elif updated:
            untouched.append(tuple(updated))
    if singly_hit:
        untouched.append(tuple(combined) + (fresh,))
    elif restart:
        untouched.append((fresh,))
    return tuple(untouched), tuple(released)


def flatten(collections):
    return {group for collection in collections for group in collection}


def rank_counts(groups):
    lengths = Counter(map(len, groups))
    return tuple(lengths[r] for r in range(3, 7))


def predicted_drift(sizes, s, population):
    """Independent paid-pair counting formula for a chosen collection."""
    x = Counter(sizes)
    m = sum(sizes)
    same_group = sum(comb(r, 2) * x[r] for r in range(3, 7))
    pay_at_least_one_group_once = m * (s - m) + comb(m, 2) - same_group
    by_choice = [0, 0, 0, pay_at_least_one_group_once]
    for r in range(3, 7):
        assignments = r * (s - r) * x[r]
        by_choice[r - 3] -= assignments + comb(r, 2) * x[r]
        if r > 3:
            by_choice[r - 4] += assignments
    price = Fraction(2, population * (s - 1))
    return [price * a for a in by_choice]


def residual_formula(sizes, s):
    """Exact difference between N-weighted drift and the common leading matrix."""
    x = Counter(sizes)
    leading = [-6*x[3]+8*x[4], -8*x[4]+10*x[5], -10*x[5]+12*x[6],
               3*x[3]+4*x[4]+5*x[5]-6*x[6]]
    left = [0, 0, 0, sum(sizes) * (s - sum(sizes))]
    for r in range(3, 7):
        k = r * (r - 1) * x[r]
        left[r - 3] += k
        if r > 3:
            left[r - 4] -= 2 * k
        left[3] -= k
    return leading, tuple(Fraction(u, s - 1) for u in left)


def check_config(sizes, extras):
    labels = count(1)
    chosen = words(sizes, labels)
    others = words((3,), labels)
    untracked = words((1,) * extras, labels)
    rivals = words((2, 6), labels)
    part = chosen + others + untracked
    parts = (part, (rivals[0],), (rivals[1],))
    s = sum(map(len, part))
    population = s + 8
    before = rank_counts(chosen)
    fresh = frozenset(range(-6, 0))
    baseline = [Fraction() for _ in range(4)]
    tried = Counter()
    mass = Fraction()
    for pair, price in labeled_menu(parts):
        after = labeled_birth(parts, pair, fresh)
        chosen_after, released = tracked_step((chosen,), pair, fresh, restart=False)
        full_after, full_released = tracked_step((chosen, others), pair, fresh)
        assert flatten(chosen_after) <= flatten(full_after) <= physical_groups(after)
        assert all(collection in after for collection in ((group,) for group in released + full_released))
        assert all(any(set(c) <= set(actual) for actual in after) for c in full_after)
        assert all(any(set(c) <= set(actual) for actual in after) for c in chosen_after)
        for previous_part in parts:
            if not set(pair).intersection(set().union(*previous_part)):
                assert previous_part in after
        updated = rank_counts(flatten(chosen_after))
        for i, (new, old) in enumerate(zip(updated, before)):
            baseline[i] += price * (new - old)
        mass += price
        hits = tuple((len(group), len(group.intersection(pair))) for group in chosen)
        applied = tuple(n for n, h in hits if h == 1)
        for r, h in hits:
            if h == 2:
                tried[f'double-{r}'] += 1
        if applied:
            tried['single-shortening'] += 1
            tried['released-pairs'] += applied.count(3)
        if pair == tuple(sorted(rivals[0])):
            tried['separate-pair'] += 1
            assert (fresh,) in after
        tried['all-paid-pairs'] += 1
    assert mass == 1
    assert baseline == predicted_drift(sizes, s, population)
    leading, residual = residual_formula(sizes, s)
    assert [population*x - y for x, y in zip(baseline, leading)] == list(residual)
    outside = s - sum(sizes)
    assert sum(map(abs, residual)) <= 40 + 2 * outside
    return tried


def check_mutant():
    """A double misclassified as two successive singles releases a false pair."""
    labels = count(1)
    four, six = words((4, 6), labels)
    pay = tuple(sorted(four))[:2]
    fresh = frozenset(range(-6, 0))
    # Shortening a tracked group by one twice falsely classifies 4 -> 3 -> 2
    # as pair release. Its successor is the sibling kernel on this payment.
    false_pair = four.difference(pay)
    actual = labeled_birth(((four, six),), pay, fresh)
    mutant = labeled_birth(((four, six),), pay, fresh, release_doubles=True)
    assert (false_pair,) not in actual and (false_pair,) in mutant
    assert all(frozenset({name}) in physical_groups(actual) for name in false_pair)
    assert tuple(sorted(sum(map(len, part)) for part in actual)) == (14,)
    assert tuple(sorted(sum(map(len, part)) for part in mutant)) == (2, 12)
    print('double-four masking control', 'actual (14,)', 'false (2,12)')
    left, right = words((3, 3), labels)
    double = tuple(sorted(left))[:2]
    actual = labeled_birth(((left, right),), double, fresh)
    assert len(actual) == 1 and left.difference(double) in actual[0]
    double_register, releases = tracked_step(((left, right),), double, fresh, restart=False)
    assert double_register == ((right,),) and not releases
    print('double-three leaves a single name in the continuing part')
    pair = min(left), min(right)
    actual = labeled_birth(((left, right),), pair, fresh)
    assert (left.difference(pair),) in actual and (right.difference(pair),) in actual
    assert (fresh,) in actual
    two = left.difference(pair)
    restarted = labeled_birth(((two,),), tuple(two), fresh)
    more = frozenset(range(-12, -6))
    ten = labeled_birth(restarted, tuple(sorted(fresh))[:2], more)
    assert restarted == ((fresh,),)
    assert len(ten) == 1 and tuple(map(len, ten[0])) == (4, 6)
    print('two singles release two pairs; separate pair restarts as six then ten')


def check_covering():
    """Cover two protected groups of equal total under outside and cross payments."""
    protected = frozenset(range(1, 10))
    reserve = (frozenset(range(10, 13)), frozenset(range(13, 19)))
    left = (frozenset(range(1, 4)), frozenset(range(4, 10))) + reserve
    right = (frozenset(range(1, 5)), frozenset(range(5, 10))) + reserve
    fresh = frozenset(range(-6, 0))

    def cover(parts):
        return sorted((sum(map(len, p)) - sum(len(g - protected) for g in p),
                       sorted(tuple(sorted(g - protected)) for g in p if g - protected))
                      for p in parts)

    assert cover((left,)) == cover((right,))
    for pay in ((10, 11), (10, 13), (13, 14)):
        assert cover(labeled_birth((left,), pay, fresh)) == cover(labeled_birth((right,), pay, fresh))
    covered_crosses = 0
    for payer in range(10, 19):
        outcomes = set()
        for part in (left, right):
            for group in part:
                if group <= protected and len(group) >= 4:
                    for name in group:
                        result = labeled_birth((part,), (name, payer), fresh)
                        outcomes.add(tuple((total, tuple(outside)) for total, outside in cover(result)))
                        covered_crosses += 1
        assert len(outcomes) == 1
    print('covering control', 3, 'outside pairs and', covered_crosses, 'protected-outside pairs')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--pilot', action='store_true')
    args = parser.parse_args()
    started = perf_counter()
    check_mutant()
    check_covering()
    inventory = Counter()
    maximum_groups = 2 if args.pilot else 4
    extras_to_check = (0, 1) if args.pilot else (0, 1, 3, 8)
    for groups in range(maximum_groups + 1):
        for sizes in combinations_with_replacement(range(3, 7), groups):
            for extras in extras_to_check:
                inventory.update(check_config(sizes, extras))
                inventory['configurations'] += 1
    print(dict(sorted(inventory.items())))
    print('seconds', perf_counter() - started)


if __name__ == '__main__':
    main()
