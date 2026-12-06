"""Exact name separators and degree-preserving written-knot comparisons."""

from bisect import bisect_right
from collections import Counter, defaultdict, deque
from itertools import combinations

from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_flow


def adjacency(n, rows):
    links = [set() for _ in range(n)]
    for row in rows:
        for a, b in combinations(row, 2):
            links[a].add(b)
            links[b].add(a)
    return tuple(tuple(sorted(other)) for other in links)


def distances(links, root):
    depth = [-1] * len(links)
    depth[root] = 0
    queue = deque([root])
    while queue:
        u = queue.popleft()
        for v in links[u]:
            if depth[v] < 0:
                depth[v] = depth[u] + 1
                queue.append(v)
    return depth


def distinct_two(rng, n):
    a, b = rng.randrange(n), rng.randrange(n - 1)
    return a, b + (b >= a)


def predecessors(row, depth):
    """One count per written pair occurrence between consecutive step radii."""
    first = min(depth[v] for v in row)
    if first < 0:
        return {}
    low = sum(depth[v] == first for v in row)
    return {v: low for v in row if depth[v] == first + 1}


def switch(rows, attempts, rng, *, depth=None):
    """Return a switched simple roster after exactly the specified proposals."""
    mutable = list(rows)
    originals = set(frozenset(row) for row in rows)
    held = originals.copy()
    report = Counter()
    if depth is not None:
        slots = defaultdict(list)
        previous = Counter()
        for i, row in enumerate(mutable):
            previous.update(predecessors(row, depth))
            for k, v in enumerate(row):
                slots[depth[v]].append((i, k))
        shells = [row for _, row in sorted(slots.items()) if len(row) >= 2]
        cumulative = []
        weight = 0
        for shell in shells:
            count = len(shell)
            weight += count * (count - 1) // 2
            cumulative.append(weight)
    if len(mutable) < 2 or (depth is not None and not cumulative):
        return tuple(mutable), {'attempts': 0, 'accepted': 0, 'replaced': 0, 'state': 'no_exchange_menu'}

    for _ in range(attempts):
        if depth is None:
            i, j = distinct_two(rng, len(mutable))
            k, h = rng.randrange(len(mutable[i])), rng.randrange(len(mutable[j]))
        else:
            shell = shells[bisect_right(cumulative, rng.randrange(weight))]
            a, b = distinct_two(rng, len(shell))
            (i, k), (j, h) = shell[a], shell[b]
            if i == j:
                report['same_knot'] += 1
                continue
        first, second = mutable[i], mutable[j]
        a, b = first[k], second[h]
        if a == b:
            report['unchanged_name'] += 1
            continue
        if b in first or a in second:
            report['name_repeated_in_knot'] += 1
            continue
        p = first[:k] + (b,) + first[k + 1:]
        q = second[:h] + (a,) + second[h + 1:]
        old_p, old_q = frozenset(first), frozenset(second)
        new_p, new_q = frozenset(p), frozenset(q)
        if new_p == new_q or (new_p in held and new_p != old_q) or (new_q in held and new_q != old_p):
            report['already_written_knot'] += 1
            continue
        if new_p == old_q and new_q == old_p:
            report['same_unordered_roster'] += 1
            continue
        if depth is not None:
            # Contributions from two rows are enough. All other predecessors
            # stay present, and the multiset of levels within each row is fixed.
            delta = Counter()
            delta.update(predecessors(p, depth))
            delta.update(predecessors(q, depth))
            delta.subtract(predecessors(first, depth))
            delta.subtract(predecessors(second, depth))
            if any(previous[v] + change <= 0 for v, change in delta.items()):
                report['lost_preceding_neighbor'] += 1
                continue
            previous.update(delta)
        held.remove(old_p)
        held.remove(old_q)
        held.add(new_p)
        held.add(new_q)
        mutable[i], mutable[j] = p, q
        report['accepted'] += 1

    assert sum(report.values()) == attempts
    assert len(held) == len(rows)
    assert tuple(map(len, mutable)) == tuple(map(len, rows))
    assert Counter(v for row in mutable for v in row) == Counter(v for row in rows for v in row)
    return tuple(mutable), dict(report) | {'attempts': attempts, 'accepted': report['accepted'],
                                          'replaced': len(originals - held), 'state': 'measured'}


def reaches(links, start, finish, missing):
    seen = set(start)
    queue = deque(seen)
    while queue:
        u = queue.popleft()
        if u in finish:
            return True
        for v in links[u]:
            if v not in seen and v not in missing:
                seen.add(v)
                queue.append(v)
    return False


