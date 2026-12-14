"""When One Loss Causes Two. Python 3.9+, standard library only.

Build the *allowed* relation by existentially projecting the spent names.
No menu theorem, parity update, factorization, or study code is used to
infer a meeting. Integer labels start at 1. Birth k issues 6k+3,...,6k+8.
"""

from fractions import Fraction
from functools import cache
from itertools import product
from math import prod


class Relation:
    """Reduced ordered binary decision diagrams. 0 refuses and 1 allows."""

    def __init__(self):
        self.nodes = [(float("inf"), 0, 0), (float("inf"), 1, 1)]
        self.unique = {}
        self.apply = cache(self._apply)
        self.fix = cache(self._fix)

    def node(self, name, lo, hi):
        if lo == hi:
            return lo
        assert name < min(self.nodes[lo][0], self.nodes[hi][0])
        key = name, lo, hi
        if key not in self.unique:
            self.unique[key] = len(self.nodes)
            self.nodes.append(key)
        return self.unique[key]

    def _apply(self, union, f, g):
        if f == g:
            return f
        if min(f, g) < 2:
            if union:
                return 1 if 1 in (f, g) else max(f, g)
            return 0 if 0 in (f, g) else max(f, g)
        i, a, b = self.nodes[f]
        j, c, d = self.nodes[g]
        if i < j:
            c = d = g
        if j < i:
            a = b = f
        return self.node(min(i, j), self.apply(union, a, c), self.apply(union, b, d))

    def _fix(self, f, name, bit):
        i, a, b = self.nodes[f]
        if i > name:
            return f
        if i == name:
            return b if bit else a
        return self.node(i, self.fix(a, name, bit), self.fix(b, name, bit))

    def rule(self, names, ones=0):
        if not names:
            return int(ones % 2 == 1 or ones in (0, 8))
        return self.node(names[0], self.rule(names[1:], ones),
                         self.rule(names[1:], ones + 1))

    def attach(self, f, pair, issued):
        x, y = pair
        allowed = 0
        for a, b in product((0, 1), repeat=2):
            old = self.fix(self.fix(f, x, a), y, b)
            both = self.apply(False, old, self.rule(issued, a + b))
            allowed = self.apply(True, allowed, both)
        return allowed

    def meet(self, f, pair):
        # Could an extra birth leave any word unextendible? For each of
        # the seven possible output weights, compare the allowed old
        # completions simultaneously, reading all other names in lockstep.
        @cache
        def refused(roots):
            if 1 in roots:
                return False
            if all(r == 0 for r in roots):
                return True
            v = min(self.nodes[r][0] for r in roots)
            if v in pair:
                pos = pair.index(v)
                return refused(tuple(self.nodes[r][1 + bits[pos]]
                                     if self.nodes[r][0] == v else r
                                     for r, bits in zip(roots, completions)))
            return any(refused(tuple(self.nodes[r][i] if self.nodes[r][0] == v else r
                                     for r in roots)) for i in (1, 2))

        for ones in range(7):
            completions = [(a, b) for a, b in product((0, 1), repeat=2)
                           if (ones+a+b) % 2 == 1 or ones+a+b in (0, 8)]
            refused.cache_clear()
            if refused((f,) * len(completions)):
                return True
        return False

    def rewind(self, mark):
        # Discard only temporary nodes from a finished omission.
        self.apply.cache_clear()
        self.fix.cache_clear()
        for key in self.nodes[mark:]:
            del self.unique[key]
        del self.nodes[mark:]

    def check(self, f, names):
        # Every one-name projection must allow every remaining word.
        # Direct check without materializing a projection for each name:
        # in a reduced diagram, two refused words a single flip apart
        # either skip that name or follow both children to a common refusal.
        assert f not in (0, 1)
        seen = set()

        @cache
        def common(x, y):
            if 1 in (x, y):
                return False
            if x == y or min(x, y) == 0:
                return True
            i, a, b = self.nodes[x]
            j, c, d = self.nodes[y]
            if i < j:
                c = d = y
            if j < i:
                a = b = x
            return common(a, c) or common(b, d)

        def visit(x, offset):
            if x == 1 or (x, offset) in seen:
                return
            seen.add((x, offset))
            if x == 0:
                assert offset == len(names)
                return
            i, a, b = self.nodes[x]
            assert i == names[offset] and not common(a, b)
            visit(a, offset + 1)
            visit(b, offset + 1)

        visit(f, 0)
        common.cache_clear()


def outputs(k):
    return tuple(range(6*k + 3, 6*k + 9))


