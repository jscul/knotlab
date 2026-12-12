"""Finite coloured incidences, insertions, and direct assignment checks."""

from collections import Counter
from itertools import combinations, product


def components(graph, colors, allowed=None):
    """Connected components using just the specified colours."""
    unseen = set(range(len(graph[0])) if allowed is None else allowed)
    output = []
    while unseen:
        start = unseen.pop()
        part = [start]
        for v in part:
            for color in colors:
                w = graph[color][v]
                if w in unseen:
                    unseen.remove(w)
                    part.append(w)
        output.append(frozenset(part))
    return output


def color_counts(graph):
    return tuple(len(components(graph, tuple(c for c in range(len(graph)) if mask >> c & 1)))
                 for mask in range(1 << len(graph)))


def bipartite(graph, colors=None, allowed=None):
    colors = tuple(range(len(graph))) if colors is None else colors
    unseen = set(range(len(graph[0])) if allowed is None else allowed)
    signs = {}
    while unseen:
        start = unseen.pop()
        seen = [start]
        signs[start] = 1
        for v in seen:
            for color in colors:
                w = graph[color][v]
                if w in unseen:
                    unseen.remove(w)
                    signs[w] = -signs[v]
                    seen.append(w)
                elif w in signs and signs[w] == signs[v]:
                    return False
    return True


def closed_checks(graph):
    """Euler characteristics of three-colour residues, i.e. the glued vertex links."""
    assert len(graph) == 4
    result = []
    for colors in combinations(range(4), 3):
        for comp in components(graph, colors):
            faces = sum(len(components(graph, pair, comp)) for pair in combinations(colors, 2))
            chi = faces - len(comp) // 2
            result.append((colors, len(comp), chi, bipartite(graph, colors, comp)))
    return result


def seed(arity):
    return ((1, 0),) * arity


def insert(graph, shared, cut_from):
    """Add two vertices; connect the first to each selected initial endpoint."""
    outside = tuple(c for c in range(len(graph)) if c not in shared)
    assert set(cut_from) == set(outside)
    a = len(graph[0])
    b = a + 1
    new = []
    for color, matching in enumerate(graph):
        if color in shared:
            new.append((*matching, b, a))
        else:
            first = cut_from[color]
            last = matching[first]
            row = list(matching)
            row[first] = a
            row[last] = b
            new.append((*row, first, last))
    after = tuple(new)
    assert valid(after)
    assert not any({a, b} <= comp for comp in components(after, outside))
    return after


def expected_change(graph, shared):
    shared_mask = sum(1 << c for c in shared)
    complement = ((1 << len(graph)) - 1) ^ shared_mask
    return tuple(2 if mask == 0 else int((mask & shared_mask) == mask or (mask & complement) == mask)
                 for mask in range(1 << len(graph)))


def checked_insert(graph, shared, cut_from):
    after = insert(graph, shared, cut_from)
    assert tuple(b - a for a, b in zip(color_counts(graph), color_counts(after))) == expected_change(graph, shared)
    return after


def valid(graph):
    n = len(graph[0])
    return all(len(color) == n and all(0 <= w < n and v != w and color[w] == v for v, w in enumerate(color))
               for color in graph)


def matched(arity, i, j, left, right):
    graph = checked_insert(seed(arity), set(range(arity)) - {j}, {j: 0})
    second = 1 if i == j else 2
    assert graph[i][0] != second
    for at, repeat in ((0, left), (second, right)):
        for _ in range(repeat):
            graph = checked_insert(graph, set(range(arity)) - {i}, {i: at})
    return graph


def color_isomorphic(first, second):
    if len(first) != len(second) or len(first[0]) != len(second[0]):
        return False
    for start in range(len(first[0])):
        mapping = {0: start}
        visited = [0]
        consistent = True
        for v in visited:
            for a, b in zip(first, second):
                if a[v] in mapping:
                    consistent &= mapping[a[v]] == b[mapping[v]]
                else:
                    mapping[a[v]] = b[mapping[v]]
                    visited.append(a[v])
        if consistent and len(set(mapping.values())) == len(first[0]):
            return True
    return False


def physical_names(graph):
    return tuple((c, v, w) for c, matching in enumerate(graph) for v, w in enumerate(matching) if v < w)


