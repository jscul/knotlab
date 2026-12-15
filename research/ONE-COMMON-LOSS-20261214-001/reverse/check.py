"""Seed replays with legal single changes, global draw prices and surviving watches."""

from argparse import ArgumentParser
from fractions import Fraction
from math import prod
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "PASS-THE-ODDS-20261214-001/repeat"))
from replay import Decisions, OPENING, START, apply, degree, offers, seed, six, truth


class Tape:
    def __init__(self, changed):
        self.diagram = Decisions()
        self.stage = seed(self.diagram)
        self.prices = []
        for x, y in OPENING:
            self.pay(x, y)
        a = self.pay(*START[:2])
        b = self.pay(*START[2:4])
        self.earlier_watch = (START[4], a[5])
        assert offers(self.diagram, self.stage, self.earlier_watch)
        self.c = self.pay(a[0], a[4] if changed else b[0])
        assert offers(self.diagram, self.stage, self.earlier_watch) == changed
        self.a, self.b = a, b

    def pay(self, x, y):
        pair = (x, y)
        assert set(pair) <= set(self.stage.live) and offers(self.diagram, self.stage, pair), pair
        self.prices.append(Fraction(2, len(self.stage.live) * degree(self.diagram, self.stage, x)))
        receipt = six(9 + 6 * (len(self.prices) - 1))
        self.stage = apply(self.diagram, self.stage, pair, receipt)
        return receipt

    def table(self, groups, parity):
        names = tuple(name for group in groups for name in group)
        result = truth(self.diagram, names, range(parity, len(names) + 1, 2))
        for group in groups:
            result = self.diagram.conjoin(result, truth(self.diagram, group, range(1, len(group))))
        return result

    def check_independent(self, groups, parity):
        names = {name for group in groups for name in group}
        self.check_exact(names, self.table(groups, parity))

    def check_exact(self, names, local):
        missing = self.diagram.negate(self.stage.allowed)
        outside = self.diagram.forget(missing, names)
        assert self.diagram.conjoin(outside, local) == missing

    def odd_four(self, group):
        i = self.pay(*group[:2])
        j = self.pay(*group[2:4])
        self.pay(i[0], j[0])

    def odd_six(self, group):
        i = self.pay(*group[:2])
        j = self.pay(*group[2:4])
        self.pay(i[0], j[0])
        self.pay(group[4], i[1])

    def output(self, route, changed, watch, expected):
        assert set(watch) <= set(self.stage.live)
        assert offers(self.diagram, self.stage, watch) == expected
        print(route, "rival" if changed else "actual", "births", len(self.prices),
              "old watch", watch, "permitted", expected, "global price", prod(self.prices))


def comparison(route, changed):
    t = Tape(changed)
    if route == "sixteen":
        y, z, bank = t.a, t.b, [t.c]
        start = 1
    else:
        source = t.pay(*START[4:6])
        old = t.pay(*source[:2])
        y = t.pay(source[2], old[0])
        if route == "five":
            # R3 (source) + X5 + fresh six, then remove the six at odd entrance.
            t.odd_six(y)
            groups = (source[3:], old[1:])
            if not changed:
                t.check_independent(groups, 1)
            watch = (source[4], old[2])
            assert offers(t.diagram, t.stage, watch)
            t.pay(source[3], old[1])
            t.output(route, changed, watch, changed)
            return
        z = t.pay(source[3], old[1])
        t.odd_four(old[2:])
        if not changed:
            t.check_independent((y, z), 1)
        else:
            # A single fixed exterior supports the entire opposite-total seed table.
            names = set(y + z)
            table = t.table((y, z), 0)
            bad = t.diagram.conjoin(table, t.stage.allowed)
            exterior = t.diagram.negate(t.diagram.forget(bad, names))
            assert exterior and t.diagram.conjoin(exterior, table)
        bank, start = [], 0
    for j in range(start, 3):
        bank.append(t.pay(y[j], z[j]))
    if not changed:
        t.check_independent((y[3:], z[3:], *bank), 0)
    watch = (z[4], bank[1][0])
    assert offers(t.diagram, t.stage, watch)
    t.pay(y[3], z[3])
    t.output(route, changed, watch, changed and route == "sixteen")


def comparison_at_three(route, changed):
    # The source comparison for the first link changes J. For the subsequent
    # link J is actual in both replays and only the cross of A,B is changed.
    t = Tape(changed and route == "three")
    s = t.pay(*START[4:6])
    a, b, c = [t.pay(*s[j:j + 2]) for j in (0, 2, 4)]
    source_watch = (c[2], b[1])
    assert offers(t.diagram, t.stage, source_watch)
    w = t.pay(*c[:2]) if changed and route != "three" else t.pay(a[0], b[0])
    if route == "three":
        t.output(route, changed, source_watch, changed)
        return
    assert offers(t.diagram, t.stage, source_watch) == changed
    t.odd_six(w)
    if not changed:
        t.check_independent((a[1:], b[1:]), 1)
    h = t.pay(a[1], b[1])
    if route == "triples":
        u = t.pay(a[2], b[2])
        t.odd_six(h)
        t.odd_six(u)
        r, v = a[3:], b[3:]
        if not changed:
            t.check_independent((r, v), 1)
        watch = (r[1], v[1])
        assert offers(t.diagram, t.stage, watch)
        t.pay(r[0], v[0])
    else:
        q = t.pay(b[2], h[0])
        v = t.pay(b[3], h[1])
        if not changed:
            t.check_independent((a[2:], h[2:], q, v), 1)
        u = t.pay(a[2], a[3])
        tail = a[4:]
        if not changed:
            ordinary = (h[2:], q, v)
            live = tail + u + h[2:] + q + v
            relation = truth(t.diagram, live, range(0, len(live) + 1, 2))
            for g in (u, *ordinary):
                relation = t.diagram.conjoin(relation, truth(t.diagram, g, range(1, len(g))))
            pair_constant = truth(t.diagram, tail, [0, 2])
            odd_issue = truth(t.diagram, u, [1, 3, 5])
            guard = t.diagram.negate(t.diagram.conjoin(pair_constant, odd_issue))
            t.check_exact(set(live), t.diagram.conjoin(relation, guard))
        watch = (tail[1], u[1])
        assert offers(t.diagram, t.stage, watch)
        t.pay(tail[0] if route == "guard-t" else u[0], h[2])
    t.output(route, changed, watch, changed)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    first = ("sixteen", "seed", "five")
    next_loss = ("three", "triples", "guard-t", "guard-u")
    parser.add_argument("routes", nargs="*", default=first + next_loss)
    args = parser.parse_args()
    for name in args.routes:
        if name not in first + next_loss:
            parser.error(f"unknown route {name}")
        for changed in (False, True):
            (comparison if name in first else comparison_at_three)(name, changed)
