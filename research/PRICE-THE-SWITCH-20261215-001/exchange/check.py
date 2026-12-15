"""Check reverse quotas and the two separation cases against the literal law."""

from argparse import ArgumentParser
from collections import Counter
from dataclasses import dataclass
from functools import cache
from itertools import combinations
import json
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "KEEP-THE-BLOCK-20261215-001/paired"))
from early import Diagram, SEED, launches, literal_parts, pay
from paired import compact


def window(d, names, low, high):
    names = tuple(sorted(names))

    @cache
    def build(i, a, b):
        if b < 0 or a > len(names) - i:
            return 0
        if a <= 0 and b >= len(names) - i:
            return 1
        return d.node(names[i], build(i + 1, a, b), build(i + 1, a - 1, b - 1))

    return build(0, low, high)


@dataclass(frozen=True)
class Cell:
    names: frozenset
    indices: frozenset
    reverse_count: int


def quota_tree(d, state, tape):
    root, names = state
    k = len(names) // 4
    bounds = {frozenset((n,)): (0, 1) for n in names}
    bounds[names] = (k, k)
    cells = [Cell(s, s, 0) for s in bounds if len(s) == 1]

    def limit(group, low, high):
        indices = frozenset().union(*(cell.indices for cell in group))
        fixed = sum(cell.reverse_count for cell in group)
        if not indices:
            assert low <= 0 <= high
            return
        old_low, old_high = bounds.get(indices, (0, len(indices)))
        bounds[indices] = max(old_low, fixed + low), min(old_high, fixed + high)

    def mixing(whole):
        odd = [c for c in whole if len(c.names) % 2]
        if len(odd) <= 1:
            limit([c for c in whole if len(c.names) % 2 == 0], 1, 2)
        else:
            limit(whole, 1, 2)
            if len(odd) == 2:
                limit(odd, 0, 1)

    for i in reversed(range(len(tape))):
        fresh = frozenset(range(9 + 6 * i, 15 + 6 * i))
        touched = [cell for cell in cells if cell.names & fresh]
        mixing([cell for cell in touched if cell.names <= fresh])
        limit(touched, 1, 2)
        earlier = frozenset(tape[i]).union(*(cell.names - fresh for cell in touched))
        indices = frozenset().union(*(cell.indices for cell in touched))
        count = 1 + sum(cell.reverse_count for cell in touched)
        cells = [cell for cell in cells if not cell.names & fresh] + [Cell(earlier, indices, count)]
    mixing(cells)
    limit(cells, 2, 2)

    minimum = d.and_(d.negate(root), window(d, names, k, k))
    described = 1
    for s, (a, b) in bounds.items():
        assert a <= b <= a + 1
        described = d.and_(described, window(d, s, a, b))
    assert described == minimum, tape
    for first, second in combinations(bounds, 2):
        assert not first & second or first <= second or second <= first

    for group, (a, b) in tuple(bounds.items()):
        if a < b:
            has_low = d.and_(minimum, window(d, group, a, a))
            has_high = d.and_(minimum, window(d, group, b, b))
            bounds[group] = (a if has_low else b, b if has_high else a)
    children = {s: [] for s in bounds}
    for s in bounds:
        if s != names:
            children[min((t for t in bounds if s < t), key=len)].append(s)

    ids = {s: -i for i, s in enumerate((s for s in bounds if len(s) > 1), 1)}
    graph = {i: set() for i in (*ids.values(), *names)}
    rank = {}
    for s, index in ids.items():
        fixed = bounds[s][0] == bounds[s][1]
        q = bounds[s][0] - sum(bounds[t][0] for t in children[s]) + int(s != names and not fixed)
        rank[index] = q
        for t in children[s]:
            if bounds[t][0] == bounds[t][1]:
                continue
            target = next(iter(t)) if len(t) == 1 else ids[t]
            graph[index].add(target)
            graph[target].add(index)
    for n in rank:
        if graph[n]:
            assert 1 <= rank[n] <= 2 and rank[n] < len(graph[n]), (tape, n, rank[n], graph[n])
        else:
            assert rank[n] == 0
    return graph, rank, minimum


def trace_part(graph, start, stop=None):
    seen = {stop}
    queue = [start]
    while queue:
        v = queue.pop()
        if v in seen:
            continue
        seen.add(v)
        queue.extend(graph[v] - seen)
    return frozenset(x for x in seen if x is not None and x != stop and x > 0)


def path_between(graph, start, end):
    parents = {start: None}
    queue = [start]
    while end not in parents:
        v = queue.pop()
        for nxt in graph[v] - parents.keys():
            parents[nxt] = v
            queue.append(nxt)
    path = []
    while end is not None:
        path.append(end)
        end = parents[end]
    return path[::-1]


