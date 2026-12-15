"""Seed replays putting the same issue on different sides of a two-ternary loss."""

from argparse import ArgumentParser
from math import prod
from pathlib import Path
import sys

RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / 'ONE-COMMON-LOSS-20261214-001/reverse'))
from check import Decisions, START, Tape, offers, seed, truth


def check_target(t, arms):
    a, b, c, w, d, e, f, z = arms
    roster = tuple(x for arm in arms for x in arm)
    relation = t.table(arms, 1)
    def odd(arm):
        return truth(t.diagram, arm, range(1, len(arm) + 1, 2))
    for single, bank in ((a, b+c+w), (d, e+f+z)):
        excluded = t.diagram.conjoin(odd(single), odd(bank))
        relation = t.diagram.conjoin(relation, t.diagram.negate(excluded))
    t.check_exact(set(roster), relation)


def seed_example():
    class Original(Tape):
        def __init__(self):
            self.diagram = Decisions()
            self.stage = seed(self.diagram)
            self.prices = []
    t = Original()
    v, a, b, c = [t.pay(i, i+1) for i in (1, 3, 5, 7)]
    w = t.pay(b[0], c[0])
    d, e, f = [t.pay(*v[j:j+2]) for j in (0, 2, 4)]
    z = t.pay(e[0], f[0])
    check_target(t, (a, b[1:], c[1:], w, d, e[1:], f[1:], z))
    watch = (d[2], w[0])
    assert offers(t.diagram, t.stage, watch)
    t.pay(a[0], b[1])
    t.output("original", False, watch, False)


def placement(mode, extended=False):
    t = Tape(changed=(mode == "J"))
    r = t.pay(*START[4:6])
    s = t.pay(*r[:2])
    y = t.pay(r[2], s[0])
    b = t.pay(s[1], y[0])
    c = t.pay(s[2], y[1])
    upper = t.pay(b[0], c[0])
    t.odd_four(y[2:])
    anchor, other = r[3:], s[3:]
    b, c = b[1:], c[1:]
    if mode != "J":
        t.check_independent((anchor, other, b, c, upper), 0)
    a, v, discard = [t.pay(*upper[j:j+2]) for j in (0, 2, 4)]
    t.odd_six(discard)
    if extended:
        middle, successor, discard = [t.pay(*v[j:j+2]) for j in (0, 2, 4)]
        t.odd_six(discard)
        v = successor
    d, e, f = [t.pay(*v[j:j+2]) for j in (0, 2, 4)]
    z = t.pay(e[0], f[0])
    earlier = (anchor[1], b[0])
    assert offers(t.diagram, t.stage, earlier)
    if mode == "h":
        w = t.pay(*d[:2])
    else:
        w = t.pay(anchor[0], other[0])
    assert offers(t.diagram, t.stage, earlier) == (mode != "actual")
    print(mode, "intermediate", len(t.prices), earlier,
          "permitted", mode != "actual", "global price", prod(t.prices))
    if mode == "J":
        return
    if mode == "actual":
        arms = (a, b, c, w, d, e[1:], f[1:], z)
        if extended:
            all_groups = arms + (middle,)
            relation = t.table(all_groups, 1)
            aggregates = (a, d, middle, b + c + w, e[1:] + f[1:] + z)
            odd = [truth(t.diagram, g, range(1, len(g) + 1, 2)) for g in aggregates]
            for j, p in enumerate(odd):
                for q in odd[:j]:
                    relation = t.diagram.conjoin(relation, t.diagram.negate(t.diagram.conjoin(p, q)))
            t.check_exact({x for g in all_groups for x in g}, relation)
        else:
            check_target(t, arms)
    watch = (d[2], w[0])
    assert offers(t.diagram, t.stage, watch)
    t.pay(a[0], b[0])
    t.output("three ternaries" if extended else "two ternaries", mode == "h", watch, mode == "h")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("modes", nargs="*", default=["original", "actual", "J", "h"])
    for mode in parser.parse_args().modes:
        if mode == "original":
            seed_example()
        elif mode in ("actual", "J", "h"):
            placement(mode)
        elif mode in ("actual-long", "J-long", "h-long"):
            placement(mode.split("-")[0], True)
        else:
            parser.error(mode)
