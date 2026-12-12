"""Choose by shared names within a six and the knots grown from it."""
from collections import defaultdict
from itertools import combinations, product


def _parts(knots):
    # Only the initial six is truncated at the boundary. All later knots
    # have eight places. The order of the rows and places carries no role.
    rows = list(map(frozenset, knots))
    start, = (i for i, row in enumerate(rows) if len(row) == 6)
    owners = defaultdict(set)
    free = [set() for _ in rows]
    for i, row in enumerate(rows):
        for name in row:
            owners[name].add(i)
    shared = [defaultdict(int) for _ in rows]
    for name, sites in owners.items():
        if len(sites) == 1:
            i, = sites
            free[i].add(name)
        else:
            i, j = sites
            shared[i][j] += 1
            shared[j][i] += 1

    # Include all ties simultaneously. Two shared names into the known
    # portion identify both suppliers, with multiplicity if they coincide.
    known = {start}
    parents = {}
    while len(known) < len(rows):
        ready = {i: shared[i].keys() & known for i in range(len(rows))
                 if i not in known and sum(n for j, n in shared[i].items() if j in known) == 2}
        assert ready
        parents.update(ready)
        known.update(ready)
    doubles = [set() for _ in rows]
    crosses = [set() for _ in rows]
    for i, suppliers in parents.items():
        for j in suppliers:
            (doubles if len(suppliers) == 1 else crosses)[j].add(i)
    return start, free, doubles, crosses


def read(knots):
    """The two-report preference. Input is only an unordered collection of rows."""
    return _choose(knots, third_double=False, one_more=False)


def control(knots):
    """Take three doubles if possible, and check one repetition further."""
    return _choose(knots, third_double=True, one_more=True)


def _choose(knots, *, third_double, one_more):
    root, free, doubles, crosses = _parts(knots)

    def give(choices=(), compare=()):
        offers = set()
        for a, b in choices:
            pairs = combinations(free[a], 2) if a == b else product(free[a], free[b])
            offers.update(tuple(sorted(p)) for p in pairs)
        comparisons = set()
        if compare:
            assert all(len(free[i]) == 6 for i in compare)
            comparisons.add(tuple(sorted(tuple(sorted(free[i])) for i in compare)))
        return dict(offers=offers, comparisons=comparisons)

    d, s = doubles[root], crosses[root]
    if not d:
        return give([(root, root)])
    if len(d) == 1:
        u, = d
        return give([(root, u if len(s) < 2 else root)])
    if len(d) == 2 and not s:
        if third_double:
            return give([(root, root)])
        return give((root, u) for u in d)
    if len(d) == 3:
        # The alternate preparation uses any two of three interchangeable
        # products. Only they share a cross child with each other.
        used = {i for i in d for j in d - {i} if crosses[i] & crosses[j]}
        if not used:
            return give(combinations(d, 2))
        q, = d - used
    else:
        # In the main rule only one double child ever supplies a cross
        # with the initial group. Its twin carries the earlier distinction.
        q, = (i for i in d if not (s & crosses[i]))

    # Follow the present chain of double children, not the order of writes.
    # At a report the next group is still untouched. Only the control
    # demands a third report.
    initial = q
    predecessor = None
    while True:
        d, s = doubles[q], crosses[q]
        if not d:
            return give([(q, q)])
        if len(d) == 1:
            u, = d
            if not s:
                return give([(q, u)])
            if len(s) == 1:
                t, = s
                return give([(q, t)])
            return give([(q, q)])
        u, = (i for i in d if crosses[i] & s)
        v, = d - {u}
        w, = s - crosses[u]
        if not doubles[v]:
            stop = predecessor is not None and (not one_more or predecessor != initial)
            return give(() if stop else [(v, v)], (w, v))
        predecessor, q = q, v
