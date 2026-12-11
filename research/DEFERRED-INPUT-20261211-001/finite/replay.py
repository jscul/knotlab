"""Short unlabelled growth and independently scripted physical fixtures."""

import argparse
import json
import random
from itertools import combinations

from reader import SEED_ROLES, advance, name_key, read_knots


CORE = [(0, 1, name) for name in range(2, 8)]
KNOWN = tuple(range(8))  # a,b,e,H,V,A,G0,G1, kept only by the fixture writer.


def signatures(reading):
    return {entry.assignment for entry in reading.assignments}


def pair_list(pairs):
    return sorted(sorted(pair, key=name_key) for pair in pairs)


def check_renaming(rows, reading, seed):
    rng = random.Random(seed)
    names = sorted({name for row in rows for name in row})
    moved = [f"n{n}" if n % 2 else -n for n in names]
    rng.shuffle(moved)
    renaming = dict(zip(names, moved))
    reordered = [[renaming[name] for name in row] for row in rows]
    for row in reordered:
        rng.shuffle(row)
    rng.shuffle(reordered)
    other = read_knots(reordered)
    assert other.error == reading.error
    assert other.pairs == {frozenset(renaming[name] for name in pair) for pair in reading.pairs}
    assert signatures(other) == {tuple(renaming[name] for name in role) for role in signatures(reading)}
    actual = {entry.assignment: (entry.signals, entry.unfinished) for entry in other.assignments}
    for entry in reading.assignments:
        signature = tuple(renaming[name] for name in entry.assignment)
        assert actual[signature] == ({renaming[name]: tag for name, tag in entry.signals.items()},
                                     {renaming[name]: tag for name, tag in entry.unfinished.items()})


def start_cases():
    triple = (0, 1, 2)
    reading = read_knots([triple])
    assert reading.pairs == {frozenset(pair) for pair in combinations(triple, 2)}
    for chosen in reading.pairs:
        rows = [triple]
        for name in range(3, 8):
            rows.append((*chosen, name))
            next_read = read_knots(rows)
            if name < 7:
                assert next_read.pairs == {chosen}
        assert len(next_read.assignments) == 1440 and len(next_read.pairs) == 15

    core = read_knots(CORE)
    check_renaming(CORE, core, 17)
    assert core.pairs == {frozenset(pair) for pair in combinations(range(2, 8), 2)}
    for pair in core.pairs:
        child = read_knots([*CORE, (*pair, 8)])
        assert len(child.assignments) == 480 and len(child.pairs) == 10
        assert {entry.helper for entry in child.assignments} == pair

    first = [*CORE, (2, 3, 8)]
    early = read_knots(first)
    both_finishes = {frozenset((0, 8)), frozenset((1, 8))}
    assert both_finishes <= early.pairs
    for chosen_a in (0, 1):
        child = read_knots([*first, (chosen_a, 8, 9)])
        assert len(child.assignments) == 240
        assert {entry.a for entry in child.assignments} == {chosen_a}
        assert signatures(child) < signatures(early)

    pending = [*first, (2, 4, 9)]
    ambiguous = read_knots(pending)
    assert len(ambiguous.assignments) == 240 and len(ambiguous.pairs) == 7
    assert {entry.helper for entry in ambiguous.assignments} == {2}
    assert all(len(entry.unfinished) == 2 for entry in ambiguous.assignments)
    finish_first = (*pending, (0, 8, 10), (0, 9, 11))
    finish_second = (*pending, (0, 9, 11), (0, 8, 10))
    interp_one, interp_two = map(read_knots, (finish_first, finish_second))
    assert signatures(interp_one) == signatures(interp_two)
    assert interp_one.pairs == interp_two.pairs
    check_renaming(pending, ambiguous, 19)
    return {"initial_pairs_tested": 3, "core_first_claim_pairs_tested": 15,
            "six_knots": [len(core.assignments), len(core.pairs)],
            "one_claim": [len(early.assignments), len(early.pairs)],
            "opposite_finishes": pair_list(both_finishes),
            "two_pending": [len(ambiguous.assignments), len(ambiguous.pairs)],
            "both_finished": [len(interp_one.assignments), len(interp_one.pairs)]}


