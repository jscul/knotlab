"""The recovery preference. The only argument is a collection of eight-name knots."""

from collections import Counter, defaultdict
from itertools import combinations, product


def sharing(knots):
    # Integers used within this call only index the unordered input.
    knots = [frozenset(knot) for knot in knots]
    owners = defaultdict(list)
    for i, knot in enumerate(knots):
        assert len(knot) == 8
        for v in knot:
            owners[v].append(i)
    free = {i: set() for i in range(len(knots))}
    adj = {i: Counter() for i in free}
    for v, sites in owners.items():
        if len(sites) == 1:
            free[sites[0]].add(v)
        else:
            x, y = sites
            adj[x][y] += 1
            adj[y][x] += 1
    return free, adj


def read(knots):
    """For the registered family only. No inference about unrelated inputs."""
    return _choose(knots, repeat=True)


def unique(knots):
    """Stricter control. A distinct fixed rule, also on current holdings alone."""
    return _choose(knots, repeat=False)


def _choose(knots, *, repeat):
    free, adj = sharing(knots)
    full = {x for x in free if not free[x]}

    def links(x, multiplicity):
        return {y for y, m in adj[x].items() if m == multiplicity}

    # Three doubled neighbors identify the old exhausted knot S.
    s, = (x for x in full if len(links(x, 2)) == 3)
    singles, doubles = links(s, 1), links(s, 2)
    y, = (x for x in doubles if links(x, 1) & singles)
    z, = links(y, 1) & singles
    f, = singles - {z}
    g, = (x for x in doubles - {y} if len((links(x, 1) & links(f, 1)) - {s}) >= 2)
    a, = doubles - {y, g}
    fresh = {x for x in free if len(free[x]) == 6 and not links(x, 2) & {s, y, a}}

    def report(choices=(), comparisons=()):
        # Sorting only represents an unordered pair or a set of names.
        return dict(offers={tuple(sorted((u, v))) for i, j in choices
                            for u in free[i] for v in free[j] if u != v},
                    comparisons={(tuple(sorted(free[i])), tuple(sorted(free[j])))
                                 for i, j in comparisons})

    if full == {s}:
        # No need to distinguish any of the outputs being combined.
        if len(fresh) >= 2:
            return report(combinations(fresh, 2))
        partner, = fresh
        x = g if links(f, 2) else f
        assert len(free[x]) in (2, 3, 4)
        return report([(x, x if len(free[x]) == 2 else partner)])

    x, = full & {f, g}
    if full - {s, x}:
        # The original return has two interchangeable choices, the control one.
        r, = full - {s, x}
        t, = fresh & links(r, 2)
        return report(comparisons=product(fresh & links(r, 1), [t]))

    # A fresh double on X is still waiting, or has already been used.
    waiting = fresh & links(x, 2)
    if waiting:
        t, = waiting
        if fresh & links(x, 1):
            r, = fresh & links(x, 1)
            return report([(r, r)], [(r, t)])
        return report([(t, t)])

    # The two doubles have been made. A fresh double off the single
    # neighbor of X identifies the first cross. Later the cross itself
    # identifies both participants, and the remaining pair finishes it.
    initial = {(r, u) for u in fresh for r in links(u, 2) & links(x, 1)}
    if initial:
        choice, = initial
        return report([choice])
    if not repeat:
        # Use the one fresh single neighbor of R, including its new output.
        (r, w), = {(r, w) for w in fresh for r in links(w, 1) & links(x, 1)}
        assert len(free[r]) in (2, 3)
        return report([(r, r if len(free[r]) == 2 else w)])
    matches = {(r, u) for w in fresh for r in links(w, 1) & links(x, 1)
               for u in links(w, 1) & links(r, 2)}
    (r, u), = matches
    assert len(free[r]) in (2, 3)
    return report([(r, r if len(free[r]) == 2 else u)])