def history(depth):
    rows, children = {}, {}

    def pay(pair):
        k = len(rows) + 1
        rows[k] = tuple(pair)
        return outputs(k)

    for pair in [(1, 2), (3, 9), (4, 10), (5, 11), (6, 7)]:
        q = pay(pair)
    b, d, c = pay(q[:2]), pay(q[2:4]), pay(q[4:])
    p, s = pay(b[:2]), pay(b[2:4])
    t, w = pay(p[:2]), pay((b[4], p[2]))
    pay((t[0], w[0]))
    pay((s[0], p[3]))
    root_watch = c[0], d[0]
    todo = [(14, (c, d))]
    for _ in range(depth):
        following = []
        for parent, groups in todo:
            children[parent] = []
            for group in groups:
                u, v = pay(group[:2]), pay(group[2:4])
                pay((u[0], v[0]))
                child = len(rows)
                children[parent].append((child, (group[4], u[1])))
                following.append((child, (u[1:], v[1:])))
            pay(outputs(parent)[:2])
        todo = following
    assert len(rows) == 14 + 7*(2**depth - 1)
    return rows, children, root_watch


def verify():
    rows, children, root_watch = history(3)
    diagram = Relation()
    seed = tuple(range(1, 9))
    states = {0: (set(seed), diagram.rule(seed))}
    diagram.check(states[0][1], seed)

    def step(state, k):
        names, f = state
        pair, new = set(rows[k]), outputs(k)
        assert len(pair) == 2 and pair <= names and names.isdisjoint(new)
        names = (names - pair).union(new)
        diagram.apply.cache_clear()
        diagram.fix.cache_clear()
        g = diagram.attach(f, rows[k], new)
        diagram.check(g, sorted(names))
        return names, g

    def status(state, pair):
        names, f = state
        assert len(set(pair)) == 2 and set(pair) <= names
        return diagram.meet(f, pair)

    for k in rows:
        states[k] = step(states[k-1], k)
    assert status(states[13], root_watch) and not status(states[14], root_watch)
    print(f"Root 14 removes {root_watch}.")
    mark = len(diagram.nodes)
    for parent, targets in children.items():
        assert len(targets) == 2
        retirement = targets[-1][0] + 1
        used = set(outputs(parent))
        assert set(rows[retirement]) <= used
        assert all(used.isdisjoint(rows[k]) for k in range(parent+1, retirement))
        omitted = states[parent-1]
        watches = dict(targets)
        for k in range(parent+1, retirement):
            before = omitted
            omitted = step(before, k)
            if k in watches:
                watch = watches[k]
                assert status(states[k-1], watch) and not status(states[k], watch)
                assert status(before, watch) and status(omitted, watch)
                assert all(g > retirement for g, _ in children.get(k, []))
                print(f"{parent:2} -> {k:2}  watch {watch}  actual yes/no  omission yes/yes")
        diagram.rewind(mark)
    # Negative control. The same watch at birth 20 still disappears if
    # just its earlier sibling is absent. No output of 17 is needed here.
    other = states[16]
    for k in (18, 19):
        other = step(other, k)
    child, watch = children[14][1]
    assert child == 20 and status(other, watch)
    assert not status(step(other, child), watch)
    print("Control: omit 17 instead at birth 20, same watch yes/no.")
    diagram.rewind(mark)
    count = len(children)
    print(f"{len(rows)} births, {2*count} direct links, {count} first uses of parent outputs.")

    def menus(first, last, family):
        # Count both endpoints' partners among ALL actual names. Check
        # they coincide apart from the endpoint, including family isolation.
        sizes = []
        for k in range(first, last+1):
            names, _ = state = states[k-1]
            x, y = rows[k]
            assert {x, y} <= family
            around = [{j for j in names if j == i or status(state, (i, j))}
                      for i in (x, y)]
            assert around[0] == around[1] and around[0] <= family
            sizes.append((len(family), len(around[0])))
            family = (family - {x, y}).union(outputs(k))
        return sizes

    opening = menus(6, 21, set(outputs(5)))
    following = menus(22, 28, (set(outputs(15) + outputs(16) + outputs(17))
                               - set(rows[17])))
    choices = [20, 3, 36, 10, 3, 36, 15]

    def chance(sizes, counts):
        assert len(sizes) == len(counts)
        return prod(Fraction(2*a, m*(c-1)) for (m, c), a in zip(sizes, counts))

    p0 = chance(opening, [1]*16)
    fixed = chance(following, [1]*7)
    p = chance(following, choices)
    print("Opening menu sizes:", [c for m, c in opening])
    print("Later menu sizes:  ", [c for m, c in following])
    print(f"Opening {p0}, later fixed slots {fixed}, later flexible slots {p}.")
    assert p0 == Fraction(1, 10817811549395939093747510211802734375)
    assert fixed == Fraction(1, 11136020797440000)
    assert p == Fraction(9, 2864202880)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so all checks execute.")
    verify()
