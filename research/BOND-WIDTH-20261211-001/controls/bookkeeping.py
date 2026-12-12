"""Incidences, pair distances, and support recovery for finite rosters."""

from collections import defaultdict, deque
from itertools import combinations


def bits(mask):
    while mask:
        first = mask & -mask
        yield first.bit_length()
        mask ^= first


def as_mask(names):
    return sum(1 << (n - 1) for n in names)


class Incidences:
    def __init__(self, roster):
        holders = defaultdict(list)
        for index, row in enumerate(roster):
            for name in row:
                holders[name].append(index)
        self.holders = dict(sorted(holders.items()))
        self.names = tuple(self.holders)
        assert self.names == tuple(range(1, len(self.names) + 1))
        self.outside = len(roster)
        self.edges = {n: tuple(h) if len(h) == 2 else (h[0], self.outside) for n, h in self.holders.items()}
        assert all(len(h) in (1, 2) for h in self.holders.values())
        self.all_names = as_mask(self.names)
        self.boundary_names = tuple(n for n, h in self.holders.items() if len(h) == 1)

    def components(self, present):
        components = [{i} for i in range(self.outside + 1)]
        for n in bits(present):
            a, b = self.edges[n]
            src, dst = components[a], components[b]
            if src is dst:
                continue
            src.update(dst)
            for i in dst:
                components[i] = src
        return frozenset(frozenset(x) for x in components)

    def boundary(self, inside):
        return as_mask(n for n, (a, b) in self.edges.items() if (a in inside) != (b in inside))

    def cuts(self):
        vertices = range(self.outside)
        found = {}
        for size in range(1, self.outside + 1):
            for chosen in combinations(vertices, size):
                side = frozenset(chosen)
                cut = self.boundary(side)
                remaining = self.components(self.all_names ^ cut)
                if len(remaining) == 2:
                    assert side in remaining and cut
                    found[cut] = side
        return found

    def trees(self):
        for possible in combinations(self.names, self.outside):
            remaining = as_mask(possible)
            if len(self.components(remaining)) == 1:
                yield remaining

    def steps(self):
        adjacency = {i: {q for n in self.holders.values() if i in n for q in n if q != i}
                     for i in range(self.outside)}
        table = {}
        for i in adjacency:
            table[i] = {i: 1}
            unseen = set(adjacency) - {i}
            todo = deque([i])
            while todo:
                vertex = todo.popleft()
                for neighbor in sorted(adjacency[vertex] & unseen):
                    unseen.remove(neighbor)
                    todo.append(neighbor)
                    table[i][neighbor] = table[i][vertex] + 1
            assert not unseen
        return {(a, b): min(table[i][j] for i in self.holders[a] for j in self.holders[b])
                for a, b in combinations(self.names, 2)}


def distance(bonds, names):
    best = {}
    for support in sorted(bonds, key=int.bit_count):
        for a, b in combinations(bits(support), 2):
            best.setdefault((a, b), support.bit_count() - 1)
    assert set(best) == set(combinations(names, 2))
    return best


def recover(table):
    arity = 1 + min(table.values())
    names = sorted({n for a, b in table for n in (a, b)})
    neighbors = {i: {j for j in names if j > i and table[i, j] == arity - 1} for i in names}

    def extend(selected, candidates):
        if len(selected) == arity:
            yield selected
            return
        for x in sorted(candidates):
            close = candidates & neighbors[x]
            if len(close) >= arity - len(selected) - 1:
                yield from extend((*selected, x), close)

    return arity, set(extend((), set(names)))
