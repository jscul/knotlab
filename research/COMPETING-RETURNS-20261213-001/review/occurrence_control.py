"""Check named losses under a non-level order from the raw eight-slot roster."""

import argparse
from collections import Counter
from dataclasses import dataclass

from pysat.solvers import Solver


@dataclass(frozen=True)
class Birth:
    pair: tuple
    output: tuple


@dataclass(frozen=True)
class Parent:
    index: int
    receipt: tuple
    fives: tuple


def fixture():
    rows = []
    links = []

    def pay(x, y):
        first = 9 + 6 * len(rows)
        output = tuple(range(first, first + 6))
        rows.append(Birth((x, y), output))
        return output

    for pair in ((1, 2), (3, 9), (4, 10), (5, 11), (6, 7)):
        q = pay(*pair)
    b, d, c = [pay(*q[i:i+2]) for i in (0, 2, 4)]
    i = pay(*b[:2])
    s = pay(*b[2:4])
    t = pay(*i[:2])
    w = pay(b[4], i[2])
    pay(t[0], w[0])
    h = pay(s[0], i[3])
    root = len(rows) - 1
    assert root == 13

    def enter(q):
        a = pay(*q[:2])
        b = pay(*q[2:4])
        receipt = pay(a[0], b[0])
        child = len(rows) - 1
        links.append((root, child, (q[4], a[1])))
        return Parent(child, receipt, (a[1:], b[1:]))

    def daughter(parent, side):
        v = parent.fives[side]
        u = pay(v[4], v[2])
        x = pay(v[1], v[3])
        receipt = pay(u[5], x[2])
        child = len(rows) - 1
        links.append((parent.index, child, (u[0], v[0])))
        return Parent(child, receipt, (u[:5], x[:2] + x[3:]))

    def retire(parent):
        pay(*parent.receipt[:2])

    left, right = enter(c), enter(d)
    pay(*h[:2])
    pay(*c[4:])  # Redeem the old opposite pair in the left child's exterior.
    left_a, left_b = daughter(left, 1), daughter(left, 0)
    retire(left)
    pay(left.fives[1][0], left.receipt[2])  # Use the inactive family's singleton.
    daughter(left_b, 0)  # Half the sister's block has now happened.
    daughter(left_a, 1)
    daughter(left_a, 0)
    retire(left_a)
    daughter(left_b, 1)
    retire(left_b)
    right_start = len(rows)
    daughter(right, 0)
    daughter(right, 1)
    retire(right)
    return rows, links, root, (c[0], d[0]), right, right_start


class MissingQuery:
    """Forbid every feasible single constant exception after testing total parity."""

    def __init__(self, rows):
        self.holders = [set(range(1, 9))]
        self.adjacent = [Counter()]
        owner = {x: 0 for x in self.holders[0]}
        for row in rows:
            v = len(self.holders)
            self.holders.append(set(row.output))
            self.adjacent.append(Counter())
            for x in row.pair:
                old = owner[x]
                self.holders[old].remove(x)
                self.adjacent[v][old] += 1
                self.adjacent[old][v] += 1
            for x in row.output:
                assert x not in owner
                owner[x] = v
        self.live = set().union(*self.holders)
        self.total = 1 ^ (len(self.holders) % 2)

    def rest(self, v):
        remaining = set(range(len(self.holders))) - {v}
        while remaining:
            component = {remaining.pop()}
            todo = list(component)
            while todo:
                new = self.adjacent[todo.pop()].keys() & remaining
                remaining.difference_update(new)
                component.update(new)
                todo.extend(new)
            yield component

    def offered(self, pair):
        assert len(set(pair)) == 2 and set(pair) <= self.live
        clauses = []
        parities = {}
        next_var = max(self.live)

        def parity(names):
            nonlocal next_var
            key = tuple(sorted(names))
            if len(key) == 1:
                return key[0]
            if key not in parities:
                a, b = parity(key[:-1]), key[-1]
                next_var += 1
                z = next_var
                clauses.extend(([a, b, -z], [-a, -b, -z], [-a, b, z], [a, -b, z]))
                parities[key] = z
            return parities[key]

        total_var = parity(self.live)
        clauses.append([total_var if self.total else -total_var])
        for v, exterior in enumerate(self.holders):
            components = []
            for comp in self.rest(v):
                names = set().union(*(self.holders[w] for w in comp))
                offset = len(comp) % 2
                if 2 * len(names) > len(self.live):
                    names = self.live - names
                    offset ^= self.total
                attachments = sum(self.adjacent[v][w] for w in comp) % 2
                components.append((names, offset, attachments))
            for bit in (0, 1):
                row = [({x}, bit) for x in exterior]
                row.extend((names, offset ^ (bit * joins))
                           for names, offset, joins in components)
                for flips in (set(), set(pair)):
                    forbid = []
                    for names, value in row:
                        required = value ^ (len(flips & names) % 2)
                        if not names:
                            if required:
                                break
                            continue
                        literal = parity(names)
                        forbid.append(-literal if required else literal)
                    else:
                        clauses.append(forbid)
        with Solver(name="cadical195", bootstrap_with=clauses) as solver:
            return solver.solve()


def cut(rows, end, source=None):
    return MissingQuery([r for j, r in enumerate(rows[:end]) if j != source])


def check(limit):
    rows, links, root, root_watch, right, right_start = fixture()
    assert cut(rows, root).offered(root_watch)
    assert not cut(rows, root + 1).offered(root_watch)
    for j, row in enumerate(rows[:limit]):
        assert cut(rows, j).offered(row.pair), ("unavailable actual inputs", j, row)
    tested = 0
    retained = set()
    for source, target, watch in links:
        if target >= limit:
            continue
        for j in range(source + 1, target + 1):
            if (source, j) not in retained:
                assert cut(rows, j, source).offered(rows[j].pair), (source, j, rows[j])
                retained.add((source, j))
        answers = tuple(cut(rows, target + after, absent).offered(watch)
                        for absent in (None, source) for after in (0, 1))
        assert answers == (True, False, True, True), (source, target, watch, answers)
        tested += 1
    print(f"{tested} named links through {min(len(rows), limit)} legal births, "
          f"{len(retained)} distinct retained input checks")
    if limit < len(rows):
        return
    target, watch = next((f, w) for h, f, w in links if h == right.index)
    first = 9 + 6 * len(rows)
    early = Birth(right.receipt[2:4], tuple(range(first, first+6)))
    changed = rows[:right_start] + [early] + rows[right_start:]
    assert cut(changed, target + 1).offered(watch)
    assert not cut(changed, target + 2).offered(watch)
    try:
        cut(changed, target + 2, right.index)
    except KeyError as error:
        assert error.args[0] == early.pair[0]
    else:
        raise AssertionError("the receipt was spent after its producer was omitted")
    print("early receipt use retained the physical loss and invalidated its omission")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=51)
    check(parser.parse_args().limit)
