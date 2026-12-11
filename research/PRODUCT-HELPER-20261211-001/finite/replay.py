"""Two actual-pair replays and a separately scripted witness through three returns."""

import argparse
import json
import random
from itertools import combinations

from reader import Producer, SEED_ROLES, advance, read_knots


def core(n):
    return [(0, 1, name) for name in range(2, 2 + n)]


def signatures(reading):
    return {entry.assignment for entry in reading.assignments}


def shuffled(rows, reading, n, seed):
    rng = random.Random(seed)
    names = sorted({name for row in rows for name in row})
    moved = [f"n{name}" if name % 2 else -name for name in names]
    rng.shuffle(moved)
    mapping = dict(zip(names, moved))
    alternate = [[mapping[name] for name in row] for row in rows]
    for row in alternate:
        rng.shuffle(row)
    rng.shuffle(alternate)
    other = read_knots(alternate, n)
    assert other.error == reading.error
    assert other.pairs == {frozenset(mapping[name] for name in pair) for pair in reading.pairs}
    assert signatures(other) == {tuple(mapping[name] for name in entry.assignment) for entry in reading.assignments}
    found = {entry.assignment: entry for entry in other.assignments}

    def moved_producer(producer):
        return Producer(producer.action, tuple(mapping[name] for name in producer.inputs), producer.target)

    for entry in reading.assignments:
        recovered = found[tuple(mapping[name] for name in entry.assignment)]
        assert recovered.signals == {mapping[name]: tag for name, tag in entry.signals.items()}
        assert recovered.producers == {mapping[name]: moved_producer(p) for name, p in entry.producers.items()}
        assert recovered.unfinished == {mapping[name]: moved_producer(p) for name, p in entry.unfinished.items()}


def starts(n):
    row = (0, 1, 2)
    pairs = read_knots([row], n).pairs
    assert pairs == {frozenset(pair) for pair in combinations(row, 2)}
    for pair in pairs:
        rows = [row]
        for name in range(3, 2 + n):
            rows.append((*pair, name))
            reading = read_knots(rows, n)
            if len(rows) < n:
                assert reading.pairs == {pair}
        assert len(reading.pairs) == n * (n - 1) // 2
    rows = core(n)
    empty = read_knots(rows, n)
    first_counts = set()
    for pair in empty.pairs:
        answer = read_knots([*rows, (*pair, n + 2)], n)
        assert answer.assignments and answer.pairs
        first_counts.add((len(answer.assignments), len(answer.pairs)))
    assert first_counts == ({(120, 11)} if n == 5 else {(480, 10)})

    d, d2 = n + 2, n + 3
    first = [*rows, (2, 3, d)]
    two = [*first, (3 if n == 5 else 2, 4, d2)]
    early = read_knots(first, n)
    inferred = {entry.unfinished[d] for entry in early.assignments}
    assert len(inferred) == 10 and {p.inputs for p in inferred} == {(2, 3), (3, 2)}
    assert {p.target for p in inferred} == {advance(tag) for tag in SEED_ROLES}
    for a in (0, 1):
        assert frozenset((a, d)) in early.pairs
        alternative = read_knots([*first, (a, d, n + 3)], n)
        assert {entry.a for entry in alternative.assignments} == {a}
    interleaved = read_knots(two, n)
    assert all(len(entry.unfinished) == 2 for entry in interleaved.assignments)
    pending_finishes = [(0, d, n + 4), (0, d2, n + 5)]
    completed = read_knots([*two, *pending_finishes], n)
    reverse = read_knots([*two, *pending_finishes[::-1]], n)
    assert signatures(completed) == signatures(reverse) and completed.pairs == reverse.pairs
    shuffled(two, interleaved, n, 703 + n)
    shuffled([*two, *pending_finishes], completed, n, 803 + n)
    return {"initial_pairs": len(pairs), "first_claim_pairs": len(empty.pairs),
            "first_claim_targets": sorted({p.target for p in inferred}),
            "first_claim_input_orders": sorted({p.inputs for p in inferred}),
            "states": {label: [len(stage.assignments), len(stage.pairs)]
                       for label, stage in (("core", empty), ("one_claim", early),
                                            ("two_claims", interleaved), ("both_finished", completed))}}


def fifo(n, writes):
    rows = [(0, 1, 2)]
    queue = []
    unique = None
    previous = set()
    for name in range(3, 3 + writes):
        reading = read_knots(rows, n)
        assert reading.error is None and reading.pairs
        observed = signatures(reading)
        if previous:
            assert observed <= previous
        previous = observed
        if len(observed) == 1 and unique is None:
            unique = len(rows)
        queue = [pair for pair in queue if pair in reading.pairs]
        queue.extend(sorted(reading.pairs - set(queue), key=lambda pair: sorted(pair)))
        rows.append((*queue.pop(0), name))
    reading = read_knots(rows, n)
    assert reading.error is None and reading.pairs
    shuffled(rows, reading, n, 864 + n)
    assert not previous or signatures(reading) <= previous
    if unique is None and len(reading.assignments) == 1:
        unique = len(rows)
    return {"knots": len(rows), "first_unique_at": unique, "assignments": len(reading.assignments),
            "offers": len(reading.pairs)}


