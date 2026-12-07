"""Directed held-pair costs and both shortest-route predicates, by shared name."""

from itertools import combinations

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra


class DirectedCosts:
    def __init__(self, rows):
        n = max(v for row in rows for v in row) + 1
        tags = [-1] * n
        written = set()
        for index, row in enumerate(rows):
            assert tuple(sorted(set(row))) == tuple(row) and len(row) == 3 and row not in written
            written.add(row)
            if index == 0:
                for tag, v in enumerate(row):
                    tags[v] = tag
            blank = [v for v in row if tags[v] < 0]
            assert len(blank) <= 1
            if blank:
                tags[blank[0]] = 3 - sum(tags[v] for v in row if tags[v] >= 0)
            assert {tags[v] for v in row} == {0, 1, 2}
        assert all(tag >= 0 for tag in tags)
        pairs = tuple(sorted({pair for k in rows for pair in combinations(k, 2)}))
        forward, back, weights = [], [], []
        parents = [[] for _ in range(n)]
        for a, b in pairs:
            for u, v in ((a, b), (b, a)):
                w = (tags[v] - tags[u]) % 3
                assert w in (1, 2)
                forward.append(u)
                back.append(v)
                weights.append(w)
                parents[v].append((u, w))
        self.graph = csr_matrix((weights, (forward, back)), shape=(n, n))
        self.n = n
        self.tags = tuple(tags)
        self.pairs = pairs
        raw = dijkstra(self.graph, directed=True)
        assert np.isfinite(raw).all()
        self.distances = raw.astype(np.int32)
        self.parents = tuple(map(tuple, parents))
        self.bits = tuple(1 << v for v in range(n))
        self.dominators = None

    def calculate_dominators(self):
        if self.dominators is None:
            answer = []
            universal = (1 << self.n) - 1
            for start, costs in enumerate(self.distances.tolist()):
                row = [0] * self.n
                for v in sorted(range(self.n), key=costs.__getitem__):
                    if v == start:
                        row[v] = self.bits[v]
                        continue
                    common = universal
                    for p, step in self.parents[v]:
                        if costs[p] + step == costs[v]:
                            common &= row[p]
                    assert common != universal
                    row[v] = common | self.bits[v]
                answer.append(tuple(row))
            self.dominators = tuple(answer)
        return self.dominators

    def route_masks(self, x, vertices, *, strict=False):
        """Each bit lists a possible opposite-panel name, requiring both directions."""
        vertices = tuple(sorted(set(vertices) - {x}))
        if strict:
            dom = self.calculate_dominators()
            x_bit = self.bits[x]
            return {u: sum(self.bits[v] for v in vertices if dom[u][v] & dom[v][u] & x_bit) for u in vertices}
        d = self.distances
        return {
            u: sum(self.bits[v] for v in np.flatnonzero((d[u] == d[u, x] + d[x]) & (d[:, u] == d[:, x] + d[x, u])) if v != x)
            for u in vertices
        }

    def score(self, x, left, right, *, literal=False):
        assert set(left) & set(right) == {x}
        d = self.distances
        dom = self.calculate_dominators()
        if literal:
            reduced = self.graph.tolil(copy=True)
            reduced[x, :] = 0
            reduced[:, x] = 0
            avoid = dijkstra(reduced.tocsr(), directed=True)
        results = []
        for u in sorted(set(left) - {x}):
            for v in sorted(set(right) - {x}):
                for a, b in ((u, v), (v, u)):
                    direct, via = int(d[a, b]), int(d[a, x] + d[x, b])
                    every = bool(dom[a][b] & self.bits[x])
                    assert direct <= via and (not every or direct == via)
                    if literal:
                        assert every == bool(avoid[a, b] > direct)
                    results.append((a, b, direct, via, every))
        return {'shared': x, 'checks': results, 'directed_count': len(results),
                'all_cross_pairs_some_cheapest_through_x': all(row[2] == row[3] for row in results),
                'all_cross_pairs_every_cheapest_through_x': all(row[4] for row in results)}
