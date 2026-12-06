"""Independent physical reconstruction of the first 49 two-knot squares and historical head test."""

from collections import Counter
from itertools import combinations
import json
from pathlib import Path

from physical import gate, structure


ROOT = Path(__file__).resolve().parents[3]
UNIT = ((1, 0), (0, 1), (-1, 0), (0, -1))


def plus(p, d):
    return p[0] + d[0], p[1] + d[1]


def order(n):
    q, out, phase = (0, 0), [(0, 0)], 0
    while len(out) < n:
        for _ in range(1 + phase // 2):
            q = plus(q, UNIT[phase % 4])
            out.append(q)
        phase += 1
    return out[:n]


def check(n=49):
    archived = next((ROOT / 'proofs/GROW-FACE-20261110-001A').glob('*/result.json'))
    table = {(tuple(tag), frozenset(map(tuple, shape))): tuple(d) for tag, shape, d in
             json.loads(archived.read_text())['P5_arrow_free']['radius_2']['head_view_list']}
    queue = order(n + 1)
    cells, edges, names, triangles = set(), Counter(), {}, []
    births, sizes = [], []
    for i, s in enumerate(queue[:n]):
        a, b, c, d = (plus(s, step) for step in ((0, 0), (1, 0), (1, 1), (0, 1)))
        halves = ((a, b, c), (a, d, c))
        sides = [tuple(sorted(e)) for e in ((a, b), (b, c), (c, d), (d, a))]
        old = {edge for edge in sides if edges[edge]}
        assert i == 0 or 1 <= len(old) <= 2
        assert (set(names) & {a, b, c, d}) == set(p for edge in old for p in edge)
        if i:
            both = [h for h in halves if all(set(edge) <= set(h) for edge in old)]
            if both:
                start, = both
            else:
                horizontal, = [e for e in old if e[0][1] == e[1][1]]
                start, = [h for h in halves if set(horizontal) <= set(h)]
        else:
            start = halves[0]
        for j, h in enumerate((start, next(h for h in halves if h != start))):
            active = [tuple(sorted(p)) for p in combinations(h, 2) if edges[tuple(sorted(p))] == 1]
            fresh = set(h) - set(names)
            if triangles:
                assert active and len(fresh) <= 1
                if j:
                    assert tuple(sorted((a, c))) in active
                births.append(('finish_' if j else 'launch_') + ('fresh' if fresh else 'old'))
            for v in h:
                names.setdefault(v, len(names))
            triangles.append(tuple(sorted(names[v] for v in h)))
            edges.update(tuple(sorted(p)) for p in combinations(h, 2))
            assert max(edges.values()) <= 2
            _, closed, open_ends, counts = structure(triangles)
            assert all(counts[v] == 6 for v in closed) and all(counts[v] < 6 for v in open_ends)
            if len(names) <= 12:
                sizes.append(gate(triangles))
        cells.add(s)
        heads = {}
        for center in cells:
            seen = {center}
            for _ in range(2):
                seen |= {plus(p, direction) for p in seen for direction in UNIT} & cells
            shape = frozenset((p[0] - center[0], p[1] - center[1]) for p in seen)
            key = ((center[0] % 3, center[1] % 3), shape)
            if key in table:
                heads[center] = plus(center, table[key])
        assert heads == {s: queue[i + 1]}
    return {'completed_squares': n, 'knots': len(triangles), 'names': len(names), 'closed_sixes': len(closed),
            'physical_births_after_seed': dict(Counter(births)), 'full_word_table_state_counts_through_12_names': sizes,
            'checked_historical_head_decisions': n}


if __name__ == '__main__':
    print(json.dumps(check(), indent=2))
