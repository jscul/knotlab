"""Check finite prefixes of the level-order returns from the fixed fourteenth birth."""

import argparse
import sys
from pathlib import Path


HERE = Path(__file__).resolve().parent
# The physical replay imports the standard library's queue through NetworkX.
if sys.path and Path(sys.path[0]).resolve() == HERE:
    sys.path.pop(0)
PRIOR = HERE.parents[1] / "RENEW-CAUSES-20261213-001/replay"
sys.path.insert(0, str(PRIOR))
try:
    import overlap
finally:
    sys.path.pop(0)

R = overlap.R


def schedule(depth, variant):
    original, rounds, _, _, _ = overlap.plan()
    root = rounds[0]
    rows = list(original[:root.slot])
    links = []
    retirements = {}

    def pay(pair):
        row = R.step("level-order payment", pair, 9 + 6 * len(rows))
        rows.append(row)
        return row.output

    def enter(q):
        a = pay(q[:2])
        b = pay(q[2:4])
        if variant == "sixteen":
            pay((a[0], b[0]))
            return (q[4], a[1]), (a[1:], b[1:])
        pay((q[4], a[0]))
        return (q[5], b[0]), (b, q[5], a[1:])

    def from_five(v):
        u = pay(v[:2])
        y = pay(v[2:4])
        pay((u[0], y[0]))
        return (u[1], v[4]), (u[1:], y[1:])

    def from_singleton(z, v):
        x = pay((v[0], z))
        u = pay(v[1:3])
        pay((v[3], x[0]))
        return (u[0], x[1]), (u, v[4], x[1:])

    generation = [(root.slot - 1, (root.c, root.d))]
    for level in range(depth):
        children = []
        for parent, groups in generation:
            if level == 0:
                steps = [(enter, (q,)) for q in groups]
            elif variant == "sixteen":
                steps = [(from_five, (v,)) for v in groups]
            else:
                q, z, v = groups
                steps = [(enter, (q,)), (from_singleton, (z, v))]
            for step, args in steps:
                watch, child_groups = step(*args)
                child = len(rows) - 1
                links.append((parent, child, watch))
                children.append((child, child_groups))
            retirements[parent] = len(rows)
            pay(rows[parent].output[:2])
        generation = children
    assert len(rows) == 14 + 7 * (2**depth - 1)
    return rows, links, retirements


def offered(state, watch):
    diagram, missing = R.missing_diagram(state)
    return bool(R.POLICY.joint(diagram, missing, [watch]))


def check(depth, variant):
    rows, links, retirements = schedule(depth, variant)
    actual = [R.POLICY.seed()]
    for row in rows:
        actual.append(R.write(actual[-1], row)[0])
    for parent, child, watch in links:
        assert offered(actual[child], watch) and not offered(actual[child + 1], watch)
        omitted = actual[parent]
        for row in rows[parent + 1:child]:
            omitted = R.write(omitted, row)[0]
        assert offered(omitted, watch)
        assert offered(R.write(omitted, rows[child])[0], watch)
    predecessors = {child: parent for parent, child, _ in links}
    for parent, retirement in retirements.items():
        receipt = set(rows[parent].output)
        assert all(receipt.isdisjoint(row.pair) for row in rows[parent + 1:retirement])
        assert set(rows[retirement].pair) <= receipt
        children = [child for source, child, _ in links if source == parent]
        assert len(children) == 2 and max(children) < retirement
        if parent in predecessors:
            assert retirements[predecessors[parent]] < min(children)
    print(f"{variant}: {len(rows)} births, {len(links)} direct links, "
          f"{len(retirements)} receipts retired")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("variant", choices=["sixteen", "singleton"])
    parser.add_argument("--depth", type=int, default=3)
    options = parser.parse_args()
    if options.depth < 1:
        parser.error("--depth must be positive")
    check(options.depth, options.variant)
