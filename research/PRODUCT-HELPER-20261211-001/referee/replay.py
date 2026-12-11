"""Construct physical witnesses and use an incremental solver on literal knots."""

import argparse
import json
from dataclasses import dataclass
from itertools import product

from pysat.solvers import Solver


SEEDS = (("H", 0, 0), ("V", 1, 0), ("A", 1, 5), ("G0", 1, 5), ("G1", 2, 14))
STEPS = {"H": (1, 0), "V": (0, 1), "A": (1, 3), "B": (1, 9)}
MEETS = {frozenset(("V", "A")): "B", frozenset(("V", "B")): "A"}
for e, x in enumerate("BA"):
    g, p, q, r = (f"{kind}{e}" for kind in "GPQR")
    step = 5 + 2 * e
    STEPS.update({g: (3, 3 * step), p: (0, 1), q: (0, 1), r: (1, -step)})
    for c, u, out in ((g, "V", p), (x, p, q), (q, g, r), (r, "H", "V")):
        MEETS[frozenset((c, u))] = out


def shifted(block):
    kind, i, j = block
    di, dj = STEPS[kind]
    return kind, i + di, j + dj


def meeting(c, u):
    output = MEETS.get(frozenset((c[0], u[0])))
    if output is not None and c[1:] == u[1:]:
        return (output, *c[1:])
    return None


def designated(kind, inputs):
    companion = {"A": "B", "B": "A", "V": "H", "P0": "G0", "P1": "G1",
                 "Q0": "P0", "Q1": "P1", "R0": "Q0", "R1": "Q1"}[kind]
    return next(block for block in inputs if block[0] == companion)


def guide(h, helper, producer):
    kind, i, j = helper
    if i != h:
        return False
    if kind in ("A", "B"):
        return j == h * (5 if kind == "B" else 7) and producer == "meet"
    if kind in ("R0", "R1"):
        return 0 < j < h * (5 + 2 * int(kind[-1]))
    return False


@dataclass(frozen=True)
class Birth:
    mode: str
    inputs: tuple
    knots: tuple


class Trace:
    def __init__(self, cyclic=True, old_h=False):
        self.a, self.b = 1, 2
        self.names = dict(zip(SEEDS, range(3, 8)))
        self.e = None if cyclic else 8
        self.next_name = 8 if cyclic else 9
        self.raw = {(1, 2, k) for k in range(3, self.next_name)}
        self.birth = {}
        self.old_h = old_h
        self.inputs = {}

    def name(self, block):
        return self.e if block is None else self.names[block]

    def finish(self, mode, old, target):
        inputs = tuple(self.name(block) for block in old)
        assert len(set(inputs)) == 2 and target not in self.names and min(target[1:]) >= 0
        assert frozenset(inputs) not in self.inputs
        d, r = self.next_name, self.next_name + 1
        self.next_name += 2
        knots = ((*inputs, d), (d, self.a, r))
        self.names[target] = r
        self.raw.update(knots)
        self.inputs[frozenset(inputs)] = target
        self.birth[target] = Birth(mode, old, knots)

    def advance(self, c, helper=None):
        target = shifted(c)
        if target in self.names:
            return target
        if c in SEEDS:
            helper = SEEDS[(SEEDS.index(c) + 1) % len(SEEDS)] if self.e is None else None
        elif c[0] == "H":
            if self.old_h:
                helper = None
            else:
                candidates = [item for item in self.names if guide(c[1], item,
                              self.birth[item].mode if item in self.birth else "seed")]
                assert candidates == [helper], (c, candidates, helper)
        else:
            b = self.birth[c]
            helper = b.inputs[0] if b.mode == "advance" else designated(c[0], b.inputs)
        self.finish("advance", (c, helper), target)
        return target

    def walk(self, old, target):
        c = old
        while c != target:
            c = self.advance(c)
        return c

    def meet(self, c, u):
        target = meeting(c, u)
        assert target is not None
        self.finish("meet", (c, u), target)
        return target

    def line(self, intervals, off_branch=False):
        self.advance(("H", 0, 0))
        g = [("G0", 1, 5), ("G1", 2, 14)]
        y = ("A", 1, 5)
        for n in range(intervals):
            i = 1 << n
            e = n % 2
            step = 5 + 2 * e
            j = step * i
            v = self.walk(("V", i, 0), ("V", i, j))
            g[e] = self.walk(g[e], (f"G{e}", i, j))
            x = self.meet(v, y)
            p = self.meet(g[e], v)
            q = self.meet(x, p)
            r = self.meet(q, g[e])
            for h in range(i, 2 * i):
                terminal_h = self.advance(("H", h, 0), x if h == i else r)
                r = self.advance(r)
            assert self.meet(r, terminal_h) == ("V", 2 * i, 0)
            self.advance(("V", 2 * i, 0))
            if n < intervals - 1:
                y = self.walk(x, (x[0], 2 * i, (7 - 2 * e) * 2 * i))
        if off_branch:
            extra_a = self.advance(("A", 1, 5))
            assert self.meet(("V", 2, 8), extra_a) == ("B", 2, 8)
        return self


