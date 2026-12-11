"""Verify whole-table repairs against literal clauses on a staged physical trace."""

import argparse
import json
import pathlib
import sys
from itertools import product

from pysat.solvers import Solver

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "PRODUCT-HELPER-20261211-001" / "referee"))
from replay import Trace, selected  # noqa: E402


class History(Trace):
    def __init__(self, cyclic):
        super().__init__(cyclic=cyclic)
        self.writes = sorted(self.raw)
        self.time = {name: k for k, entry in enumerate(self.writes, 1) for name in entry}

    def finish(self, mode, inputs, target):
        super().finish(mode, inputs, target)
        first, last = self.birth[target].knots
        self.writes.extend((first, last))
        self.time[first[-1]] = len(self.writes) - 1
        self.time[last[-1]] = len(self.writes)

    def witness(self, intervals):
        self.advance(("H", 0, 0))
        guides = [("G0", 1, 5), ("G1", 2, 14)]
        y = ("A", 1, 5)
        for n in range(intervals):
            t = 1 << n
            e, j, target = selected(t)
            step = 5 + 2 * e
            if t == 2:
                v_off = self.walk(("V", t, 0), ("V", 2, 8))
                a_off = self.advance(("A", 1, 5))
                assert self.meet(v_off, a_off) == ("B", 2, 8)
            v = self.walk(("V", t, 0), ("V", t, j))
            g = self.walk(guides[e], (f"G{e}", t, j))
            guides[e] = g
            x = self.meet(v, y)
            assert x == target
            p = self.meet(g, v)
            q = self.meet(x, p)
            r = self.meet(q, g)
            for h in range(t, 2 * t):
                hh = self.advance(("H", h, 0), x if h == t else r)
                r = self.advance(r)
            assert self.meet(r, hh) == ("V", 2 * t, 0)
            if n + 1 < intervals:
                y = self.walk(x, (x[0], 2 * t, (7 - 2 * e) * 2 * t))
        return self

    def earliest(self, names):
        return max(self.time[name] for name in names)

    def clauses(self, count, cuts=(), added=()):
        return [tuple(sign * x for x in triple) for triple in self.writes[:count] if triple not in cuts
                for sign in (1, -1)] + list(added)


def cube(width):
    return product((0, 1), repeat=width)


def assumptions(names, bits):
    return [name if bit else -name for name, bit in zip(names, bits)]


def exclude(names, missing):
    return [tuple(-x for x in assumptions(names, row)) for row in missing]


def search(h, names, rows, count, cuts=(), repair=()):
    with Solver(name="cadical153", bootstrap_with=h.clauses(count, cuts, repair)) as solve:
        return {row for row in rows if solve.solve(assumptions=assumptions(names, row))}


def read(h, names):
    count = h.earliest(names)
    words = search(h, names, cube(len(names)), count)
    missing = set(cube(len(names))) - words
    partials = all(len({row[:i] + row[i + 1:] for row in words}) == 1 << (len(names) - 1)
                   for i in range(len(names)))
    return count, missing, partials


def complementary(k, tail):
    row = (1,) * k + tail
    return {row, tuple(1 - x for x in row)}


def check_two(h, earlier, later, cut, expect=True):
    earlier_names, _, earlier_missing = earlier
    later_names, last_count, later_missing = later
    assert search(h, earlier_names, earlier_missing, last_count, (cut,)) == earlier_missing
    assert search(h, later_names, later_missing, last_count, (cut,)) == later_missing
    restored = exclude(earlier_names, earlier_missing)
    assert search(h, later_names, later_missing, last_count, (cut,), restored) == (set() if expect else later_missing)
    if expect:
        for word in earlier_missing:
            available = search(h, later_names, later_missing, last_count, (cut,), exclude(earlier_names, [word]))
            assert len(available) == 1
            row, = available
            assert row[0] != word[0]
    assert not search(h, later_names, later_missing, last_count, (cut,),
                      (cut, tuple(-x for x in cut)))


def text_words(rows):
    return sorted("".join(map(str, word)) for word in rows)


def observe(h, blocks):
    names = [h.name(block) for block in blocks]
    t, missing, proper = read(h, names)
    return (names, t, missing), proper


