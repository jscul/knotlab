"""Beyond the small examples. Run from the root with the project interpreter."""
import argparse
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
from pathlib import Path

from pysat.solvers import Solver
from replay import check as partners
from clocks import check as clocks

previous = Path(__file__).resolve().parents[1] / "RETURN-AND-REVISION-20261212-001"
spec = spec_from_file_location("original_chain", previous / "repairs/check.py")
chain = module_from_spec(spec)
spec.loader.exec_module(chain)


def compare(blocks):
    history = partners.initial()
    _, group, _ = partners.first_round(history)
    for _ in range(blocks):
        group, _ = partners.stationary(history, group)
    print("common continuation", blocks, "blocks", flush=True)
    history = partners.initial()
    f, g, _ = partners.first_round(history)
    for step in range(blocks):
        f, g, _ = partners.actual_use(history, f, g, (bool(step % 2), not step % 2))
    print("actual uses", blocks, "blocks", flush=True)


def even_only(rounds):
    """Try to break the recurrence without its initial odd-word premise."""
    t = partners.Tape()
    t.add((1, 2), "first pair")
    for a in range(3, 7):
        t.add((a, a + 6), "cross to split the last two pairs")
    f = t.add((7, 8), "isolate one mixed pair")
    g = t.add((13, 14), "isolate the other mixed pair")
    for i in range(rounds + 1):
        partners.compare((t,), f, g, (i == 2,))
        if i == rounds:
            break
        u = t.add(f[:2], "within F")
        t.add(g[:2], "within G")
        t.add((f[2], u[0]), "first cross")
        w = t.add((f[3], u[1]), "second cross")
        f, g = w, t.add(f[4:], "last pair")
    print("even-only start", [False, False, True][:rounds + 1], flush=True)


def repair(n):
    """Exercise the proposed response on the physical rows with indexed names."""
    rows, bridges, sides = chain.chain(n)
    root, tip = rows[0], rows[-1]
    markers = [root[2]] + [b[2] for a, b, c in sides] + [tip[2]]
    end = n + 1

    def start(k):
        ones = {2, root[3], tip[3], *markers} - {markers[k]}
        ones.update(pair[1] for pair in bridges[k:])
        for i, (a, b, c) in enumerate(sides, 1):
            ones.update([a[4], b[3], c[2]])
            if k != i:
                ones.add(b[0])
        return ones

    stops = 0
    for left, right in combinations(range(end + 1), 2):
        effective = rows.copy()
        last = chain.add(effective, (markers[left], markers[right]))
        actual = chain.physical_rows(effective)
        fresh = set(last[2:])
        ones = start(end)
        before = ones.copy()
        assert all(len(ones.intersection(row)) % 2 for row in actual[:-1])

        def verify():
            nonlocal stops
            assert len(ones ^ before) <= 2
            assert all(len(ones.intersection(row)) in (0, 1, 3, 5, 7, 8) for row in actual)
            assert 2 in ones and 1 not in ones and markers[left] in ones
            before.clear()
            before.update(ones)
            stops += 1

        ones |= fresh
        before.update(fresh)  # first filling is free
        for k in range(end, right, -1):
            b = sides[k - 2][1]
            ones -= {b[0], b[2]}
            verify()
            if k == end:
                ones.update([bridges[k - 1][1], markers[k]])
            else:
                r = sides[k - 1][1]
                ones.remove(r[3])
                verify()
                ones.update([bridges[k - 1][1], r[0]])
                verify()
                ones.update([r[2], r[3]])
            verify()
        ones -= set(last[-2:])
        verify()
        assert ones - fresh == start(right)
        if n <= 3:
            # Effective rows have no fixed entering pair. Check missing there.
            with Solver(name="cadical195", bootstrap_with=chain.clauses_for(effective, int)) as sat:
                assert not sat.solve(assumptions=[v if v in ones else -v for v in chain.exposed(effective)])
    print("middle knots", n, "physical responses", stops, flush=True)


def returns(depth, high):
    full, reduced = [clocks.physical(keep, depth) for keep in (True, False)]
    packets = [clocks.earlier.Packet(s, 2 * s * j) for j in range(2, high + 1) for s in (8, 12)]
    for p in packets:
        clocks.pure(p, full[0], reduced[0])
    print("physical births", *[q[1]["laws"]["nae"]["physical_births_in_each_step"] for q in (full, reduced)])
    print("ordered comparisons", clocks.ancestry(packets), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    short = parser.parse_args().pilot
    for size in ((1,) if short else (1, 2, 3, 17)):
        repair(size)
    returns(1 if short else 4, 2 if short else 7)
    even_only(1 if short else 2)
    compare(1 if short else 3)