class Read:
    def __init__(self, trace, erased=(), seeds=()):
        self.trace = trace
        raw = trace.raw - set(erased) | {(trace.a, trace.b, trace.name(block)) for block in seeds}
        clauses = [tuple(sign * name for name in knot) for knot in raw for sign in (1, -1)]
        self.solver = Solver(name="cadical153", bootstrap_with=clauses)

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        self.solver.delete()

    def words(self, names, fixed=()):
        return {bits for bits in product((0, 1), repeat=len(names))
                if self.solver.solve(assumptions=[*fixed, *(n if v else -n for n, v in zip(names, bits))])}

    def counts(self, blocks):
        made = []
        for block in blocks:
            names = (self.trace.a, self.trace.b, self.trace.name(block))
            words = self.words(names)
            assert MIXED <= words and len(words) in (6, 8)
            made.append(len(words))
        return made


MIXED = {bits for bits in product((0, 1), repeat=3) if len(set(bits)) == 2}


def selected(i):
    e = (i.bit_length() - 1) % 2
    return e, (5 + 2 * e) * i, ("A" if e else "B", i, (5 + 2 * e) * i)


def controls(trace, i, check_following):
    e, j, x = selected(i)
    q = (f"Q{e}", i, j)
    h = ("H", 2 * i, 0)
    r = (f"R{e}", 2 * i, 0)
    v = ("V", 2 * i, 0)
    v1 = ("V", 2 * i, 1)
    following = ("V", 4 * i, 0)
    targets = [x, q, ("H", i + 1, 0), h, r, v, v1]
    variants = {
        "cut": ((), [8, 8, 8, 8, 8, 8, 8]),
        "repair_x": ((x,), [6, 6, 6, 6, 6, 6, 6]),
        "repair_v": ((v,), [8, 8, 8, 8, 8, 6, 8]),
        "repair_h": ((h,), [8, 8, 6 if i == 1 else 8, 6, 8, 8, 8]),
        "repair_r": ((r,), [8, 8, 8, 8, 6, 8, 8]),
        "repair_h_r": ((h, r), [8, 8, 6 if i == 1 else 8, 6, 6, 6, 6]),
        "repair_q": ((q,), [8, 6, 8, 8, 6, 8, 8]),
    }
    step = 5 + 2 * e
    for knot in trace.birth[x].knots:
        for label, (facts, expected) in variants.items():
            with Read(trace, (knot,), facts) as read:
                assert read.counts(targets) == expected, (i, label, read.counts(targets))
                if check_following:
                    assert read.counts([following]) == [6 if label == "repair_x" else 8]
                if label == "repair_q":
                    entire_r = [(r[0], i + s, j - s * step) for s in range(i + 1)]
                    assert read.counts(entire_r) == [6] * len(entire_r)

    for knot in trace.birth[("H", i + 1, 0)].knots:
        with Read(trace, (knot,)) as read:
            assert read.counts(targets) == [6, 6, 8, 8, 6, 8, 8]
        with Read(trace, (knot,), (("H", i + 1, 0),)) as read:
            assert read.counts(targets) == [6] * len(targets)
        with Read(trace, (knot,), (h,)) as read:
            assert read.counts(targets) == [6, 6, 6 if i == 1 else 8, 6, 6, 6, 6]
            if check_following:
                assert read.counts([following]) == [6]
    return {"targets": targets, "both_product_omissions": {name: row for name, (_, row) in variants.items()},
            "both_use_omissions": [6, 6, 8, 8, 6, 8, 8], "q_repair_restores_r_blocks": i + 1}


