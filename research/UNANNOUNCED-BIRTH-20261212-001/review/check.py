"""Independent exact backwards checks on all group weights, including constant remainders."""

import argparse
from itertools import product


def vectors(sizes):
    return product(*(range(s + 1) for s in sizes))


def write(old, sizes, left, right):
    remaining = list(sizes)
    remaining[left] -= 1
    remaining[right] -= 1
    next_sizes = (*remaining, 6)
    following = {}
    for row in vectors(next_sizes):
        w = row[-1]
        if not 0 < w < 6:
            following[row] = 0
            continue
        mask = None
        for first in (0, 1):
            second = 1 ^ (w % 2) ^ first
            parent = list(row[:-1])
            parent[left] += first
            parent[right] += second
            entry = old[tuple(parent)]
            mask = entry if mask is None else mask & entry
        following[row] = mask
    return following, next_sizes


def fresh(pilot):
    rows = {(w,): (1 << (w % 2)) if 0 < w < 6 else 0 for w in range(7)}
    sizes = (6,)
    pairs = [(0, 0), (0, 1), (1, 2), (1, 3), (1, 4), (1, 1)]
    for j, pair in enumerate(pairs[:2] if pilot else pairs):
        rows, sizes = write(rows, sizes, *pair)
        for weights, mask in rows.items():
            q = (sum(weights) + j + 1) % 2
            p, d = weights[:2]
            good = q == 1 or 0 < p < sizes[0]
            good &= all(0 < w < s for w, s in zip(weights[2:], sizes[2:]))
            if j < 5:
                good &= 0 < d < sizes[1]
            else:
                good &= weights[-1] % 2 == 0
            assert mask == ((1 << q) if good else 0), (j, weights, mask)
    return len(rows)


def three():
    even = {(0, 0), (1, 1)}
    odd = {(0, 1), (1, 0)}
    tables = [set(), *({pair} for pair in sorted(even | odd)), even, odd]

    def mask(r, t):
        return sum(1 << i for i, table in enumerate(tables) if (r, t) in table)

    sizes = (6, 6)
    rows = {(r, t): mask(r % 2, t % 2) if 0 < r < 6 and 0 < t < 6 else 0
            for r, t in vectors(sizes)}
    for pair in [(1, 1), (0, 0), (0, 0)]:
        rows, sizes = write(rows, sizes, *pair)
    for (r, t, u, v, w), observed in rows.items():
        good = all(0 < z < 6 for z in (u, v, w))
        good &= 0 < t < 4 or u % 2 == 0
        good &= r == 1 or v % 2 == 0 or w % 2 == 0
        expected = mask((r + v + w) % 2, (t + u + 1) % 2) if good else 0
        assert observed == expected
    return len(rows), len(tables)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    print("fresh-six terminal weight vectors", fresh(args.pilot))
    if not args.pilot:
        print("three-birth vectors and initial tables", *three())
