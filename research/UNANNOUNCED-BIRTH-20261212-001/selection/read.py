"""Two fixed preferences. The input is only the current unordered eight-name knots."""

from collections import Counter, defaultdict
from itertools import combinations, product


def _structure(knots):
    owners = defaultdict(list)
    adj = {}
    free = {}
    for i, row in enumerate(knots):
        assert len(set(row)) == 8
        adj[i] = Counter()
        free[i] = set()
        for name in row:
            owners[name].append(i)
    for v, sites in owners.items():
        if len(sites) == 1:
            free[sites[0]].add(v)
        else:
            i, j = sites
            adj[i][j] += 1
            adj[j][i] += 1

    def linked(i, m):
        return {j for j, n in adj[i].items() if n == m}

    # Fix the stable incidences within the six older knots. No seed is marked.
    s, = (i for i in adj if not free[i] and len(linked(i, 2)) == 3)
    singles, doubled = linked(s, 1), linked(s, 2)
    y, = (i for i in doubled if linked(i, 1) & singles)
    z, = singles & linked(y, 1)
    f, = singles - {z}
    twins = doubled - {y}

    # Read the two input incidences of each remaining knot. Ties neither
    # order independent births nor affect the directions of the incidences.
    base = {s} | singles | doubled
    inputs = {}
    known = set(base)
    children = {i: set() for i in adj}
    while remaining := adj.keys() - known:
        ready = {i for i in remaining if sum(adj[i][j] for j in adj[i].keys() & known) == 2}
        assert ready
        for i in ready:
            inputs[i] = adj[i].keys() & known
            for j in inputs[i]:
                children[j].add(i)
        known.update(ready)
    return free, inputs, children, y, f, twins


def _ordinary(inputs, children, y, f, twins, openings):
    """Return all ordinary choices if the present incidences call for one."""
    # Exactly one double on Y, then just the two kinds of crossings.
    if len(children[y]) != 1 or len(openings) > 2:
        return set()
    b, = children[y]
    if inputs[b] != {y}:
        return set()
    tail = inputs.keys() - {b} - openings
    if any(f not in inputs[i] or not inputs[i] & openings for i in tail):
        return set()
    if not openings:
        return set(product([f], twins))
    used_twins = set().union(*(inputs[i] - {f} for i in openings))
    if len(used_twins) != 1:
        return set()
    if len(openings) == 1:
        return set(product([f], used_twins)) if not tail else set()
    used = set().union(*(inputs[i] - {f} for i in tail))
    if not tail:
        return set(product([f], openings))
    if len(used) != 1:
        return set()
    if len(tail) == 1:
        return set(product([f], used))
    return {(f, f)} if len(tail) == 2 else set()


def read(knots):
    """All allowed choices of this preference on the registered family."""
    return _read(knots, short=False)


def read_short(knots):
    """The review variant. Only the continuation with F exhausted changes."""
    return _read(knots, short=True)


def _read(knots, *, short):
    free, inputs, children, y, f, twins = _structure(knots)

    def report(choices=(), comparison=None):
        # Sorting encodes sets only. It never selects a name or group.
        offers = {tuple(sorted((u, v))) for a, b in choices for u in free[a]
                  for v in free[b] if u != v}
        comparisons = set()
        if comparison is not None:
            assert all(len(free[i]) == 6 for i in comparison)
            comparisons.add(tuple(sorted(tuple(sorted(free[i])) for i in comparison)))
        return dict(offers=offers, comparisons=comparisons)

    openings = {i for i in children[f] if inputs[i] & twins}
    ordinary = _ordinary(inputs, children, y, f, twins, openings)
    if ordinary:
        return report(ordinary)

    if not free[f]:
        # The ordinary fifth choice may itself have been supplied.
        # Use both opening lineages, whichever one came first.
        later = {i for i in children[f] if inputs[i] & openings}
        unused, = openings - set().union(*(inputs[i] for i in later))
        together = {i for i in children[unused] if inputs[i] & later}
        if not together:
            return report(product([unused], later))
        r, = together
        if short:
            last, = (i for i in children[f] if inputs[i] == {f})
            if not children[last]:
                return report([(last, last)])
            t, = children[last]
            if not children[t]:
                return report([(t, t)], (r, t))
            if len(children[r]) < 2:
                return report([(r, r)])
            return report(comparison=children[r])
        if not children[r]:
            return report([(r, r)])

    eligible = openings or {f}
    while later := set().union(*(children[i] for i in eligible)) - eligible:
        eligible = eligible | later

    # A double on P followed by a cross on P and its child D makes a
    # persistent mark. This takes priority over any later bare doubles.
    marked = {(p, d) for p in eligible if len(children[p]) == 2
              for d in children[p] if inputs[d] == {p}
              and children[p] & children[d]}
    if not marked:
        initial = {(p, d) for p in eligible if len(children[p]) == 1
                   for d in children[p] if inputs[d] == {p}}
        if initial:
            return report(initial)
        if len(openings) == 3:
            combined = {i for i in eligible if len(inputs[i] & openings) == 2}
            if not combined:
                return report(combinations([i for i in openings if len(free[i]) == 6], 2))
            return report((i, i) for i in combined)
        return report((i, i) for i in eligible if len(free[i]) == 6)

    (p, d), = marked
    crosses = {i for i in children[d] if len(inputs[i]) == 2}
    # Only the last cross has yet to supply a name to another such cross.
    r, = (i for i in crosses if not children[i] & crosses)
    if len(free[d]) > 2:
        return report([(d, r)])
    if free[d]:
        return report([(d, d)])

    t, = children[d] - crosses
    if not children[t]:
        return report([(t, t)], (r, t))
    if len(children[r]) < 2:
        return report([(r, r)])
    return report(comparison=children[r])
