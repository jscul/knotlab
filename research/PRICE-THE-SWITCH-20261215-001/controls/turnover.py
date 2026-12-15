"""Check the five-service seed-name turnover and its literal predicate."""

from argparse import ArgumentParser
from itertools import product
import json
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "KEEP-THE-BLOCK-20261215-001/paired"))
from physical import literal_sizes, raw
from paired import Diagram, conjunction, either, mixed, parity, pay


def literal(diagram, state, pair, step):
    issue = tuple(range(9 + 6 * step, 15 + 6 * step))
    result, status = pay(diagram, state, pair, issue)
    assert status == "paid"
    assert literal_sizes(diagram, *result) == [len(result[1])]
    return result


def formula(diagram, a, ordinary, reserved, kind, offset):
    ordinary_names = sum(ordinary, ())
    h = parity(diagram, ordinary_names, 1 ^ offset)
    zero = conjunction(diagram, [diagram.node(name, 1, 0) for name in a])
    one = conjunction(diagram, [diagram.node(name, 0, 1) for name in a])
    guard = conjunction(diagram, [diagram.negate(diagram.and_(zero, diagram.negate(h))),
                                  diagram.negate(diagram.and_(one, h))])
    bit_groups = (a + ordinary_names, *reserved)
    accepted = 0
    for sums in product((0, 1), repeat=3):
        if (sum(sums) == 1 if kind == "even" else sum(sums) % 2 == 0):
            joint = conjunction(diagram, [parity(diagram, names, value ^ (offset if j == 0 else 0))
                                          for j, (names, value) in enumerate(zip(bit_groups, sums))])
            accepted = either(diagram, accepted, joint)
    return conjunction(diagram, [guard, accepted, *(mixed(diagram, g) for g in (*ordinary, *reserved))])


def check(extra):
    names = tuple(range(1, 7))
    schedule = ((1, 2), (3, 4), (5, 6), (9, 10), (11, 27))
    more = ((28, 33), (34, 39))[:extra]
    rows = []
    for kind, total, groups in (("even", 0, (names,)), ("odd", 1, ())):
        d = Diagram()
        state = (d.negate(raw(d, names, groups, total)), frozenset(names))
        sizes = [6]
        for j, pair in enumerate(schedule):
            state = literal(d, state, pair, j)
            sizes.append(len(state[1]))
        a = (12, 13, 14)
        ordinary = [tuple(range(28, 33)), tuple(range(33, 39))]
        reserved = (tuple(range(15, 21)), tuple(range(21, 27)))
        assert not set(names) & state[1]
        assert d.negate(state[0]) == formula(d, a, ordinary, reserved, kind, 0)
        for i, pair in enumerate(more):
            step = 5 + i
            state = literal(d, state, pair, step)
            ordinary = [tuple(name for name in group if name not in pair) for group in ordinary]
            ordinary.append(tuple(range(9 + 6 * step, 15 + 6 * step)))
            assert d.negate(state[0]) == formula(d, a, ordinary, reserved, kind, (i + 1) % 2)
            sizes.append(len(state[1]))
        rows.append({"kind": kind, "all_sizes": sizes})
    return {"literal_schedule": schedule + more, "checks": rows}


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    options = parser.parse_args()
    print(json.dumps(check(0 if options.pilot else 2), indent=2))
