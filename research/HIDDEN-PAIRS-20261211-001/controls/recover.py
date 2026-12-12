"""Reconstruct physical holders from named agreement values alone."""

from fractions import Fraction
from itertools import combinations
from math import prod


def pair(a, b):
    return tuple(sorted((a, b)))


def pairings(groups):
    return [tuple(zip(g[::2], g[1::2])) for g in groups]


def completion_sizes(total):
    values = [(0, 0), (1, 1)]
    for _ in range(2, total + 1):
        e, m = values[-1]
        values.append((5 * e + 4 * m, 4 * e + 4 * m))
    return values


def raw_matrix(physical):
    total = physical.count()
    return {pair(a, b): Fraction(4 * physical.count({a: 0, b: 0}) - total, total)
            for a, b in combinations(physical.visible, 2)}


def expanded_tree(physical, pair_by_holder):
    adj = {i: set(neighbors) for i, neighbors in physical.tree.items()}
    tips = {}
    for i, pairs in enumerate(pair_by_holder):
        for p in pairs:
            tip = tuple(sorted(p))
            tips.update((name, tip) for name in tip)
            adj[tip] = {i}
            adj[i].add(tip)
    return adj, tips


def path(adj, first, last):
    todo = [(first, None, [])]
    while todo:
        at, prev, walked = todo.pop()
        route = walked + [at]
        if at == last:
            return route
        todo.extend((n, at, route) for n in adj[at] - {prev})
    raise AssertionError("missing path")


def terminal_count(adj, at, previous):
    if isinstance(at, tuple):
        return 1
    return sum(terminal_count(adj, n, at) for n in adj[at] - {previous})


def signature(adj):
    root = min(n for n in adj if isinstance(n, tuple))

    def visit(at, prev):
        if isinstance(at, tuple):
            return str(at)
        return "(" + ",".join(sorted(visit(n, at) for n in adj[at] - {prev})) + ")"

    return str(root) + visit(next(iter(adj[root])), root)


def verify_formula(physical, matrix, reverse=False):
    groups = [tuple(reversed(group)) if reverse else group for group in physical.groups]
    # A cyclic change uses a genuinely different pairing on a quartet.
    if reverse:
        groups = [g[1:] + g[:1] if len(g) >= 4 else g for g in groups]
    adj, tip = expanded_tree(physical, pairings(groups))
    origin = {n: i for i, group in enumerate(groups) for n in group}
    l = len(physical.visible) // 2
    values = completion_sizes(l)
    e, m = values[l - 1]
    z = 2 * (e + m)
    assert z == physical.count()
    for (a, b), observed in matrix.items():
        if origin[a] == origin[b]:
            predicted = Fraction(2 * values[l - 2][0], z)
        else:
            along = path(adj, tip[a], tip[b])
            off_sizes = []
            for before, node, after in zip(along, along[1:], along[2:]):
                off, = adj[node] - {before, after}
                off_sizes.append(terminal_count(adj, off, node))
            assert sum(off_sizes) == l - 2
            predicted = Fraction(2 * prod(values[count][0] for count in off_sizes), z)
        assert predicted == observed, (a, b, predicted, observed)


def decode(matrix, labels):
    remaining = set(labels)
    groups = []
    while remaining:
        a = min(remaining)
        group = tuple(sorted({a} | {b for b in remaining - {a} if matrix[pair(a, b)] > Fraction(1, 40)}))
        assert all(matrix[pair(x, y)] > Fraction(1, 40) for x, y in combinations(group, 2))
        groups.append(group)
        remaining.difference_update(group)

    terminals = sorted(p for block in pairings(groups) for p in block)
    reserved = terminals[0]
    parts = {t: 1 for t in terminals}
    adj = {t: set() for t in terminals}
    total = len(terminals)
    counts = completion_sizes(total)
    e, m = counts[total - 1]
    z = 2 * (e + m)
    cross = {frozenset((a, b)): sum(matrix[pair(x, y)] for x in a for y in b) / 4
             for a, b in combinations(terminals, 2)}

    def join(new, children):
        adj[new] = set(children)
        for child in children:
            adj[child].add(new)

    merges = []
    while len(parts) > 3:
        choices = []
        for a, b in combinations((t for t in parts if t != reserved), 2):
            s, t = parts[a], parts[b]
            bound = Fraction(2 * counts[s][0] * counts[t][0] * counts[total - s - t][0], z)
            if cross[frozenset((a, b))] > bound / 2:
                choices.append((a, b))
        a, b = choices[0]
        s, t = parts.pop(a), parts.pop(b)
        ab = s + t
        tau = Fraction(counts[s][0] * counts[t][0], counts[ab][0])
        new = len(merges)
        for other in parts:
            cross[frozenset((new, other))] = (cross[frozenset((a, other))] + cross[frozenset((b, other))]) / (2 * tau)
        join(new, (a, b))
        parts[new] = ab
        merges.append((s, t))
    join(len(merges), parts)
    hidden_degrees = [len({n for n in adj[i] if isinstance(n, int)}) for i in adj if isinstance(i, int)]
    return groups, signature(adj), merges, hidden_degrees.count(3)
