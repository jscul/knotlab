"""Declared small fixtures for directed joining, reached from the single knot."""

from collections import Counter, defaultdict
from itertools import combinations, permutations, product
import json
from math import inf

from pysat.solvers import Minisat22


def physical(rows):
    counts = Counter()
    incidents = Counter()
    neighbors = defaultdict(set)
    colors = {0: 0, 1: 1, 2: 2}
    history = []
    assert rows[0] == (0, 1, 2)
    for i, row in enumerate(rows):
        assert len(set(row)) == 3
        new = set(row) - set(incidents)
        if i and new:
            v, = new
            a, b = sorted(set(row) - {v})
            assert counts[a, b] == 1 and v == len(incidents)
            colors[v] = 3 - colors[a] - colors[b]
        elif i:
            center, = [x for x in row if all(counts[tuple(sorted((u, x)))] == 1 for u in row if u != x)]
            a, b = sorted(set(row) - {center})
            assert incidents[center] >= 3 and incidents[center] % 2
            assert counts[a, b] == 0 and neighbors[a] & neighbors[b] == {center}
        assert {colors[v] for v in row} == {0, 1, 2}
        for u, v in combinations(sorted(row), 2):
            counts[u, v] += 1
            neighbors[u].add(v)
            neighbors[v].add(u)
        incidents.update(row)
        assert max(counts.values()) <= 2
        history.append(sum(v == 1 for v in counts.values()))
    return colors, history


def floyd(rows, colors, avoiding=None):
    n = len(colors)
    dist = [[0 if u == v else inf for v in range(n)] for u in range(n)]
    for row in rows:
        for u, v in permutations(row, 2):
            if avoiding not in (u, v):
                dist[u][v] = (colors[v] - colors[u]) % 3
    for k in range(n):
        for u in range(n):
            for v in range(n):
                dist[u][v] = min(dist[u][v], dist[u][k] + dist[k][v])
    return dist


def shortest_obstruction(axes, dist):
    for m in range(3, len(axes) + 1):
        for chosen in combinations(axes, m):
            for ordering in permutations(chosen[1:]):
                cyc = (chosen[0], *ordering)
                cost = sum(dist[u][v] for u, v in zip(cyc, (*cyc[1:], cyc[0]), strict=True))
                if cost <= 3 * (m - 2):
                    return {"names": cyc, "cost": cost, "threshold": 3 * (m - 2)}
    return None


def check_case(rows, left, right):
    x, = set(left) & set(right)
    colors, _ = physical(rows)
    axes = sorted(set(left) | set(right))
    dist = floyd(rows, colors)
    avoiding = floyd(rows, colors, x)
    route = []
    for u in sorted(set(left) - {x}):
        for v in sorted(set(right) - {x}):
            for a, b in ((u, v), (v, u)):
                route.append([a, b, dist[a][b], dist[a][x] + dist[x][b], avoiding[a][b]])
    direct_assignments = [m for m in range(1 << len(colors))
                          if all(len({(m >> v) & 1 for v in t}) == 2 for t in rows)]
    project = lambda m, s: ''.join(str((m >> v) & 1) for v in s)
    assert all(len({project(m, s) for m in direct_assignments}) == 1 << len(s) for s in (left, right))
    models = {}
    for m in direct_assignments:
        models.setdefault(project(m, axes), hex(m))
    clauses = [[s * (v + 1) for v in t] for t in rows for s in (1, -1)]
    with Minisat22(bootstrap_with=clauses) as solver:
        for bits in product((0, 1), repeat=len(axes)):
            word = ''.join(map(str, bits))
            lits = [(v + 1) * (1 if b else -1) for v, b in zip(axes, bits, strict=True)]
            assert solver.solve(assumptions=lits) == (word in models)
    constraint = shortest_obstruction(axes, dist)
    assert (constraint is None) == (len(models) == 2 ** len(axes))
    return {"rows": rows, "left": left, "right": right, "x": x, "joint_order": axes,
            "direct_via_avoiding": route, "some_both": all(r[2] == r[3] for r in route),
            "every_both": all(r[4] > r[2] for r in route), "cycle_if_blocked": constraint,
            "words_and_complete_states_bit_i_for_name_i": dict(sorted(models.items())),
            "signed_SAT_queries": 1 << len(axes)}


def six_cycle(rounds):
    rows = [(0, 1, 2), (0, 1, 3), (1, 2, 4), (0, 2, 5)]
    cur = [0, 3, 1, 4, 2, 5]
    next_name = 6
    for _ in range(rounds):
        new = list(range(next_name, next_name + 6))
        for i, w in enumerate(new):
            rows.append(tuple(sorted((cur[i], cur[(i + 1) % 6], w))))
        for i, old in enumerate(cur):
            rows.append(tuple(sorted((new[i - 1], old, new[i]))))
        cur = new
        next_name += 6
    _, lengths = physical(rows)
    assert lengths == [3, 4, 5, 6] + (list(range(7, 13)) + list(range(11, 5, -1))) * rounds
    return {"rows": rows, "singly_held_pair_counts": lengths}


if __name__ == "__main__":
    fan = [(0, i, i + 1) for i in range(1, 11)]
    cases = {
        "strong_free": (fan, (0, 1, 4), (0, 8, 11), (True, True, 32)),
        "some_only_free": (fan, (0, 1, 4), (0, 7, 10), (True, False, 32)),
        "both_fail_free": (fan, (1, 0), (1, 3), (False, False, 8)),
        "one_direction_only_blocked": ([(0, 1, 2)], (0, 2), (0, 1), (False, False, 6)),
        "hidden_conflict_blocked": ([(0, 1, 2), (0, 1, 3), (0, 2, 4), (0, 3, 4)],
                                    (1, 2, 4), (1, 3), (False, False, 12)),
    }
    out = {}
    for key, (rows, left, right, expected) in cases.items():
        r = check_case(rows, left, right)
        assert (r["some_both"], r["every_both"], len(r["words_and_complete_states_bit_i_for_name_i"])) == expected
        out[key] = r
    out["bounded_schedule_four_periods"] = six_cycle(4)
    print(json.dumps(out, indent=2))
