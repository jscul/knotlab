"""Write the registered knots one at a time, then intervene on the frozen roster."""

import argparse
import json
import random
from itertools import count, product
from typing import NamedTuple

from pysat.solvers import Solver


A, B = 1, 2  # The shared distinctions, separate from the primary kinds A and B.
WORDS = tuple(product(range(2), repeat=3))
MIXED = WORDS[1:-1]
SEEDS = (("H", 0, 0), ("V", 1, 0), ("A", 1, 5), ("G0", 1, 5), ("G1", 2, 14))
ADVANCES = {"H": (1, 0), "V": (0, 1), "A": (1, 3), "B": (1, 9),
            "G0": (3, 15), "G1": (3, 21), "P0": (0, 1), "P1": (0, 1),
            "Q0": (0, 1), "Q1": (0, 1), "R0": (1, -5), "R1": (1, -7)}
MEETINGS = [("V", "A", "B"), ("V", "B", "A")]
for e, carrier in ((0, "B"), (1, "A")):
    g, p, q, r = (f"{kind}{e}" for kind in "GPQR")
    MEETINGS.extend(((g, "V", p), (carrier, p, q), (q, g, r), (r, "H", "V")))
ORDERS = ("fifo", "lifo", "shuffle", "advance-first", "meeting-first")


class Rule(NamedTuple):
    inputs: tuple
    output: tuple


def meeting(kinds, i, j):
    a, b, output = ((k, i, j) for k in kinds)
    return Rule((a, b), output)


def advance(block):
    kind, i, j = block
    di, dj = ADVANCES[kind]
    return Rule((block,), (kind, i + di, j + dj))


class WrittenMedium:
    def __init__(self):
        self.names = count(3)
        self.primary = {key: next(self.names) for key in SEEDS}
        self.seeds = [(A, B, name) for name in self.primary.values()]
        self.seen_names = {A, B, *self.primary.values()}
        self.claims = {}
        self.producer = {}
        self.rows = {}
        self.writes = []
        self.peak_claims = 0

    def step(self, rule):
        """Return whether this one write completed the claimed output."""
        group = self.rows.setdefault(rule, [])
        assert self.claims[rule.output] == rule
        inputs = tuple(self.primary[key] for key in rule.inputs)
        if len(inputs) == 1:
            pairs = [(A, B), (inputs[0], None), (None, A)]
            old = tuple(group[-1][2] if name is None else name for name in pairs[len(group)])
            complete = len(group) == 2
        elif not group:
            old = inputs
            complete = False
        else:
            old = (group[0][2], A)
            complete = True
        fresh = next(self.names)
        assert len(set(old)) == 2 and self.seen_names.issuperset(old) and fresh not in self.seen_names
        self.seen_names.add(fresh)
        row = (*old, fresh)
        group.append(row)
        self.writes.append(row)
        if complete:
            self.primary[rule.output] = fresh
            self.producer[rule.output] = self.claims.pop(rule.output)
        return complete

    def solver(self, cuts=(), repairs=()):
        omitted = {self.rows[rule][step] for rule, step in cuts}
        extra = [(A, B, self.primary[key]) for key in repairs]
        solver = Solver(name="cadical195")
        for row in [*self.seeds, *self.writes, *extra]:
            if row not in omitted:
                solver.add_clause(row)
                solver.add_clause([-name for name in row])
        return solver


def supply(imax, jmax, order):
    medium = WrittenMedium()
    pending = []
    offered = set()
    rng = random.Random(20261211)

    def offer(rule):
        _, i, j = rule.output
        if rule not in offered and 0 <= i <= imax and 0 <= j <= jmax:
            if all(key in medium.primary for key in rule.inputs):
                offered.add(rule)
                pending.append(rule)

    def completed(key):
        offer(advance(key))
        tag, i, j = key
        for kinds in MEETINGS:
            if tag in kinds[:2]:
                offer(meeting(kinds, i, j))

    def priority(rule):
        _, i, j = rule.output
        preferred = 1 if order == "advance-first" else 2
        return len(rule.inputs) != preferred, i + j, i, j

    for seed in SEEDS:
        completed(seed)
    while pending:
        if order == "shuffle":
            index = rng.randrange(len(pending))
        elif order in ("fifo", "lifo"):
            index = 0 if order == "fifo" else -1
        else:
            index = min(range(len(pending)), key=lambda n: priority(pending[n]))
        rule = pending.pop(index)
        if rule not in medium.rows:
            if rule.output in medium.primary or rule.output in medium.claims:
                continue
            medium.claims[rule.output] = rule
            medium.peak_claims = max(medium.peak_claims, len(medium.claims))
        if medium.step(rule):
            completed(rule.output)
        else:
            pending.append(rule)
    assert not medium.claims
    assert len(medium.writes) == len(set(medium.writes))
    assert len(medium.seen_names) == 7 + len(medium.writes)
    return medium


def all_rivals(imax, jmax):
    """Instantiate a separate repertory of abstract rules solely for comparison."""
    rules = []
    for i, j in product(range(imax + 1), range(jmax + 1)):
        for kind, (di, dj) in ADVANCES.items():
            if 0 <= i + di <= imax and 0 <= j + dj <= jmax:
                rules.append(Rule(((kind, i, j),), (kind, i + di, j + dj)))
        for x, y, z in MEETINGS:
            rules.append(Rule(((x, i, j), (y, i, j)), (z, i, j)))
    return rules


def closure(rules, cuts=(), repairs=()):
    present = set(SEEDS) | set(repairs)
    omitted = {rule for rule, _ in cuts}
    while True:
        new = {rule.output for rule in rules if rule not in omitted and present.issuperset(rule.inputs)}
        if new <= present:
            return present
        present.update(new)


