"""Compare independent structural and metric checks against every archived even pattern."""
import argparse
import heapq
import json
from collections import Counter
from itertools import combinations

from projection_audit import HERE, graph, load, steps


def structure(knots):
    adj = graph(knots)
    n = len(adj)
    triples = {tuple(sorted(t)) for t in knots}
    cliques = {(x, y, z) for x, near in enumerate(adj) for y in near if x < y
               for z in near & adj[y] if y < z}
    flag = triples == cliques
    no_four = all(not (adj[x] & adj[y] & adj[z]) for x, y, z in cliques)
    # A shared pair forces the classes of its two other distinctions to agree.
    parent = list(range(n))
    def find(v):
        while parent[v] != v:
            parent[v] = parent[parent[v]]
            v = parent[v]
        return v
    third = {}
    for a, b, c in triples:
        for pair, other in (((a, b), c), ((a, c), b), ((b, c), a)):
            if pair in third:
                parent[find(third[pair])] = find(other)
            third[pair] = other
    roots = [find(x) for x in range(n)]
    values = {v: i for i, v in enumerate(sorted(set(roots)))}
    colour = [values[v] for v in roots]
    classes = len(values) == 3 and all(colour[x] != colour[y] for x, y in third)
    d = steps(adj)
    level = all(len({row[x], row[y], row[z]}) != 1 for row in d for x, y, z in triples)
    # Group the tests by the two endpoints of an interval. Only the smallest
    # ball at each centre that contains both can violate convexity.
    convex = triangle = True
    balls = []
    for row in d:
        buckets = [0] * (max(row) + 1)
        for v, t in enumerate(row):
            buckets[t] |= 1 << v
        for t in range(1, len(buckets)):
            buckets[t] |= buckets[t - 1]
        balls.append(buckets)
    for x, y in combinations(range(n), 2):
        interval = sum(1 << z for z in range(n) if d[x][z] + d[z][y] == d[x][y])
        common = adj[x] & adj[y]
        for root, row in enumerate(d):
            if interval & ~balls[root][max(row[x], row[y])]:
                convex = False
            if y in adj[x] and row[x] == row[y] and all(row[w] != row[x] - 1 for w in common):
                triangle = False
    costs = []
    if classes:
        for start in range(n):
            row = [2 * n] * n
            row[start] = 0
            pending = [(0, start)]
            while pending:
                c, u = heapq.heappop(pending)
                if c != row[u]:
                    continue
                for v in adj[u]:
                    via = c + (colour[v] - colour[u]) % 3
                    if via < row[v]:
                        row[v] = via
                        heapq.heappush(pending, (via, v))
            costs.append(row)
    identity = classes and all(costs[x][y] + costs[y][x] == 3 * d[x][y] for x,y in combinations(range(n), 2))
    checks = {'flag (B)': flag, 'no four pairwise co-knotted (B)': no_four, 'three classes (C)': classes,
              'no level knot (5)': level, 'balls convex (cited, 5)': convex,
              'triangle condition (cited, 5)': triangle, 'D + D = 3 steps (6)': identity}
    return checks, d, costs


def short_cycles(D, limit):
    """All minimal supports of size <= limit from the proved cyclic criterion."""
    n = len(D)
    witnesses = set()
    # Orientation reversal is not a symmetry. Start with the smallest member.
    def visit(path, members, cost):
        last, first = path[-1], path[0]
        length = len(path)
        closed = cost + D[last][first]
        if length >= 3 and closed <= 3 * (length - 2):
            witnesses.add(tuple(sorted(path)))
            return
        if length == limit or closed > 3 * (limit - 2):
            return
        for v in sorted_near[last]:
            via = cost + D[last][v]
            if via + 1 > 3 * (limit - 2):
                break
            if v > first and v not in members and via + D[v][first] <= 3 * (limit - 2):
                visit(path + (v,), members | {v}, via)
    sorted_near = [sorted(range(n), key=row.__getitem__) for row in D]
    for first in range(n):
        visit((first,), {first}, 0)
    return [s for s in witnesses if not any(t in witnesses for k in range(3,len(s)) for t in combinations(s,k))]


def grown_reading(d, costs, limit):
    bonds = short_cycles(costs, limit)
    least = {}
    for s in bonds:
        for pair in combinations(s, 2):
            least[pair] = min(len(s), least.get(pair, len(s)))
    pairs = Counter()
    example = None
    for x,y in combinations(range(len(d)), 2):
        if d[x][y] in (3,4):
            size = least.get((x,y), limit + 1)
            delta = size - (d[x][y] + 2)
            verdict = 'short' if delta < 0 else 'exact' if delta == 0 else 'above or unbonded'
            if limit < d[x][y] + 2 and delta >= 0:
                verdict = 'no shortcut'
            if delta > 0 and example is None:
                example = {'distinctions': [x, y], 'steps': d[x][y],
                           'least bond size through six': least.get((x,y))}
            pairs[str(d[x][y]) + ' steps, ' + verdict] += 1
    return pairs, example


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('part', choices=['frozen','grown'])
    ap.add_argument('--pilot', action='store_true')
    args = ap.parse_args()
    if args.part == 'grown':
        batches = {'grown': load('grown')}
    else:
        batches = load('patches')
        del batches['general']
    result = {}
    for name, batch in batches.items():
        rows = batch[-1:] if args.pilot else batch
        result[name] = out = {'patterns': len(rows), 'passing': Counter(), 'per-check archive differences': Counter()}
        if name == 'grown':
            out['pairs by cyclic criterion'] = Counter()
            out['first pair above equality or unbonded'] = None
        for record in rows:
            flags, d, costs = structure(record['T'])
            out['passing'].update(k for k,v in flags.items() if v)
            if name == 'grown':
                counts, example = grown_reading(d, costs, 6)
                out['pairs by cyclic criterion'].update(counts)
                if example and not out['first pair above equality or unbonded']:
                    out['first pair above equality or unbonded'] = dict(
                        example, seed=record['seed'], bias=record['bias'])
            else:
                for k,v in flags.items():
                    out['per-check archive differences'][k] += v != record['lemmas'][k]
    if args.pilot:
        print(json.dumps(result))
    else:
        (HERE / ('graph_' + args.part + '.json')).write_text(json.dumps(result, indent=2) + '\n')


if __name__ == '__main__':
    main()
