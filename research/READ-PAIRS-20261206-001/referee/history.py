"""Independent chronological fixture from spiral strips and the two physical knots per square."""

from collections import Counter
from itertools import combinations


CARDINAL = ((1, 0), (0, 1), (-1, 0), (0, -1))


def shift(p, q):
    return p[0] + q[0], p[1] + q[1]


def coordinates():
    point, phase = (0, 0), 0
    yield point
    while True:
        for _ in range(1 + phase // 2):
            point = shift(point, CARDINAL[phase % 4])
            yield point
        phase += 1


def side(a, b):
    return tuple(sorted((a, b)))


def tape(roles, limit, positions=None):
    a0, b0, c0 = roles
    names = {(0, 0): a0, (1, 0): b0, (1, 1): c0}
    counts, rows, births = Counter(), [], []
    for s in coordinates():
        a, b, c, d = [shift(s, t) for t in ((0, 0), (1, 0), (1, 1), (0, 1))]
        halves = ((a, b, c), (a, d, c))
        if not rows:
            front, payer = halves[0], None
        else:
            sides = (side(a, b), side(b, c), side(c, d), side(d, a))
            known = [pair for pair in sides if counts[pair] == 1]
            assert 1 <= len(known) <= 2
            payer = next((e for e in known if e[0][1] == e[1][1]), known[0])
            front, = [h for h in halves if set(payer) <= set(h)]
        for h, paid in ((front, payer), (next(t for t in halves if t != front), side(a, c))):
            old_third = None
            if rows:
                assert counts[paid] == 1
                z, = set(h).difference(paid)
                old_third = names.get(z)
                paid = side(*[names[p] for p in paid])
            for p in h:
                if p not in names:
                    names[p] = len(names)
            physical = tuple(sorted(names[p] for p in h))
            assert physical not in rows
            births.append((paid, old_third))
            rows.append(physical)
            counts.update(side(*p) for p in combinations(h, 2))
            if len(rows) == limit + 1:
                if positions is not None:
                    positions.update({v:p for p,v in names.items()})
                return rows, births


def readings(roles, limit, *, distinct=False):
    rows, births = tape(roles, limit)
    ownership = Counter()
    recorded = set()
    for i in range(1, limit + 1):
        write = rows[i - 1]
        recorded.update(write)
        ownership.update(combinations(write, 2))
        candidates = tuple(p for p, n in sorted(ownership.items()) if n == 1)
        assert len(candidates) == 2 * len(recorded) - i - 2
        if i == 1 and not distinct:
            expected = {p: None for p in candidates}
        elif i == 2 and not distinct:
            paid = births[1][0]
            opposite, = set(roles).difference(paid)
            expected = {side(opposite, v): None for v in paid}
        else:
            p, z = births[i]
            expected = {p: z}
        assert expected.keys() <= set(candidates)
        yield rows[:i], candidates, expected, tuple(sorted(recorded))