def width_check(trace, m, test_extra):
    t = 1 << m
    supply = [("H", 1, 0)]
    for n in range(m):
        i = 1 << n
        e, j, x = selected(i)
        supply.append(x)
        supply.extend((f"R{e}", i + k, j - (5 + 2 * e) * k) for k in range(1, min(2, i - 1) + 1))
    names = [trace.name(block) for block in (*supply, ("H", t, 0), selected(t)[2], ("H", t + 1, 0))]
    k = len(supply)
    forbidden = {(1,) * k + (0, 0, 1), (0,) * k + (1, 1, 0)}
    all_words = set(product((0, 1), repeat=len(names)))
    sectors = {}
    with Read(trace) as read:
        absolute = read.words(names)
        assert all_words - absolute == forbidden
        for a in (0, 1):
            have = read.words(names, (trace.a if a else -trace.a, -trace.b if a else trace.b))
            expected = {bits for bits in all_words
                        if not (bits[:k] == (1 - a,) * k and bits[k] == a)
                        and bits[k:] != (1 - a, 1 - a, a)}
            assert have == expected
            sectors[a] = len(have)
        assert all(len({word[:p] + word[p + 1:] for word in absolute}) == (1 << (len(names) - 1))
                   for p in range(len(names)))
    for n in range(m + 1):
        target = ("H", (1 << n) + 1, 0)
        for knot in trace.birth[target].knots:
            with Read(trace, (knot,)) as read:
                assert read.words(names) == all_words
    for target in (("B", 1, 5), ("Q0", 1, 5)):
        with Read(trace, trace.birth[target].knots[:1]) as read:
            assert read.words(names) == absolute

    extra_result = None
    if test_extra and m == 3:
        # R0's third interior step follows from its first two, both measured.
        first_index = supply.index(("R0", 5, 15))
        last_index = supply.index(("R0", 6, 10))
        extra = trace.name(("R0", 7, 5))
        with Read(trace) as read:
            found = read.words([*names, extra])
        expected_extra = set()
        for word in product((0, 1), repeat=len(names) + 1):
            for a in (0, 1):
                s, ht, xt, tail, r3 = word[:k], *word[k:]
                b = 1 - a
                early = s == (b,) * k and ht == a
                late = (ht, xt, tail) == (b, b, a)
                interior = (s[first_index], s[last_index], r3) == (b, b, a)
                if not (early or late or interior):
                    expected_extra.add(word)
        assert found == expected_extra and {word[:-1] for word in found} == absolute
        extra_result = {"allowed": len(found), "constrained_proper_projection": len(absolute)}
    return {"width": len(names), "allowed": len(absolute), "unequal_anchor_counts": sectors,
            "excluded": sorted("".join(map(str, word)) for word in forbidden),
            "released_by_single_use_cut": len(all_words), "single_use_cuts": 2 * (m + 1),
            "unchanged_after_product_or_q_birth_cut": True, "extra_interior": extra_result}


def source(trace):
    parents_to_flip = {"A": "V", "B": "V", "V": "R", "P0": "V", "P1": "V",
                       "Q0": "B", "Q1": "A", "R0": "G0", "R1": "G1"}
    base = {trace.b} | {birth.knots[1][0] for birth in trace.birth.values()}
    changes = {trace.a: {trace.a}, trace.b: {trace.a, trace.b}}
    changes.update({name: {name} for name in trace.names.values()})
    if trace.e is not None:
        changes[trace.e] = {trace.e}
    for target, birth in trace.birth.items():
        d = birth.knots[1][0]
        c, u = birth.inputs
        if birth.mode == "advance":
            choose = c if c[0] == "H" else u
        else:
            kind = parents_to_flip[target[0]]
            choose = next(base for base in (c, u) if base[0].startswith(kind))
        changes[d] = {d, trace.name(target), trace.name(choose)}
    assert len(changes) == trace.next_name - 1
    for flips in changes.values():
        ones = base ^ flips
        assert all(0 < sum(name in ones for name in knot) < 3 for knot in trace.raw)
    return {"names": len(changes), "largest_change": max(map(len, changes.values()))}