def read(solver, names, word):
    return solver.solve(assumptions=[name if bit else -name for name, bit in zip(names, word)])


def words(solver, names):
    allowed = tuple(word for word in WORDS if read(solver, names, word))
    assert allowed in (WORDS, MIXED), (names, allowed)
    return len(allowed)


def all_primary_readings(solver, written):
    return {key for key, name in written.primary.items() if not read(solver, (A, B, name), (0, 0, 0))}


def old_assignment_check(written, steps=6):
    """Exhaust a small actual prefix as an independent check of the fresh-write invariant."""
    def holds(word, row):
        return len({word[name - 1] for name in row}) > 1

    rows = written.seeds.copy()
    names = 7
    checked = []
    for row in written.writes[:steps]:
        old = {word for word in product((0, 1), repeat=names) if all(holds(word, k) for k in rows)}
        rows.append(row)
        names += 1
        projection = {word[:-1] for word in product((0, 1), repeat=names)
                      if all(holds(word, k) for k in rows)}
        assert projection == old
        checked.append(len(old))
    return checked


def run(imax, jmax):
    assert imax >= 2 and jmax >= 14
    full = all_rivals(imax, jmax)
    intact = closure(full)
    selected = [meeting(("V", "A", "B"), 1, 5), meeting(("V", "B", "A"), 2, 14),
                meeting(("V", "A", "B"), 4, 20)]
    selected = [rule for rule in selected if rule.output in intact]
    sibling = meeting(("V", "A", "B"), 2, 8)
    unrelated = advance(("V", 1, 12))
    competition = ("Q0", 4, 26)
    guide_cut = (meeting(("V", "A", "B"), 4, 20), 0)
    results = {}
    for order in ORDERS:
        written = supply(imax, jmax, order)
        assert set(written.primary) == intact
        assert written.primary[("A", 1, 5)] != written.primary[("G0", 1, 5)]
        assert all(written.producer[rule.output] == rule for rule in selected)
        with written.solver() as solver:
            assert all_primary_readings(solver, written) == intact
            # Check every actual physical knot at these bounds, including each seed.
            assert all(words(solver, row) == 6 for row in written.seeds + written.writes)
        stats = {"primaries": len(written.primary), "physical_knots": len(written.writes) + 5,
                 "advances": sum(len(rule.inputs) == 1 for rule in written.rows),
                 "meetings": sum(len(rule.inputs) == 2 for rule in written.rows),
                 "peak_pending_claims": written.peak_claims,
                 "prefix_projections_checked": old_assignment_check(written), "readings": {}}
        for rule in selected:
            _, i, j = rule.output
            next_pulse = ("V", 2 * i, 0)
            after_next = ("V", 4 * i, 0)
            if next_pulse not in intact:
                continue
            targets = [rule.output, next_pulse] + [key for key in [after_next] if key in intact]
            expected = {"intact": [6] * len(targets), "cut": [8] * len(targets),
                        "pulse": [8, 6] + ([8] if after_next in intact else []),
                        "product": [6] * len(targets)}
            cut = ((rule, 0),)
            variants = {"intact": ((), ()), "cut": (cut, ()),
                        "pulse": (cut, (next_pulse,)), "product": (cut, (rule.output,))}
            readings = {}
            for name, (cuts, repairs) in variants.items():
                with written.solver(cuts, repairs) as solver:
                    readings[name] = [words(solver, (A, B, written.primary[k])) for k in targets]
                rivals = closure(full, cuts, repairs)
                assert readings[name] == expected[name] == [6 if k in rivals else 8 for k in targets]
            stats["readings"][f"{i},{j}"] = {"targets": targets, **readings}
        for label, rule in (("unselected_product", sibling), ("unrelated_advance", unrelated)):
            targets = [rule.output, *(r.output for r in selected), *(k for k in intact if k[0] == "V" and k[2] == 0)]
            with written.solver(((rule, 0),)) as solver:
                widths = [words(solver, (A, B, written.primary[k])) for k in targets]
            rivals = closure(full, ((rule, 0),))
            assert widths == [8] + [6] * (len(targets) - 1) == [6 if k in rivals else 8 for k in targets]
            stats[label] = {"lost_target": rule.output, "surviving_products_and_pulses": len(widths) - 1}
        if competition in intact:
            actual = written.producer[competition]
            rival_meeting = meeting(("B", "P0", "Q0"), 4, 26)
            assert actual in (rival_meeting, advance(("Q0", 4, 25)))
            targets = [*rival_meeting.inputs, competition]
            rivals = closure(full, (guide_cut,))
            assert rivals.issuperset(targets)
            with written.solver((guide_cut,)) as solver:
                widths = [words(solver, (A, B, written.primary[k])) for k in targets]
            assert widths == ([6, 6, 6] if actual == rival_meeting else [6, 6, 8])
            reverse = meeting(("V", "B", "A"), 1, 5)
            assert reverse not in written.rows and reverse.output in SEEDS
            stats["competing_producers"] = {"recorded": actual, "rival_medium_words": [6, 6, 6],
                                           "written_medium_words": widths}
        results[order] = stats
    if competition in intact:
        assert {tuple(stats["competing_producers"]["written_medium_words"])
                for stats in results.values()} == {(6, 6, 6), (6, 6, 8)}
    return {"inclusive_bounds": [imax, jmax], "shuffle_seed": 20261211, "orders": results}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--imax", type=int, default=16)
    parser.add_argument("--jmax", type=int, default=58)
    args = parser.parse_args()
    print(json.dumps(run(args.imax, args.jmax), indent=2))
