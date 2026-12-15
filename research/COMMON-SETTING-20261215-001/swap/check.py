"""Literal joins and quartet counts for the two-payment false division."""

import argparse
import json
from itertools import combinations


def join(allowed, size, i, j):
    """Direct existential join on two living names, using the seed allowed words."""
    survivors = [k for k in range(size) if k not in (i, j)]
    fresh = {pair: tuple(u for u in range(64)
                         if ((u.bit_count() + pair.bit_count()) % 2 == 1)
                         or (pair, u) in ((0, 0), (3, 63))) for pair in range(4)}
    result = set()
    for old in allowed:
        rem = sum(((old >> k) & 1) << bit for bit, k in enumerate(survivors))
        pair = ((old >> i) & 1) | (((old >> j) & 1) << 1)
        result.update(rem | (u << (size - 2)) for u in fresh[pair])
    return result


def counts(missing, p, q):
    left = (1 << p[0]) | (1 << p[1])
    right = (1 << q[0]) | (1 << q[1])
    by_unequal = [0, 0, 0]
    for w in missing:
        if w ^ left in missing and w ^ right in missing and w ^ left ^ right not in missing:
            a = ((w >> p[0]) ^ (w >> p[1])) & 1
            b = ((w >> q[0]) ^ (w >> q[1])) & 1
            by_unequal[a + b] += 1
    return by_unequal


def main(pilot):
    seed = {w for w in range(256) if w.bit_count() % 2 == 1 or w in (0, 255)}
    assert len(seed) == 130
    m0 = set(range(256)) - seed
    result = {'seed_disjoint_by_number_unequal': counts(m0, (0, 1), (2, 3)),
              'seed_overlap_by_number_unequal': counts(m0, (0, 1), (0, 2))}
    assert result['seed_disjoint_by_number_unequal'] == [2, 0, 0]
    assert result['seed_overlap_by_number_unequal'] == [0, 0, 2]
    if not pilot:
        first = join(seed, 8, 0, 1)
        second = join(first, 12, 0, 1)
        missing = set(range(1 << 16)) - second
        expected = set()
        for w in range(1 << 16):
            d, u, v = w & 15, (w >> 4) & 63, w >> 10
            if (0 < u < 63 and 0 < v < 63 and w.bit_count() % 2 == 0
                    and (d not in (0, 15) or u.bit_count() % 2 == 0 or v.bit_count() % 2 == 0)):
                expected.add(w)
        assert missing == expected
        result['two_birth_missing'] = len(missing)
        a, b, u, v = 0, 1, 4, 10
        pairings = [((a, b), (u, v)), ((a, u), (b, v)), ((a, v), (b, u))]
        quartet = [counts(missing, *pairs) for pairs in pairings]
        assert [bool(n[2]) for n in quartet] == [False, True, True]
        assert all(n[1] + n[2] > 0 for n in quartet)
        result['star_pairings_by_number_unequal'] = quartet
        singles = sum(any((w ^ ((1 << i) | (1 << j))) in missing
                          and ((w >> i) ^ (w >> j)) & 1 for w in missing)
                      for i, j in combinations(range(16), 2))
        assert singles == 120
        result['genuine_single_swap_pairs'] = singles
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot', action='store_true', help='use just the seed')
    main(parser.parse_args().pilot)
