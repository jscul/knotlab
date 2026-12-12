"""Pair permissions on a fixed-parity missing list. Rows and flips are bit masks."""
from fractions import Fraction
from itertools import combinations
from math import gcd


def pair_masks(n):
    return [(1 << i) | (1 << j) for i, j in combinations(range(n), 2)]


def projected_count(rows, remove):
    """Forget the places in remove, retaining all other places jointly."""
    return len({x & ~remove for x in rows})


def bounds(m, a, b):
    """Bounds on complete four-word sets given the two counts of paired words."""
    if not 0 <= min(a, b) <= max(a, b) <= m // 2:
        raise ValueError("Need two counts of disjoint matched pairs")
    low = max(0, (2 * max(a, b) + min(a, b) - m + 1) // 2)
    high = min(a, b) // 2
    if low > high:
        raise ValueError("The counts cannot come from the same table")
    return low, high


class MeetingTable:
    """One table at a common setting. An empty list gives zero witnesses."""
    def __init__(self, n, rows):
        self.n = n
        self.rows = frozenset(rows)
        if any(x < 0 or x >= (1 << n) for x in self.rows):
            raise ValueError("Word outside table")
        if len({x.bit_count() % 2 for x in self.rows}) > 1:
            raise ValueError("Separate the two total parities before using this test")
        mask = (1 << n) - 1
        self.paired = n > 4 and all(x ^ mask in self.rows for x in self.rows)
        self.count = {i: len(self.rows) - projected_count(self.rows, i)
                      for i in pair_masks(n)}

    def interval(self, i, j):
        """Complementation pairs distinct orbits when an outside letter remains."""
        if i & j:
            raise ValueError("The two pairs must be disjoint")
        lo, hi = bounds(len(self.rows), self.count[i], self.count[j])
        return (lo + lo%2, hi - hi%2) if self.paired else (lo, hi)

    def predict(self, i, j):
        """False denotes no post-birth offer, None requires joint inspection."""
        lo, hi = self.interval(i, j)
        return True if lo else False if hi == 0 else None

    def simultaneous(self, i, j):
        """Return exact counts by parity of the spent inputs, once per orbit."""
        if i & j or i not in self.count or j not in self.count:
            raise ValueError("Need two disjoint pairs")
        counts = [0, 0]
        for x in self.rows:
            if x & (i & -i) or x & (j & -j):
                continue
            if x ^ i in self.rows and x ^ j in self.rows and x ^ i ^ j in self.rows:
                counts[(x & i).bit_count() % 2] += 1
        return tuple(counts)


def split_rank(n, support, side):
    """Ordinary rational rank by integer row elimination, plus projection quotient."""
    rest = ((1 << n) - 1) ^ side
    a, b = [{x & s for x in support} for s in (side, rest)]
    if not support:
        return 0, None
    pivots = {}
    for x in sorted(a):
        row = [int((x | y) in support) for y in sorted(b)]
        for j in range(len(row)):
            if not row[j]:
                continue
            if j not in pivots:
                pivots[j] = row
                break
            p = pivots[j]
            row = [p[j]*u - row[j]*v for u, v in zip(row, p)]
            g = gcd(*row)
            if g > 1:
                row = [v // g for v in row]
    return len(pivots), Fraction(len(a) * len(b), len(support))