def cuts_from_flow(flow, source, sink, hidden, links, inner, outer):
    """Extract one literal path per unit of certified flow."""
    routed = [Counter() for _ in range(sink + 1)]
    for u in range(sink + 1):
        for k in range(flow.indptr[u], flow.indptr[u + 1]):
            amount = int(flow.data[k])
            if amount > 0:
                routed[u][int(flow.indices[k])] = amount
    paths = []
    used = set()
    while routed[source].total():
        previous = {source: source}
        queue = deque([source])
        while queue and sink not in previous:
            u = queue.popleft()
            for v, amount in routed[u].items():
                if amount and v not in previous:
                    previous[v] = u
                    queue.append(v)
        assert sink in previous
        reverse = []
        v = sink
        while v != source:
            u = previous[v]
            routed[u][v] -= 1
            if v < source and v % 2 == 0:
                reverse.append(hidden[v // 2])
            v = u
        ordered = list(reversed(reverse))
        assert ordered and used.isdisjoint(ordered)
        used.update(ordered)
        end_a = min(v for v in links[ordered[0]] if v in inner)
        end_b = min(v for v in links[ordered[-1]] if v in outer)
        path = [end_a, *ordered, end_b]
        assert all(b in links[a] for a, b in zip(path, path[1:]))
        paths.append(path)
    return paths


def separator(links, inner, outer, removable, *, paths=False):
    """Contract each protected terminal set and split deletable names by unit arcs."""
    hidden = tuple(sorted(removable))
    inner = frozenset(inner)
    outer = frozenset(outer)
    if not (inner and outer) or (inner & outer):
        raise ValueError('Terminals must be nonempty and disjoint')
    direct = next(((u, v) for u in sorted(inner) for v in links[u] if v in outer), None)
    if direct is not None:
        return {'status': 'no_finite_cut', 'width': None, 'witness': None, 'protected_meeting': direct}
    inf = len(hidden) + 1
    name_index = {v: i for i, v in enumerate(hidden)}
    source, sink = 2 * len(hidden), 2 * len(hidden) + 1
    starts, ends, weights = [], [], []

    def arc(a, b, capacity):
        starts.append(a)
        ends.append(b)
        weights.append(capacity)

    for v, i in name_index.items():
        arc(2 * i, 2 * i + 1, 1)
        near_inner, near_outer = False, False
        for w in links[v]:
            if w in name_index:
                arc(2 * i + 1, 2 * name_index[w], inf)
            elif w in inner:
                near_inner = True
            elif w in outer:
                near_outer = True
        if near_inner:
            arc(source, 2 * i, inf)
        if near_outer:
            arc(2 * i + 1, sink, inf)
    if not weights:
        return {'status': 'finite', 'width': 0, 'witness': []}
    net = csr_matrix((weights, (starts, ends)), shape=(sink + 1, sink + 1), dtype='int64')
    flow = maximum_flow(net, source, sink)
    residual = (net - flow.flow).tocsr()
    reachable = {source}
    queue = deque([source])
    while queue:
        u = queue.popleft()
        for slot in range(residual.indptr[u], residual.indptr[u + 1]):
            v = int(residual.indices[slot])
            if residual.data[slot] > 0 and v not in reachable:
                reachable.add(v)
                queue.append(v)
    cut = [v for v, i in name_index.items() if 2 * i in reachable and 2 * i + 1 not in reachable]
    width = int(flow.flow_value)
    assert width == len(cut) < inf and sink not in reachable
    result = {'status': 'finite', 'width': width, 'witness': cut}
    if paths:
        result['paths'] = cuts_from_flow(flow.flow.tocsr(), source, sink, hidden, links, inner, outer)
        assert len(result['paths']) == width
    return result


def radial(links, depth, r, *, paths=False):
    if max(depth) < 2 * r:
        raise ValueError('The specified outer step sphere is empty')
    inner, outer, removable = [], [], []
    spheres = Counter()
    for v, d in enumerate(depth):
        if 0 <= d <= r:
            inner.append(v)
        elif d >= 2 * r:
            outer.append(v)
        elif r < d < 2 * r:
            removable.append(v)
            spheres[d] += 1
    minimum = min(spheres[d] for d in range(r + 1, 2 * r))
    cut = separator(links, inner, outer, removable, paths=paths)
    assert cut['status'] == 'finite' and 0 < cut['width'] <= minimum
    assert not reaches(links, inner, set(outer), set(cut['witness']))
    return cut | {'r': r, 'sphere_counts': [spheres[d] for d in range(r + 1, 2 * r)],
                  'min_sphere': minimum, 'gap': minimum - cut['width']}


def fixed_terminal(links, old_depth, r):
    inner = {v for v, d in enumerate(old_depth) if 0 <= d <= r}
    outer = {v for v, d in enumerate(old_depth) if d >= 2 * r}
    cut = separator(links, inner, outer, set(range(len(links))) - inner - outer)
    if cut['status'] == 'finite':
        assert not reaches(links, inner, outer, set(cut['witness']))
    return cut