class Fixture:
    """Expected producer records are kept here, outside the unmarked reader."""

    def __init__(self, n):
        self.n = n
        self.rows = core(n)
        self.reading = read_knots(self.rows, n)
        self.assigned = tuple(range(n + 2))
        seed_names = range(n - 3, n + 2)
        self.complete = dict(zip(SEED_ROLES, seed_names))
        self.next_partner = {tag: (2 if n == 6 else self.complete[SEED_ROLES[(i + 1) % 5]])
                             for i, tag in enumerate(SEED_ROLES)}
        self.producers = {}
        self.pending = {}
        self.steps = [[len(self.rows), len(self.reading.assignments), len(self.reading.pairs)]]
        self.h_services = []
        self.other_producer = None
        self.extra_invalid = {}

    def write(self, pair):
        assert frozenset(pair) in self.reading.pairs, (self.n, len(self.rows), pair)
        name = len(self.rows) + 2
        last = signatures(self.reading)
        self.rows.append((*pair, name))
        self.reading = read_knots(self.rows, self.n)
        current = signatures(self.reading)
        assert self.assigned in current <= last and self.reading.pairs
        if len(current) != self.steps[-1][1]:
            self.steps.append([len(self.rows), len(current), len(self.reading.pairs)])
            shuffled(self.rows, self.reading, self.n, len(self.rows))
        return name

    def check_producers(self):
        parsed = next(entry for entry in self.reading.assignments if entry.assignment == self.assigned)
        assert parsed.signals == {name: tag for tag, name in self.complete.items()}
        assert parsed.producers == self.producers
        assert parsed.unfinished == {name: producer for name, producer, _ in self.pending.values()}
        assert all(frozenset((0, d)) in self.reading.pairs for d in parsed.unfinished)

    def start(self, producer, next_partner):
        assert producer.target not in self.complete and producer.target not in self.pending
        d = self.write(producer.inputs)
        self.pending[producer.target] = (d, producer, next_partner)
        self.check_producers()

    def finish(self, tag):
        d, producer, partner = self.pending.pop(tag)
        r = self.write((d, 0))
        self.complete[tag] = r
        self.producers[r] = producer
        self.next_partner[tag] = partner
        self.check_producers()

    def start_advance(self, source, partner=None):
        target = advance(source)
        c = self.complete[source]
        u = self.next_partner[source] if partner is None else self.complete[partner]
        self.start(Producer("advance", (c, u), target), c)
        if source[0] == "H" and source[1] > 0:
            actual = self.producers[u]
            self.h_services.append({"h": source[1], "partner": partner, "actual_producer": actual.action})
        return target

    def move(self, source, steps=1, partner=None):
        for _ in range(steps):
            target = advance(source)
            if target not in self.complete:
                self.start_advance(source, partner)
                self.finish(target)
            source = target
        return source

    def meet(self, kinds, i, j, parent_kind):
        first, second, output = ((kind, i, j) for kind in kinds)
        inputs = (self.complete[first], self.complete[second])
        self.start(Producer("meeting", inputs, output), self.complete[parent_kind, i, j])
        self.finish(output)
        return output

    def wrong_producer_control(self):
        self.move(("V", 4, 20), 12)
        self.move(("B", 1, 5), 3)
        a = self.meet(("V", "B", "A"), 4, 32, "B")
        arriving = self.move(a)
        assert arriving == ("A", 5, 35)
        source, valid_partner = ("H", 5, 0), ("R0", 5, 15)
        assert advance(source) not in self.complete and advance(source) not in self.pending
        rejected = (self.complete[source], self.complete[arriving])
        accepted = (self.complete[source], self.complete[valid_partner])
        assert frozenset(rejected) not in self.reading.pairs and frozenset(accepted) in self.reading.pairs
        assert self.producers[self.complete[arriving]].action == "advance"
        assert len(self.reading.assignments) == 1
        self.extra_invalid["matching_product_address_but_wrong_producer"] = [
            *self.rows, (*rejected, len(self.rows) + 2),
        ]
        self.other_producer = {"advance_target": advance(source), "omitted_advance_partner": arriving,
                               "offered_advance_partner": valid_partner, "knots": len(self.rows)}

    def one_return(self, carrier, i, e, run_control):
        g, p, q, r = (f"{kind}{e}" for kind in "GPQR")
        x = "B" if e == 0 else "A"
        height = (5 + 2 * e) * i
        self.move(("V", i, 0), height)
        self.move((g, 1 + e, (5 + 2 * e) * (1 + e)), (i - (1 + e)) // 3)
        assert self.move(carrier, i - carrier[1]) == (carrier[0], i, height)
        product = self.meet(("V", carrier[0], x), i, height, carrier[0])
        self.meet((g, "V", p), i, height, g)
        self.meet((x, p, q), i, height, p)
        changing_r = self.meet((q, g, r), i, height, q)
        changing_h = self.move(("H", i, 0), partner=product)
        for offset in range(1, i):
            changing_r = self.move(changing_r)
            if offset == 1 and run_control:
                self.wrong_producer_control()
            changing_h = self.move(changing_h, partner=changing_r)
        assert changing_h == ("H", 2 * i, 0)
        assert self.move(changing_r) == (r, 2 * i, 0)
        return product, self.meet((r, "H", "V"), 2 * i, 0, "H")


def malformed(n, extra):
    rows = core(n)
    d = n + 2
    cases = {"duplicate_knot": [*rows, rows[0]], "incompatible_start": [(0, 1, 2), (0, 3, 4)],
             "orphan_finish": [*rows, (0, d, d + 1)],
             "cyclic_introductions": [*rows, (2, d, d + 1), (0, d + 1, d + 2),
                                     (2, d + 2, d + 3), (0, d + 3, d)],
             "both_common_names_in_finishes": [*rows, (2, 3, d), (2, 4, d + 1), (0, d, d + 2), (1, d + 1, d + 3)],
             "wrong_version": core(6) if n == 5 else [*core(5), (2, 3, 7)], **extra}
    result = {}
    for label, sample in cases.items():
        reading = read_knots(sample, n)
        assert reading.error and not reading.assignments and not reading.pairs, (n, label)
        shuffled(sample, reading, n, 437 + len(sample))
        result[label] = reading.error
    return result


def guided(n, rounds=3):
    fixture = Fixture(n)
    held = fixture.start_advance(("H", 0, 0))
    fixture.move(("V", 1, 0), 5)
    fixture.finish(held)
    carrier = ("A", 1, 5)
    returns = []
    for i, e in ((1, 0), (2, 1), (4, 0))[:rounds]:
        carrier, next_pulse = fixture.one_return(carrier, i, e, i == 4)
        returns.append({"pulse": next_pulse, "completed_at_knots": len(fixture.rows)})
    shuffled(fixture.rows, fixture.reading, n, 218 + n)
    e_uses = sorted(producer.target for producer in fixture.producers.values() if n == 6 and 2 in producer.inputs)
    assert all(2 == producer.inputs[1] and producer.action == "advance"
               and producer.target in {advance(seed) for seed in SEED_ROLES}
               for producer in fixture.producers.values() if n == 6 and 2 in producer.inputs)
    summary = {"knots": len(fixture.rows), "live_assignments": len(fixture.reading.assignments),
               "offers": len(fixture.reading.pairs), "returns": returns, "assignment_changes": fixture.steps,
               "first_unique_at": next((k for k, count, _ in fixture.steps if count == 1), None),
               "h_services": fixture.h_services, "initial_helper_uses": e_uses,
               "history_sensitive_control": fixture.other_producer,
               "malformed": malformed(n, fixture.extra_invalid)}
    return fixture, summary


def recover_from_states(names, allowed):
    """Apply the predecessor's flip test to a named table with no writer's input."""
    recovered = set()
    masks = {name: 1 << k for k, name in enumerate(names)}
    while len(names) > 2:
        for x in names:
            mx = masks[x]
            can_flip = {word for word in allowed if word ^ mx in allowed}
            rest = [name for name in names if name != x]
            partners = [(y, z) for y, z in combinations(rest, 2)
                        if {word for word in allowed if bool(word & masks[y]) != bool(word & masks[z])} == can_flip]
            if partners:
                pair, = partners
                break
        else:
            raise AssertionError("no single-use distinction in table")
        recovered.add(frozenset((x, *pair)))
        allowed = {word & ~mx for word in allowed}
        names = rest
    assert len(allowed) == 4
    return recovered


def recovery_control(fixture):
    rows = fixture.rows[:fixture.n + 5]
    names = sorted({name for row in rows for name in row}, reverse=True)
    masks = {name: 1 << k for k, name in enumerate(names)}
    allowed = {word for word in range(1 << len(names))
               if all(len({bool(word & masks[name]) for name in row}) == 2 for row in rows)}
    found = recover_from_states(names, allowed)
    assert found == {frozenset(row) for row in rows}
    from_states = read_knots(found, fixture.n)
    direct = read_knots(rows, fixture.n)
    assert from_states.pairs == direct.pairs and signatures(from_states) == signatures(direct)
    states_by_role = {entry.assignment: (entry.producers, entry.unfinished) for entry in from_states.assignments}
    assert states_by_role == {entry.assignment: (entry.producers, entry.unfinished) for entry in direct.assignments}
    return {"names": len(names), "allowed_states": len(allowed), "knots": len(found),
            "assignments": len(from_states.assignments), "offers": len(from_states.pairs)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rounds", type=int, choices=(1, 2, 3), default=3)
    parser.add_argument("--fifo-writes", type=int, default=120)
    arguments = parser.parse_args()
    result = {}
    for seed_count in (5, 6):
        fixture, summary = guided(seed_count, arguments.rounds)
        result[seed_count] = {"start": starts(seed_count), "fifo": fifo(seed_count, arguments.fifo_writes),
                              "fixture": summary, "from_full_states": recovery_control(fixture)}
    print(json.dumps(result, indent=2))
