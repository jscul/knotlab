"""Finite word counts for uniform groups, linear readings, and a fixed total."""

import argparse
from fractions import Fraction
from functools import cache
from itertools import combinations, combinations_with_replacement, product
import json
from math import gcd
import resource
import sys
from time import perf_counter


def reduce_counts(h):
    d = gcd(*h)
    return tuple(x // d for x in h)


def reading(word, masks):
    return sum(((word & mask).bit_count() % 2) << i for i, mask in enumerate(masks))


@cache
def affine_rank(support):
    pivots = {}
    for y in support[1:]:
        vector = support[0] ^ y
        while vector:
            high = vector.bit_length() - 1
            if high not in pivots:
                pivots[high] = vector
                break
            vector ^= pivots[high]
    return len(pivots)


def local_tables(max_n, max_r):
    patterns = set()
    raw = 0
    for n in range(1, max_n + 1):
        words = range(2**n)
        for r in range(1, max_r + 1):
            for masks in product(words, repeat=r):
                ys = [reading(w, masks) for w in words]
                whole = [ys.count(y) for y in range(2**r)]
                image = tuple(sorted(set(ys)))
                for size in range(min(2, len(words) - 1) + 1):
                    for holes in combinations(words, size):
                        h = list(whole)
                        for w in holes:
                            h[ys[w]] -= 1
                        raw += 1
                        patterns.add((image, reduce_counts(h)))
    sparse = 0
    for image, h in patterns:
        support = tuple(i for i in image if h[i])
        e = affine_rank(image)
        if support == image:
            assert min(h[i] for i in image) * 3**e >= sum(h)
        elif len(support) > 1:
            sparse += 1
            for witness in support:
                for mask in range(1, len(h)):
                    plane = [i for i in image if (mask & (i ^ witness)).bit_count() % 2 == 0]
                    if len(plane) == 2**(e - 1) and min(h[i] for i in plane) * 3**(e-1) >= sum(h):
                        break
                else:
                    raise AssertionError((image, h, witness))
    return dict(raw=raw, distinct=len(patterns), sparse_nonconstant=sparse)


def mixed_tables(widths, r, with_total):
    tables = {}
    for n in widths:
        words = range(2**n) if n == 1 else range(1, 2**n - 1)
        for masks in product(range(2**n), repeat=r):
            rows = masks + ((2**n-1,) if with_total else ())
            hist = [0] * (2**len(rows))
            for w in words:
                hist[reading(w, rows)] += 1
            tables.setdefault(reduce_counts(hist), (n, masks))
    return tables


def convolve(a, b):
    return tuple(sum(x * b[k ^ j] for j, x in enumerate(a)) for k in range(len(a)))


def products(widths, r, with_total, depth):
    tables = mixed_tables(widths, r, with_total)
    minimum = Fraction(1)
    example = None
    cases = 0
    for group_tables in combinations_with_replacement(tables, depth):
        h = group_tables[0]
        for g in group_tables[1:]:
            h = convolve(h, g)
        support = tuple(y for y, count in enumerate(h) if count)
        d = affine_rank(support)
        assert min(h[y] for y in support) * 3**d >= sum(h)
        if with_total:
            for parity in (0, 1):
                part = [i for i in support if i >> r == parity]
                if not part:
                    continue
                d0 = sum(h[i] for i in part)
                atom = min(h[i] for i in part)
                assert atom * 3**(r + 1) >= d0
                if atom * minimum.denominator < minimum.numerator * d0:
                    minimum = Fraction(atom, d0)
                    example = dict(groups=[tables[g] for g in group_tables],
                                   total=parity, hist=h)
        else:
            atom = min(h[y] for y in support)
            if atom * minimum.denominator < minimum.numerator * sum(h):
                minimum = Fraction(atom, sum(h))
                example = dict(groups=[tables[g] for g in group_tables], hist=h)
        cases += 1
    return dict(readings=r, fixed_total=with_total, factors=depth,
                distinct_factor_tables=len(tables), cases=cases,
                minimum=str(minimum), example=example)


def sharp_triples(r):
    allowed = range(1, 7)
    total = 0
    rare = 0
    rare_parity = [0, 0]
    for row in product(allowed, repeat=r):
        total += 1
        if all((x & 3).bit_count() % 2 == 0 for x in row):
            rare += 1
            rare_parity[sum(x.bit_count() for x in row) % 2] += 1
    assert Fraction(rare, total) == Fraction(1, 3**r)
    return dict(readings=r, words=total, rare=rare, rare_counts_by_total=rare_parity)


def prepared(k):
    # A balancing singleton makes each displayed input extend to either fixed total.
    shared = sum(not (w & 1 and w >> 1) for w in range(2**(k+1)))
    disjoint = sum(all((w >> (2*i)) & 3 != 3 for i in range(k)) for w in range(2**(2*k)))
    projected = set()
    for x, hidden in product(range(2**k), repeat=2):
        previous = 0
        for i in range(k):
            s = (hidden >> i) & 1
            if s != (previous | ((x >> i) & 1)):
                break
            previous = s
        else:
            if previous:
                projected.add(x)
    assert shared == 2**k + 1 and disjoint == 3**k
    assert projected == set(range(1, 2**k))
    return dict(k=k, shared=str(Fraction(shared, 2**(k+1))),
                disjoint=str(Fraction(disjoint, 2**(2*k))),
                projected_loss=str(Fraction(1, 2**k)))


def scope_limits():
    def first_even_at_even_total(words):
        pairs = [(a, b) for a, b in product(words, repeat=2)
                 if (a.bit_count() + b.bit_count()) % 2 == 0]
        return Fraction(sum(a.bit_count() % 2 == 0 for a, _ in pairs), len(pairs))

    # These two holes are in the SAME parity class, unlike constants at odd size.
    general_two_holes = [w for w in range(8) if w not in (0, 3)]
    weak = first_even_at_even_total(general_two_holes)
    mixed = first_even_at_even_total(range(1, 15))
    assert (weak, mixed) == (Fraction(1, 5), Fraction(9, 25))
    doubled = [sum(w.bit_count() for w in row) % 2 for row in product((1, 2), repeat=2)]
    assert set(doubled) == {0}
    return dict(two_general_factors=str(weak), two_mixed_fours=str(mixed),
                total_counts_for_two_mixed_pairs=[doubled.count(i) for i in (0, 1)])


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--pilot', action='store_true')
    options = parser.parse_args()
    cap = 1024**3
    resource.setrlimit(resource.RLIMIT_AS, (cap, cap))
    start = perf_counter()
    if options.pilot:
        local = local_tables(3, 2)
        tests = [products((1, 2, 3), 1, True, 2)]
        sharp = sharp_triples(3)
        rivals = [prepared(2)]
    else:
        local = local_tables(4, 3)
        tests = [products((1, 2, 3, 4), r, False, 2) for r in (1, 2, 3)]
        tests += [products((1, 2, 3, 4, 5), r, True, 2) for r in (1, 2)]
        tests += [products((1, 2, 3, 4), r, True, 3) for r in (1, 2)]
        sharp = sharp_triples(6)
        rivals = [prepared(k) for k in (2, 4, 6)]
    print(json.dumps(dict(local=local, products=tests, sharp=sharp, rivals=rivals,
                          scope_limits=scope_limits()), indent=2))
    print(f'{perf_counter() - start:.4f} seconds; peak RSS {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss} KiB',
          file=sys.stderr)
