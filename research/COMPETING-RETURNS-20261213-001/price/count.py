"""Exact finite averages for the 24-name part. All terminal bounds are analytic."""

from fractions import Fraction
from functools import lru_cache
from math import comb
import sys


F = Fraction


def rewards(pair_cost):
    values = [F(1), F(1)]
    for r in range(2, 7):
        terminal = pair_cost if r == 2 else 0
        values.append(max(
            ((2 * r - 2 * d) * values[r-1] + d * values[r-2] + 8 * terminal)
            / (2 * r + 8 - d) for d in (0, 2 * (r // 2))))
    return tuple(values)


V = rewards(F(0) if "--nonpairs" in sys.argv else F(1, 5))


def canonical(groups):
    # -6 denotes the untouched receipt, -1 the pure singleton. Positive
    # entries are charged supplier lists (even an exhausted list is kept).
    return tuple(sorted(tuple(sorted(part)) for part in groups))


@lru_cache(None)
def bound(parts, remaining, past_first, special):
    total = sum(abs(size) for part in parts for size in part)
    depleted = any(0 <= size <= 2 for part in parts for size in part)
    if not remaining or (past_first >= 2 and depleted):
        known = sum(V[size] for part in parts for size in part if size >= 0)
        return special + known + F(total - 8, 4) * V[6]

    result = F(0)
    for a, part in enumerate(parts):
        width = sum(abs(size) for size in part)
        for i, left in enumerate(part):
            for j in range(i, len(part)):
                right = part[j]
                if left == -6 or right == -6:
                    continue
                ways = comb(abs(left), 2) if i == j else abs(left * right)
                if not ways:
                    continue
                changed = list(part)
                for k in (i, j):
                    changed[k] -= 1 if changed[k] > 0 else -1
                changed = [size for k, size in enumerate(changed)
                           if not (part[k] == -1 and size == 0)]
                changed.append(6)
                groups = list(parts)
                groups[a] = changed
                result += F(width * ways, total * comb(width, 2)) * bound(
                    canonical(groups), remaining - 1, min(2, past_first + 1),
                    special)
    return result


@lru_cache(None)
def guarded_bound(buckets, remaining):
    # Three parity sums in ONE current menu. A safe cross between buckets
    # can divide it, so stop the exact average after such a cross.
    places = [(a, i, size) for a, group in enumerate(buckets)
              for i, size in enumerate(group)]
    total = sum(abs(size) for a, i, size in places)
    result = F(0)
    for j, (a, i, left) in enumerate(places):
        for b, k, right in places[j:]:
            if left == -6 or right == -6:
                continue
            ways = comb(abs(left), 2) if (a, i) == (b, k) else abs(left * right)
            if not ways:
                continue
            groups = [list(group) for group in buckets]
            for c, l in ((a, i), (b, k)):
                groups[c][l] -= 1 if groups[c][l] > 0 else -1
            groups = [[size for n, size in enumerate(group)
                       if not (buckets[c][n] == -1 and size == 0)]
                      for c, group in enumerate(groups)]
            groups[a].append(6)
            if a == b and remaining > 1 and all(
                    size < 0 or size >= 3 for group in groups for size in group):
                charge = guarded_bound(canonical(groups), remaining - 1)
            else:
                charge = bound(canonical([sum(groups, [])]), 0, 2, 1)
            result += F(ways, comb(total, 2)) * charge
    return result


def price(depth, guarded_depth):
    clean = ((36, ((-6, -1, 5), (5, 5, 6))),
             (60, ((-6, -1, 4, 5, 6), (6,))),
             (12, ((-6, 5, 5, 6), (6,))))
    guarded = ((30, ((-6, -1, 5), (4, 6), (6,))),
               (10, ((-6, -1, 3, 6), (6,), (6,))),
               (5, ((-6, 4, 6), (6,), (6,))))
    bill = F(108, 276)
    for ways, groups in clean:
        bill += F(ways, 276) * bound(canonical(groups), depth, 0, 0)
    for ways, groups in guarded:
        bill += F(ways, 276) * guarded_bound(canonical(groups), guarded_depth)
    return bill


if __name__ == "__main__":
    for depth, guarded_depth in ((2, 1), (4, 2), (8, 4), (10, 6)):
        result = price(depth, guarded_depth)
        print(depth, guarded_depth, result, float(result))