def predicted(graph, ranks, pair):
    path = path_between(graph, *pair)
    detached = []

    def forced_high(v, parent):
        if v > 0 or ranks[v] < len(graph[v]) - 1:
            detached.append((1, trace_part(graph, v, parent)))
        else:
            for w in graph[v] - {parent}:
                forced_high(w, v)

    for prev, site, nxt in zip(path, path[1:], path[2:]):
        if ranks[site] == 1:
            continue
        arms = graph[site] - {prev, nxt}
        all_branches = [trace_part(graph, w, site) for w in graph[site]]
        odd = sum(len(b) % 2 for b in all_branches)
        assert odd == 0 or odd >= 4
        if len(arms) == 1:
            assert not odd
            forced_high(next(iter(arms)), site)
        if len(arms) == 2 and odd == 4:
            detached.append((2, frozenset().union(*(trace_part(graph, w, site) for w in arms))))
    return detached


def spread(d, minimum, names):
    n = len(names)
    possible = [k for k in range(n + 1) if d.and_(minimum, window(d, names, k, k))]
    return [min(possible), max(possible)]


def check_transition(d, physical, graph, ranks, minimum, pair, fresh, child):
    before = literal_parts(d, physical)
    part = next(s for s in before if pair[0] in s)
    assert part == trace_part(graph, pair[0])
    detached = predicted(graph, ranks, pair)
    expected = {s for s in before if s != part} | {s for _, s in detached}
    remaining = (part | set(fresh)) - set(pair) - frozenset().union(*(s for _, s in detached))
    expected.add(frozenset(remaining))
    assert expected == set(literal_parts(d, child)), (pair, expected)
    output = []
    for width, group in detached:
        lo, hi = spread(d, minimum, group)
        assert hi - lo == width
        output.append((width, sorted(group), (lo, hi)))
    return output


def census(depth):
    totals = [Counter() for _ in range(depth + 1)]

    def visit(d, state, tape, multiplicity):
        level = len(tape)
        graph, ranks, minimum = quota_tree(d, state, tape)
        totals[level]["orbits"] += 1
        totals[level]["labelled"] += multiplicity
        if level >= depth:
            return
        for pair, ways, child in launches(d, state, level):
            fresh = range(9 + 6 * level, 15 + 6 * level)
            detached = check_transition(d, state, graph, ranks, minimum, pair, fresh, child)
            totals[level + 1]["detached_components_over_orbits"] += len(detached)
            new, isolated = compact(d, {"one": child})
            visit(new, isolated["one"], tape + (pair,), multiplicity * ways)

    d = Diagram()
    visit(d, (d.primitive(SEED), frozenset(SEED)), (), 1)
    return totals


def named(tape, source_watch=None, target_watch=None):
    d = Diagram()
    state = d.primitive(SEED), frozenset(SEED)
    result = []
    for i, pair in enumerate(tape):
        graph, ranks, minimum = quota_tree(d, state, tape[:i])
        fresh = tuple(range(9 + 6 * i, 15 + 6 * i))
        child, paid = pay(d, state, pair, fresh)
        assert paid == "paid"
        det = check_transition(d, state, graph, ranks, minimum, pair, fresh, child)
        row = {"index": i + 1, "pair": pair, "detached": det}
        for label, watch in (("source_watch", source_watch), ("target_watch", target_watch)):
            if watch and set(watch) <= state[1] and set(watch) <= child[1]:
                row[label] = [d.meet(state[0], watch), d.meet(child[0], watch)]
        result.append(row)
        d, fresh_state = compact(d, {"next": child})
        state = fresh_state["next"]
    return result


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--depth", type=int, choices=(1, 2, 3, 4), default=4)
    parser.add_argument("--panels", action="store_true")
    args = parser.parse_args()
    result = {"depth": args.depth, "census": census(args.depth)}
    if args.panels:
        first = ((1, 2), (3, 9), (4, 10), (5, 11), (6, 12))
        result["two_triples"] = named(first)[-1]
        # Redeem 7,8. The resulting E6 at rank 6 is 39..44.
        result["third_loss"] = named(first + ((7, 8), (39, 40), (41, 42), (45, 51)))[-1]
        pre = first[:4] + ((15, 16), (17, 33), (34, 39), (35, 40), (41, 42))
        for label, alt in (("actual", (12, 21)), ("rival", (58, 59))):
            rows = named(pre + (alt, (43, 45)), (13, 22), (57, 63))
            result[label] = rows[-2:]
        assert result["actual"][0]["source_watch"] == [True, False]
        assert result["rival"][0]["source_watch"] == [True, True]
        assert result["actual"][1]["target_watch"] == [True, False]
        assert result["rival"][1]["target_watch"] == [True, True]
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