def comparison(intervals):
    record = {}
    for old in (False, True):
        trace = Trace(cyclic=False, old_h=old).line(intervals)
        x, q, r, h, v = (("B", 1, 5), ("Q0", 1, 5), ("R0", 2, 0), ("H", 2, 0), ("V", 2, 0))
        with Read(trace, trace.birth[x].knots[:1], (q,)) as read:
            row = read.counts((x, q, r, h, v))
        assert row == ([8, 6, 6, 6, 6] if old else [8, 6, 6, 8, 8])
        record["unchanged_h" if old else "new_h"] = row
    return record


def competition():
    records = {}
    for meet_first in (False, True):
        trace = Trace().line(3, off_branch=True)
        r = ("Q0", 4, 26)
        p = trace.walk(("P0", 4, 20), ("P0", 4, 26))
        b = trace.walk(("B", 2, 8), ("B", 4, 26))
        predecessor = trace.walk(("Q0", 4, 20), ("Q0", 4, 25))
        assert (trace.meet(b, p) if meet_first else trace.advance(predecessor)) == r
        with Read(trace, trace.birth[("B", 4, 20)].knots[:1]) as read:
            row = read.counts((r, ("H", 8, 0), ("V", 8, 0)))
        assert row == ([6, 8, 8] if meet_first else [8, 8, 8])
        records["meeting" if meet_first else "advance"] = row
    return records


def interior_control():
    records = {}
    for old in (False, True):
        t = Trace(cyclic=False, old_h=old).line(3)
        x, q, r3, r4, h4, v4 = (("A", 2, 14), ("Q1", 2, 14), ("R1", 3, 7), ("R1", 4, 0),
                                   ("H", 4, 0), ("V", 4, 0))
        names = (x, q, r3, r4, h4, v4)
        result = {}
        for target in (r3, r4):
            row = [6, 6, 8, 6, 8, 8] if target == r3 and not old else [6, 6, 8 if target == r3 else 6, 6, 6, 6]
            for knot in t.birth[target].knots:
                with Read(t, (knot,), (r4,)) as read:
                    assert read.counts(names) == row
            result[target[1]] = row
        if not old:
            for knot in t.birth[q].knots:
                with Read(t, (knot,)) as read:
                    assert read.counts((x, q, ("H", 3, 0), r4, h4, v4)) == [6, 8, 6, 8, 8, 8]
                with Read(t, (knot,), (r4,)) as read:
                    assert read.counts((x, q, ("H", 3, 0), r4, h4, v4)) == [6, 8, 6, 6, 8, 8]
        records["unchanged_h" if old else "new_h"] = result
    return {"targets": names, "terminal_r_repair_after_earlier_or_terminal_r_cut": records}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--small", action="store_true")
    args = parser.parse_args()
    bound = 1 if args.small else 4
    trace = Trace().line(bound + 1, off_branch=True)
    check_pulses = [1] if args.small else [1, 2, 4]
    result = {
        "physical_knots": len(trace.raw),
        "control_by_pulse": {i: controls(trace, i, True) for i in check_pulses},
        "old_h_comparison_targets_x_q_r_h_v": comparison(2),
        "width": [width_check(trace, m, not args.small) for m in range(1, bound + 1)],
        "source": source(trace),
    }
    off = ("B", 2, 8)
    with Read(trace, trace.birth[off].knots[:1]) as read:
        result["off_branch_target_and_two_pulses"] = read.counts((off, ("V", 2, 0), ("V", 4, 0)))
        assert result["off_branch_target_and_two_pulses"] == [8, 6, 6]
    if not args.small:
        result["q_rival_target_h_v"] = competition()
        result["interior_control"] = interior_control()
        result["six_seed_source"] = source(Trace(cyclic=False).line(3))
    print(json.dumps(result, indent=2))
