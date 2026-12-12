"""Finite unit-flow verification of the local simultaneous sampling rule."""

from collections import Counter, defaultdict, deque
from fractions import Fraction
from functools import cache


@cache
def fresh_words(q, pair):
    if pair in (1, 2):
        return tuple(word for word in range(1 << q) if word.bit_count() % 2 == 0)
    constant = 0 if pair == 0 else (1 << q) - 1
    return (constant, *(word for word in range(1 << q) if word.bit_count() % 2 == 1))


def route(q, equal):
    """Return an integer flow before division by the common probability denominator."""
    size = 1 << q
    h = size // 2
    constant = 0 if equal == 0 else size - 1
    source, sink = size, size + 1
    graph = [[] for _ in range(size + 2)]
    tracked = {}

    def edge(left, right, cap):
        forward = [right, len(graph[right]), cap]
        graph[right].append([left, len(graph[left]), 0])
        graph[left].append(forward)
        return forward

    for word in range(size):
        if word.bit_count() % 2:
            edge(source, word, h)
            for i in range(q):
                neighbor = word ^ (1 << i)
                tracked[word, neighbor] = edge(word, neighbor, h)
        else:
            edge(word, sink, 1 if word == constant else h + 1)
    units = 0
    while True:
        level = {source: 0}
        todo = deque((source,))
        while todo:
            v = todo.popleft()
            for w, _, cap in graph[v]:
                if cap and w not in level:
                    level[w] = level[v] + 1
                    todo.append(w)
        if sink not in level:
            break
        next_edge = [0] * len(graph)

        def send(v, request):
            if v == sink:
                return request
            while next_edge[v] < len(graph[v]):
                item = graph[v][next_edge[v]]
                w, index, cap = item
                if cap and level.get(w, -1) == level[v] + 1:
                    moved = send(w, min(cap, request))
                    if moved:
                        item[2] -= moved
                        graph[w][index][2] += moved
                        return moved
                next_edge[v] += 1
            return 0

        while moved := send(source, h * h):
            units += moved
    assert units == h * h
    result = {(x, y): h - item[2] for (x, y), item in tracked.items() if item[2] < h}
    result[constant, constant] = h
    return {pair: Fraction(mass, h * (h + 1)) for pair, mass in result.items()}


def marginal(coupling, output):
    result = Counter()
    for pair, mass in coupling.items():
        result[pair[output]] += mass
    return result


def private_law(q, state):
    words = fresh_words(q, state)
    return {w: Fraction(1, len(words)) for w in words}


def verify(q):
    transfers = {equal: route(q, equal) for equal in (0, 3)}
    for equal, law in transfers.items():
        assert marginal(law, 0) == private_law(q, equal)
        assert marginal(law, 1) == private_law(q, 1) == private_law(q, 2)
        assert max((x ^ y).bit_count() for x, y in law) == 1
    h = 1 << (q - 1)
    expected_coalescence = Fraction(1, h + 1)
    assert all(sum(mass for (x, y), mass in law.items() if x == y) == expected_coalescence
               for law in transfers.values())
    incoming, outgoing = defaultdict(dict), defaultdict(dict)
    for (x, y), mass in transfers[0].items():
        incoming[y][x] = mass
    for (z, y), mass in transfers[3].items():
        outgoing[y][z] = mass
    combined = Counter()
    for y, left in incoming.items():
        for x, first in left.items():
            for z, second in outgoing[y].items():
                combined[x, z] += h * first * second
    assert marginal(combined, 0) == private_law(q, 0) and marginal(combined, 1) == private_law(q, 3)
    assert max((x ^ z).bit_count() for x, z in combined) <= 2
    expected = sum(mass * (x ^ z).bit_count() for (x, z), mass in combined.items())
    assert expected <= 2 * (1 - expected_coalescence)
    return {"fresh_names": q, "routed_integer_units_per_constant": h * h,
            "single_input_disagreement_coalescence": expected_coalescence,
            "two_input_disagreements_mean_new_disagreements": expected,
            "two_input_disagreements_maximum_new_disagreements": max((x ^ z).bit_count() for x, z in combined)}