def test_k(h, short):
    guard = [("H", 1, 0), ("A", 1, 5), ("V", 1, 5), ("V", 2, 14)]
    same = guard + [("H", 3, 0), ("R1", 3, 7)]
    partners = [("B", 4, 20), ("R0", 5, 15), ("R0", 6, 10), ("R0", 7, 5)]
    readings = []
    result = []
    for j in range(2 if short else 5):
        head = ("H", 4 + j, 0)
        current, proper = observe(h, [*same, *partners[:j], head])
        names, t, missing = current
        row = {"width": len(names), "words_missing": len(missing), "proper_projections_full": proper, "knot": t}
        if j <= 3:
            assert proper and missing == complementary(4, (0,) * (2 + j) + (1,))
            assert j == 0 or (t > readings[-1][1] and len(names) > len(readings[-1][0]))
            if j:
                for cut in h.birth[("H", 3 + j, 0)].knots:
                    check_two(h, readings[-1], current, cut)
            row["excluded"] = text_words(missing)
        else:
            assert not proper
            smaller = [h.name(b) for b in (*guard, ("H", 3, 0), *partners[1:])]
            bad = complementary(4, (0, 0, 0, 1))
            assert not search(h, smaller, bad, t)
            row["constrained_proper_width"] = len(smaller)
        readings.append(current)
        result.append(row)

    first, second = readings[:2]
    first_names, early, _ = first
    conditional = [*first_names, h.a]
    conditioned_missing = set(cube(len(conditional))) - search(h, conditional, cube(len(conditional)), early)
    for cut in h.birth[("H", 2, 0)].knots:
        check_two(h, first, second, cut, expect=False)
        assert not search(h, second[0], second[2], second[1], (cut,), exclude(conditional, conditioned_missing))
    for cut in h.birth[("Q0", 1, 5)].knots:
        assert not search(h, second[0], second[2], second[1], (cut,))
    return {"readings": result, "matched_early_cut_needs_a_in_repair": True, "q_cut_keeps_exclusions": True}


SIDE = (("V", 2, 8), ("A", 2, 8), ("B", 2, 8))


def w_names(h, t):
    guards = [("A", 1, 5)]
    guards.extend(("V", p, selected(p)[1]) for p in (1, 2, 4) if p <= t)
    if t >= 8:
        guards.insert(0, ("H", 1, 0))
        for n in range(t.bit_length() - 1):
            p = 1 << n
            e, j, _ = selected(p)
            guards.extend((f"R{e}", p + s, j - (5 + 2 * e) * s) for s in range(1, min(2, p - 1) + 1))
    return [*guards, selected(t)[2], *SIDE]


def w_links(h, readings, pairs):
    checked = []
    for earlier, later in pairs:
        e, j, old_x = selected(earlier)
        y = ("A" if old_x[0] == "B" else "B", earlier, j)
        a, b = readings[earlier], readings[later]
        repair = exclude(a[0], a[2])
        for cut in h.birth[old_x].knots:
            check_two(h, a, b, cut)
            for other in (h.birth[y].knots[0], h.birth[SIDE[-1]].knots[0]):
                assert search(h, b[0], b[2], b[1], (cut, other), repair) == b[2]
        for comparison in (h.birth[(f"Q{e}", earlier, j)].knots[0], h.birth[("H", earlier + 1, 0)].knots[0]):
            assert not search(h, a[0], a[2], b[1], (comparison,))
            if comparison == h.birth[(f"Q{e}", earlier, j)].knots[0]:
                assert not search(h, b[0], b[2], b[1], (comparison,))
        checked.append({"from": earlier, "to": later, "either_cut_and_each_sign": True,
                        "whole_repair_fails_without_side_or_arrival": True})
    return checked


def test_w(h, short):
    counts = [2, 4] if short else [2, 4, 8, 16]
    results = []
    readings = {}
    for t in counts:
        blocks = w_names(h, t)
        entry, proper = observe(h, blocks)
        names, k, missing = entry
        assert proper and missing == complementary(len(names) - 4, (0, 0, 0, 1))
        assert h.time[h.name(SIDE[-1])] < h.time[h.name(selected(2)[2])]
        readings[t] = entry
        results.append({"T": t, "width": len(names), "excluded": text_words(missing), "knot": k})
    pairs = list(zip(counts, counts[1:]))
    if not short:
        pairs.extend(((2, 8), (2, 16)))
    return {"readings": results, "restorations": w_links(h, readings, pairs)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--small", action="store_true")
    short = parser.parse_args().small
    modes = (True,) if short else (True, False)
    result = {}
    for cyclic in modes:
        history = History(cyclic).witness(3 if short else 5)
        result["five" if cyclic else "six"] = {"knots": len(history.writes),
                                                "K": test_k(history, short), "W": test_w(history, short)}
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