def only_pairs(steps):
    rows = [(0, 1, 2)]
    reading = read_knots(rows)
    waiting = []
    previous = set()
    first_unique = None
    for n in range(3, 3 + steps):
        waiting = [pair for pair in waiting if pair in reading.pairs]
        waiting.extend(frozenset(pair) for pair in pair_list(reading.pairs - set(waiting)))
        assert waiting and reading.error is None
        pair = waiting.pop(0)
        rows.append((*pair, n))
        reading = read_knots(rows)
        assert reading.error is None and reading.pairs
        current = signatures(reading)
        if previous:
            assert current <= previous
        previous = current
        if len(current) == 1 and first_unique is None:
            first_unique = len(rows)
        if len(rows) in (6, 7, 12, 25, 50, steps + 1):
            check_renaming(rows, reading, len(rows))
    return {"knots": len(rows), "assignments": len(reading.assignments), "offered_pairs": len(reading.pairs),
            "first_unique_at": first_unique,
            "unfinished_claims": sorted({len(entry.unfinished) for entry in reading.assignments})}


class Fixture:
    def __init__(self):
        self.rows = CORE.copy()
        self.signals = dict(zip(SEED_ROLES, range(3, 8)))
        self.pending = {}
        self.reading = read_knots(self.rows)
        self.progress = [[len(self.rows), len(self.reading.assignments), len(self.reading.pairs)]]
        self.first_unique = None
        self.last_ambiguous = None

    def write(self, pair):
        assert frozenset(pair) in self.reading.pairs, (len(self.rows), pair)
        fresh = len(self.rows) + 2
        self.rows.append((*pair, fresh))
        prior = signatures(self.reading)
        self.reading = read_knots(self.rows)
        current = signatures(self.reading)
        assert KNOWN in current <= prior and self.reading.pairs
        assert all(frozenset((0, d)) in self.reading.pairs for d in self.pending.values())
        if len(current) != self.progress[-1][1]:
            self.progress.append([len(self.rows), len(current), len(self.reading.pairs)])
            check_renaming(self.rows, self.reading, len(self.rows))
        if len(current) == 1 and self.first_unique is None:
            self.first_unique = len(self.rows)
        if 1 < len(current) <= 4:
            self.last_ambiguous = {"knots": self.rows.copy(), "assignments": sorted(current)}
        return fresh

    def start(self, inputs, output):
        assert output not in self.signals and output not in self.pending
        pair = [self.signals[key] for key in inputs]
        if len(inputs) == 1:
            pair.append(2)
        d = self.write(pair)
        self.pending[output] = d
        assert next(entry for entry in self.reading.assignments if entry.assignment == KNOWN).unfinished[d] == output

    def finish(self, output):
        r = self.write((0, self.pending.pop(output)))
        self.signals[output] = r
        assert next(entry for entry in self.reading.assignments if entry.assignment == KNOWN).signals[r] == output

    def move(self, source, steps):
        for _ in range(steps):
            target = advance(source)
            if target not in self.signals:
                self.start((source,), target)
                self.finish(target)
            source = target
        return source

    def meet(self, kinds, i, j):
        first, second, output = ((kind, i, j) for kind in kinds)
        self.start((first, second), output)
        self.finish(output)
        return output

    def returned(self, carrier, i, e):
        g, p, q, r = (f"{kind}{e}" for kind in "GPQR")
        x = "B" if e == 0 else "A"
        height = (5 + 2 * e) * i
        assert self.move(("V", i, 0), height) == ("V", i, height)
        assert self.move((g, 1 + e, (5 + 2 * e) * (1 + e)), (i - (1 + e)) // 3) == (g, i, height)
        assert carrier[0] != x and self.move(carrier, i - carrier[1]) == (carrier[0], i, height)
        made = self.meet(("V", carrier[0], x), i, height)
        self.meet((g, "V", p), i, height)
        self.meet((x, p, q), i, height)
        turning = self.meet((q, g, r), i, height)
        assert self.move(turning, i) == (r, 2 * i, 0)
        self.move(("H", 0, 0), 2 * i)
        return made, self.meet((r, "H", "V"), 2 * i, 0)


def bad_cases(extra):
    cases = {
        "repeated_name": [(0, 1, 1)],
        "duplicate_knot": [*CORE, CORE[0]],
        "seventh_core_knot": [*CORE, (0, 1, 8)],
        "no_common_start": [(0, 1, 2), (0, 3, 4)],
        "both_finish_orientations": [*CORE, (2, 3, 8), (2, 4, 9), (0, 8, 10), (1, 9, 11)],
        "private_name_used_again": [*CORE, (2, 3, 8), (4, 8, 9)],
        "finish_without_claim": [*CORE, (0, 8, 9)],
        "reverse_introduction_cycle": [*CORE, (2, 8, 9), (0, 9, 10), (2, 10, 11), (0, 11, 8)],
        **extra,
    }
    results = {}
    for tag, rows in cases.items():
        result = read_knots(rows)
        assert result.error is not None and not result.pairs and not result.assignments, (tag, result)
        check_renaming(rows, result, len(rows))
        results[tag] = result.error
    return results


def guided(rounds):
    fixture = Fixture()
    fixture.start((("H", 0, 0),), ("H", 1, 0))
    held = fixture.pending["H", 1, 0]
    fixture.move(("V", 1, 0), 5)
    assert frozenset((0, held)) in fixture.reading.pairs
    assert any(held in candidate.unfinished for candidate in fixture.reading.assignments)
    fixture.finish(("H", 1, 0))
    carrier = ("A", 1, 5)
    pulses = [("V", 1, 0)]
    for i, e in ((1, 0), (2, 1), (4, 0))[:rounds]:
        carrier, pulse = fixture.returned(carrier, i, e)
        pulses.append(pulse)
    extra = {}
    if rounds == 3:
        fixture.move(("A", 1, 5), 1)
        sibling = fixture.meet(("V", "A", "B"), 2, 8)
        rival_input = fixture.move(sibling, 2)
        rival_p = fixture.move(("P0", 4, 20), 6)
        preceding = fixture.move(("Q0", 4, 20), 5)
        target = advance(preceding)
        alternative = (fixture.signals[rival_input], fixture.signals[rival_p])
        assert frozenset(alternative) in fixture.reading.pairs
        fresh = len(fixture.rows) + 2
        assert read_knots([*fixture.rows, (*alternative, fresh)]).error is None
        fixture.start((preceding,), target)
        assert frozenset(alternative) not in fixture.reading.pairs
        extra["distinct_pairs_claim_same_pending_target"] = [*fixture.rows, (*alternative, fresh + 1)]
        fixture.finish(target)
        extra["distinct_pair_claims_existing_target"] = [*fixture.rows, (*alternative, fresh + 2)]
    result = fixture.reading
    check_renaming(fixture.rows, result, len(fixture.rows))
    obs = {"knots": len(fixture.rows), "assignments": len(result.assignments), "offers": len(result.pairs),
           "assignment_losses": fixture.progress, "first_unique_at": fixture.first_unique,
           "last_ambiguous": fixture.last_ambiguous,
           "known_pulses_supplied": pulses, "held_claim_after_other_writes": True,
           "remaining_role_values": [list(entry.assignment) for entry in result.assignments]}
    return obs, bad_cases(extra)


def advance_only(length):
    fixture = Fixture()
    fixture.move(("H", 0, 0), length)
    assert len(fixture.reading.assignments) == 120
    assert {entry.signals[3] for entry in fixture.reading.assignments} == set(SEED_ROLES)
    check_renaming(fixture.rows, fixture.reading, length)
    return {"advances": length, "knots": len(fixture.rows), "assignments": len(fixture.reading.assignments),
            "offered_pairs": len(fixture.reading.pairs)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rounds", type=int, choices=(1, 2, 3), default=3)
    parser.add_argument("--fifo-writes", type=int, default=100)
    parser.add_argument("--advance-only", type=int, default=80)
    args = parser.parse_args()
    if args.advance_only < 2:
        parser.error("--advance-only requires at least two advances")
    fixture, rejects = guided(args.rounds)
    print(json.dumps({"early": start_cases(), "pair_only_fifo": only_pairs(args.fifo_writes),
                      "advance_only_prefix": advance_only(args.advance_only),
                      "guided_fixture": fixture, "malformed": rejects}, indent=2))