def binary_literal(graph, allowed, removed=None, exposed=0):
    """Enumerate physical bits with pruning only when a whole local word is fixed."""
    names = sorted((item for item in physical_names(graph) if removed not in item[1:]),
                   key=lambda link: (link[1], link[2], link[0]))
    n = len(graph[0])
    final = [0] * n
    for index, (_, v, w) in enumerate(names):
        final[v] = final[w] = index
    masks = [0] * n
    if removed is not None:
        for c, matching in enumerate(graph):
            masks[matching[removed]] |= exposed & (1 << c)
    touched = {v for _, a, b in names for v in (a, b)}
    if any(not (allowed >> masks[v] & 1) for v in range(n) if v != removed and v not in touched):
        return 0

    def count(index):
        if index == len(names):
            return 1
        color, v, w = names[index]
        total = 0
        if (final[v] != index or allowed >> masks[v] & 1) and (final[w] != index or allowed >> masks[w] & 1):
            total += count(index + 1)
        bit = 1 << color
        masks[v] ^= bit
        masks[w] ^= bit
        if (final[v] != index or allowed >> masks[v] & 1) and (final[w] != index or allowed >> masks[w] & 1):
            total += count(index + 1)
        masks[v] ^= bit
        masks[w] ^= bit
        return total

    return count(0)


def rank(matrix, prime):
    matrix = [list(row) for row in matrix]
    width = len(matrix[0]) if matrix else 0
    top = 0
    for col in range(width):
        pivot = next((i for i in range(top, len(matrix)) if matrix[i][col] % prime), None)
        if pivot is not None:
            matrix[top], matrix[pivot] = matrix[pivot], matrix[top]
            inverse = pow(matrix[top][col], -1, prime)
            for i in range(top + 1, len(matrix)):
                coefficient = matrix[i][col] * inverse
                matrix[i] = [(a - coefficient * b) % prime for a, b in zip(matrix[i], matrix[top])]
            top += 1
    return top


def betti(graph, prime):
    """Quotient names indexed by retained colours and component of omitted colours."""
    palette = set(range(len(graph)))
    cells = {dim: [] for dim in palette}
    occurrences = {dim: {} for dim in cells}
    for dim in cells:
        for retained in combinations(sorted(palette), dim + 1):
            discarded = tuple(sorted(palette - set(retained)))
            for comp in components(graph, discarded):
                name = len(cells[dim])
                cells[dim].append((retained, min(comp)))
                for v in comp:
                    occurrences[dim][retained, v] = name
    matrices = []
    for dim in range(1, len(graph)):
        matrix = [[0] * len(cells[dim]) for _ in cells[dim - 1]]
        for j, (retained, at) in enumerate(cells[dim]):
            for index in range(len(retained)):
                sub = retained[:index] + retained[index + 1:]
                row = occurrences[dim - 1][sub, at]
                matrix[row][j] += (-1)**index
        matrices.append(matrix)
    for before, after in zip(matrices, matrices[1:]):
        assert all(sum(a * b for a, b in zip(row, col)) % prime == 0
                   for row in before for col in zip(*after))
    image_ranks = (0, *(rank(matrix, prime) for matrix in matrices), 0)
    return tuple(len(cells[dim]) - image_ranks[dim] - image_ranks[dim + 1] for dim in range(len(graph)))


def first_betti(graph, prime=2):
    return betti(graph, prime)[1]


def unsigned_count_literal(graph, prime, target=0, removed=None):
    """Meet in the middle on unsigned physical sums, retaining boundary words if requested."""
    n = len(graph[0])
    constrained = tuple(v for v in range(n) if v != removed)
    incident = [(v, w) for _, v, w in physical_names(graph) if removed not in (v, w)]
    halfway = len(incident) // 2

    def sums(names):
        weights = Counter()
        for word in product(range(prime), repeat=len(names)):
            partial = [0] * n
            for value, holders in zip(word, names):
                for v in holders:
                    partial[v] += value
            weights[tuple(partial[v] % prime for v in constrained)] += 1
        return weights

    first, second = sums(incident[:halfway]), sums(incident[halfway:])

    def count(demand):
        return sum(mass * second.get(tuple((b - a) % prime for a, b in zip(key, demand)), 0) for key, mass in first.items())

    if removed is None:
        return count((target,) * n)
    output = {}
    for exposed in product(range(prime), repeat=len(graph)):
        demand = [target] * n
        for c, value in enumerate(exposed):
            demand[graph[c][removed]] -= value
        output[exposed] = count(tuple(demand[v] for v in constrained))
    return output
