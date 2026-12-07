"""Directed costs, shortest-route tests, and complete-panel compatibility."""

from collections import defaultdict, deque
from functools import lru_cache
from heapq import heappop, heappush
from itertools import combinations
from math import inf


def members(bits):
    while bits:
        one = bits & -bits
        yield one.bit_length() - 1
        bits ^= one


def mask(names):
    return sum(1 << v for v in set(names))


def cyclic_classes(triples):
    """Propagate one choice of classes across knots sharing a physical pair."""
    by_pair = defaultdict(list)
    for i, row in enumerate(triples):
        for pair in combinations(row, 2):
            by_pair[pair].append(i)
    colors = dict(zip(triples[0], range(3), strict=True))
    queued = {0}
    queue = deque([0])
    while queue:
        row = triples[queue.popleft()]
        unseen = [v for v in row if v not in colors]
        if unseen:
            assert len(unseen) == 1
            used = {colors[v] for v in row if v in colors}
            assert len(used) == 2
            colors[unseen[0]] = 3 - sum(used)
        assert {colors[v] for v in row} == {0, 1, 2}
        for pair in combinations(row, 2):
            for i in by_pair[pair]:
                if i not in queued:
                    queued.add(i)
                    queue.append(i)
    if len(queued) != len(triples):
        raise ValueError("The written knots must be connected through shared pairs")
    return colors


def weighted_distances(adjacency, start, forbidden=None):
    distance = [inf] * len(adjacency)
    if start == forbidden:
        return distance
    distance[start] = 0
    pending = [(0, start)]
    while pending:
        cost, at = heappop(pending)
        if cost != distance[at]:
            continue
        for vertex, length in adjacency[at]:
            extended = cost + length
            if vertex != forbidden and extended < distance[vertex]:
                distance[vertex] = extended
                heappush(pending, (extended, vertex))
    return distance


class Routes:
    """The caller supplies the whole lower, with dense, zero-based physical names."""

    def __init__(self, knots):
        rows = tuple(sorted(tuple(sorted(row)) for row in knots))
        if not rows or any(len(set(row)) != 3 for row in rows):
            raise ValueError("Expected a nonempty lower of ternary knots")
        self.colors = cyclic_classes(rows)
        self.size = len(self.colors)
        assert set(self.colors) == set(range(self.size))
        pairs = {pair for row in rows for pair in combinations(row, 2)}
        adjacency = [[] for _ in range(self.size)]
        predecessors = [[] for _ in range(self.size)]
        for u, v in sorted(pairs):
            forward = (self.colors[v] - self.colors[u]) % 3
            assert forward in (1, 2)
            for a, b, cost in ((u, v, forward), (v, u, 3 - forward)):
                adjacency[a].append((b, cost))
                predecessors[b].append((a, cost))
        self.adjacency = tuple(tuple(row) for row in adjacency)
        self.distance = [weighted_distances(self.adjacency, s) for s in range(self.size)]
        full = (1 << self.size) - 1
        self.unavoidable = []
        for start, distance in enumerate(self.distance):
            dom = [0] * self.size
            dom[start] = 1 << start
            for v in sorted(range(self.size), key=distance.__getitem__):
                if v == start:
                    continue
                common = full
                for u, cost in predecessors[v]:
                    if distance[u] + cost == distance[v]:
                        common &= dom[u]
                assert common & (1 << start) and common != full
                dom[v] = common | (1 << v)
            self.unavoidable.append(dom)
        # Scoped caches release all per-roster state when the Routes object is dropped.
        self.direction_masks = lru_cache(maxsize=None)(self._direction_masks)

    def _direction_masks(self, shared, u):
        """Four bitsets: some u→v, some v→u, every u→v, every v→u."""
        if u == shared:
            raise ValueError("Route endpoints must be private measured names")
        distance, dom = self.distance, self.unavoidable
        ax, xa, x_bit = distance[u][shared], distance[shared][u], 1 << shared
        result = [0, 0, 0, 0]
        for v in range(self.size):
            if v == shared or v == u:
                continue
            bit = 1 << v
            if distance[u][v] == ax + distance[shared][v]:
                result[0] |= bit
            if distance[v][u] == distance[v][shared] + xa:
                result[1] |= bit
            if dom[u][v] & x_bit:
                result[2] |= bit
            if dom[v][u] & x_bit:
                result[3] |= bit
        assert result[2] & ~result[0] == result[3] & ~result[1] == 0
        return tuple(result)

    def both_masks(self, shared, private_endpoints):
        """Which other private names pass both directions against the entire panel."""
        both_some = both_every = (1 << self.size) - 1
        for u in members(private_endpoints):
            f, r, a, b = self.direction_masks(shared, u)
            both_some &= f & r
            both_every &= a & b
        return both_some, both_every

    def split(self, left, right):
        """Universal directed verdicts on two entire panels, represented by masks."""
        common = left & right
        if common.bit_count() != 1 or left == common or right == common:
            raise ValueError("Expected exactly one shared and two nonempty private panels")
        shared = common.bit_length() - 1
        private_right = right ^ common
        failures = [None, None, None, None]
        for u in members(left ^ common):
            for i, permitted in enumerate(self.direction_masks(shared, u)):
                remaining = private_right & ~permitted
                if remaining and failures[i] is None:
                    v = (remaining & -remaining).bit_length() - 1
                    failures[i] = (u, v) if i in (0, 2) else (v, u)
        return tuple(failures)
