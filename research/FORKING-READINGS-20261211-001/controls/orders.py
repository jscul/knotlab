"""Slot-symmetric exhaustive recovery controls from unordered E8 rosters."""

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, combinations_with_replacement, permutations, product

from literal import E8, SEED, bound, fresh, loose, read, trial


def graph(roster):
    sizes = len(roster)
    matrix = [[0] * sizes for _ in roster]
    for i, j in combinations(range(sizes), 2):
        matrix[i][j] = matrix[j][i] = len(set(roster[i]) & set(roster[j]))
    assert all(k <= 2 for row in matrix for k in row)
    return matrix


def graph_key(matrix):
    return canonical_graph(tuple(map(tuple, matrix)))


@lru_cache(maxsize=65536)
def canonical_graph(matrix):
    """Exact isomorphism key after an invariant partition refinement."""
    n = len(matrix)

    def encode(classes):
        ids = {sig: i for i, sig in enumerate(sorted(set(classes)))}
        return [ids[sig] for sig in classes]

    colors = encode([(row.count(1), row.count(2)) for row in matrix])
    while True:
        updated = encode([(colors[v], tuple(sorted((w, colors[j]) for j, w in enumerate(row) if w)))
                          for v, row in enumerate(matrix)])
        if updated == colors:
            break
        colors = updated
    bins = [[] for _ in set(colors)]
    for v in range(n):
        bins[colors[v]].append(v)
    slots = tuple(combinations(range(n), 2))
    return min(tuple(matrix[order[i]][order[j]] for i, j in slots)
               for sections in product(*(tuple(permutations(cell)) for cell in bins))
               for order in [sum(sections, ())])


def grow_classes(classes):
    candidates = set()
    legal = {}
    refused = 0
    for roster in classes:
        dd = E8()
        available = set(loose(roster))
        current = read(dd, roster, available)
        held = [[n for n in row if n in available] for row in roster]
        for a, b in combinations_with_replacement(range(len(roster)), 2):
            if not held[a] or not held[b] or (a == b and len(held[b]) == 1):
                continue
            uses = held[a][0], held[b][int(a == b)]
            new = fresh(roster, uses)
            child = (*roster, new)
            key = graph_key(graph(child))
            if key in candidates:
                continue
            candidates.add(key)
            actual = trial(dd, current, new)
            exposed = loose(child)
            assert actual != 0
            assert actual == read(dd, child, exposed)
            if actual == 1:
                refused += 1
                continue
            assert bound(dd, actual, exposed)
            legal[key] = child
    return list(legal.values()), len(candidates), refused


def feasible_orders(matrix):
    n = len(matrix)

    def extend(prefix, unused):
        if not unused:
            yield prefix
            return
        for v in sorted(unused):
            if sum(matrix[v][a] for a in prefix) == (2 if prefix else 0):
                yield from extend(prefix + (v,), unused - {v})

    yield from extend((), set(range(n)))


def signature(matrix, order):
    earlier = {v: i for i, v in enumerate(order)}
    return tuple(sorted((a, b) if earlier[a] < earlier[b] else (b, a)
                        for a, b in combinations(range(len(matrix)), 2) if matrix[a][b]))


def seed_component(matrix):
    doubled = {i: {j for j, copies in enumerate(row) if copies == 2} for i, row in enumerate(matrix)}
    waiting = [0]
    parent = {0: None}
    for at in waiting:
        for v in sorted(doubled[at] - {parent[at]}):
            assert v not in parent
            waiting.append(v)
            parent[v] = at
    return parent


def predicted_orientation(matrix, parent, root):
    directions = set(signature(matrix, tuple(range(len(matrix)))))
    while parent[root] is not None:
        old = parent[root]
        directions.remove((old, root))
        directions.add((root, old))
        root = old
    return tuple(sorted(directions))


def topological_count(n, directions):
    prerequisites = [0] * n
    for a, b in directions:
        prerequisites[b] |= 1 << a

    @lru_cache(maxsize=None)
    def walk(mask):
        if mask == (1 << n) - 1:
            return 1
        return sum(walk(mask | (1 << v)) for v, pred in enumerate(prerequisites)
                   if not (mask & (1 << v)) and (pred & mask) == pred)

    return walk(0)


def check_orders(roster, prefix_catalog=None):
    matrix = graph(roster)
    n = len(matrix)
    observed, samples = Counter(), {}
    prefix_sets = set()
    for order in feasible_orders(matrix):
        directions = signature(matrix, order)
        observed[directions] += 1
        samples.setdefault(order[0], order)
        for k in range(1, n + 1):
            prefix_sets.add(tuple(sorted(order[:k])))
    parents = seed_component(matrix)
    assert set(samples) == set(parents)
    expected = {predicted_orientation(matrix, parents, seed) for seed in parents}
    assert len(expected) == len(parents) and set(observed) == expected
    assert all(v == topological_count(n, orient) for orient, v in observed.items())
    if prefix_catalog is None:
        dd = E8()
        for indices in sorted(prefix_sets):
            prefix = tuple(roster[i] for i in indices)
            names = loose(prefix)
            assert bound(dd, read(dd, prefix, names), names)
    else:
        for indices in prefix_sets:
            profile = graph_key([[matrix[i][j] for j in indices] for i in indices])
            assert profile in prefix_catalog[len(indices)]
    return {"seeds": len(parents), "orders": sum(observed.values()), "prefix_sets": len(prefix_sets),
            "seed_orders": samples, "directions_per_seed": {s: predicted_orientation(matrix, parents, s) for s in parents}}


def census(maximum):
    known = [(SEED,)]
    counts = []
    catalog = {}
    for n in range(1, maximum + 1):
        tested, refused = len(known), 0
        if n > 1:
            known, tested, refused = grow_classes(known)
        catalog[n] = {graph_key(graph(roster)) for roster in known}
        sizes, topological = Counter(), Counter()
        prefix_sets, example, ambiguous_example, other_doubles, best, both = 0, None, None, None, 0, 0
        for roster in known:
            data = check_orders(roster, catalog if n >= 7 else None)
            sizes[data['seeds']] += 1
            topological[data['orders']] += 1
            prefix_sets += data["prefix_sets"]
            if data["orders"] > best:
                best = data["orders"]
                example = {"roster": roster, **data}
            if data["seeds"] > both and any(matrix_row.count(1) for matrix_row in graph(roster)):
                both = data["seeds"]
                ambiguous_example = {"roster": roster, **data}
            if other_doubles is None and any(w == 2 for i, row in enumerate(graph(roster)) for j, w in enumerate(row)
                                              if i < j and i not in data["seed_orders"] and j not in data["seed_orders"]):
                other_doubles = {"roster": roster, **data}
        counts.append({"knots": n, "unlabelled_candidates": tested, "refused": refused,
                       "legal_classes": len(known), "classes_by_possible_seed_count": dict(sizes),
                       "classes_by_number_of_legal_orders": dict(topological), "exact_prefix_projections": prefix_sets,
                       "prefix_method": "direct elimination" if n < 7 else "exact graph-class reuse",
                       "max_order_example": example, "seed_choice_with_single_links_example": ambiguous_example,
                       "doubled_link_outside_seed_component_example": other_doubles})
    return counts
