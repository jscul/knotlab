"""Exact ranks for the old aligned physical-role population and written-knot steps."""

from array import array
from bisect import bisect_right
from collections import defaultdict, deque
from itertools import combinations
from math import comb, isqrt


def unordered(rank):
    right = (1 + isqrt(1 + 8*rank)) // 2
    return rank - comb(right, 2), right


def masks(pins):
    zero = one = 0
    for name, sign in pins:
        if sign:
            one |= 1 << name
        else:
            zero |= 1 << name
    return zero, one


class RankFrame:
    """One rank per unordered member pair in each normalized public-name bin."""

    def __init__(self, parents, variants):
        public = defaultdict(lambda: array("I"))
        shapes = {}
        self.shape_ids = array("I")
        self.shape_masks = []
        self.parent_ids = array("I")
        for i, variant in enumerate(variants):
            if variant.held_output != 0:
                raise ValueError("The enrolled aligned frame requires normalized exports of zero")
            self.parent_ids.append(variant.parent)
            key = variant.pins
            shape = shapes.get(key)
            if shape is None:
                shape = len(self.shape_masks)
                shapes[key] = shape
                zero, one = masks(key)
                self.shape_masks.append((zero | one, zero, one))
            self.shape_ids.append(shape)
            for name, sign in key:
                if name in parents[variant.parent].public:
                    public[name, sign].append(i)
        self.cuts = tuple(sum(1 << cut for cut in p.cuts) for p in parents)
        self.hidden = tuple(tuple(hidden for leaf in p.leaves for _, hidden in leaf.feeds) for p in parents)
        self.keys = []
        self.members = []
        self.ends = []
        total = 0
        for key, members in sorted(public.items()):
            count = len(members)
            if count < 2:
                continue
            total += comb(count, 2)
            self.keys.append(key)
            self.members.append(members)
            self.ends.append(total)
        self.total = total

    def unrank(self, rank):
        ix = bisect_right(self.ends, rank)
        first = 0 if ix == 0 else self.ends[ix-1]
        left, right = unordered(rank-first)
        members = self.members[ix]
        return self.keys[ix], members[left], members[right]


class OldSteps:
    def __init__(self, base, n):
        self.n = n
        self.unreachable = n+1  # A shortest reachable row uses at most n-1 pairs.
        held = [set() for _ in range(n)]
        for knot in base:
            for p, q in combinations(knot, 2):
                held[p].add(q)
                held[q].add(p)
        self.neighbors = tuple(tuple(sorted(row)) for row in held)
        self.by_blocked_name = {}
        self.base = self.board(None)

    def board(self, absent):
        if absent not in self.by_blocked_name:
            self.by_blocked_name[absent] = tuple(self.from_name(p, absent) for p in range(self.n))
        return self.by_blocked_name[absent]

    def from_name(self, first, absent):
        result = [self.unreachable] * self.n
        if first == absent:
            return tuple(result)
        result[first] = 0
        queue = deque([first])
        while queue:
            p = queue.popleft()
            for q in self.neighbors[p]:
                if q != absent and result[q] == self.unreachable:
                    result[q] = result[p] + 1
                    queue.append(q)
        return tuple(result)

    def profile(self, left, right, absent=None):
        board = self.board(absent)
        return tuple(tuple(self.external(board[p][q]) for q in right) for p in left)

    def minimum(self, left, right, absent=None):
        board = self.base if absent is None else self.board(absent)
        return self.external(min(board[p][q] for p in left for q in right))

    def external(self, value):
        return None if value == self.unreachable else value


BUCKETS = ("0", "1", "2", "3", "4+", "unreachable")


def bucket(value):
    if value is None:
        return "unreachable"
    return "4+" if value >= 4 else str(value)
