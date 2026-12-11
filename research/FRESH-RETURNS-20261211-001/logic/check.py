"""Replay word, source and physical omission tests on a finite legal piece."""

import json
from dataclasses import dataclass
from itertools import combinations, product
from subprocess import run
from sys import executable
from time import monotonic

from knotlab.knots import check_knot
from knotlab.relations import Relation
from pysat.solvers import Solver


A, B = 1, 2
WORDS3 = frozenset(product((0, 1), repeat=3))
WORDS5 = frozenset(product((0, 1), repeat=5))
MIXED = WORDS3 - {(0, 0, 0), (1, 1, 1)}
FIVE = WORDS5 - {(0, 0, 1, 1, 0), (1, 1, 0, 0, 1)}
SEED = (("H", 0, 0), ("V", 1, 0), ("A", 1, 5), ("G0", 1, 5), ("G1", 2, 14))
MOVES = {
    "H": (1, 0), "V": (0, 1), "A": (1, 3), "B": (1, 9),
    "G0": (3, 15), "G1": (3, 21), "P0": (0, 1), "P1": (0, 1),
    "Q0": (0, 1), "Q1": (0, 1), "R0": (1, -5), "R1": (1, -7),
}
MEETINGS = {
    ("V", "A", "B"), ("V", "B", "A"),
    ("G0", "V", "P0"), ("G1", "V", "P1"), ("B", "P0", "Q0"), ("A", "P1", "Q1"),
    ("Q0", "G0", "R0"), ("Q1", "G1", "R1"), ("R0", "H", "V"), ("R1", "H", "V"),
}


@dataclass(frozen=True)
class Write:
    inputs: tuple
    helper: int | None
    d: int
    output: int
    private_knots: tuple


class Trace:
    """An explicitly selected legal piece, with identities assigned at each write."""

    def __init__(self):
        self.last = B
        self.knots = {}
        self.signals = {}
        self.writes = {}
        for seed in SEED:
            self.signals[seed] = self.add(A, B)

    def add(self, a, b):
        assert a != b and max(a, b) <= self.last
        self.last += 1
        self.knots[(a, b, self.last)] = (0, 1)
        return self.last

    def advance(self, before):
        kind, i, j = before
        di, dj = MOVES[kind]
        target = (kind, i + di, j + dj)
        assert min(target[1:]) >= 0
        self.produce(target, (before,))
        return target

    def meet(self, first, second, output):
        assert first[1:] == second[1:]
        assert (first[0], second[0], output) in MEETINGS
        target = (output, *first[1:])
        self.produce(target, (first, second))
        return target

    def produce(self, target, inputs):
        assert target not in self.signals
        given = tuple(self.signals[key] for key in inputs)
        if len(given) == 1:
            helper = self.add(A, B)
            d_input = (*given, helper)
        else:
            helper = None
            d_input = given
        d = self.add(*d_input)
        output = self.add(d, A)
        self.signals[target] = output
        self.writes[target] = Write(inputs, helper, d, output, ((*d_input, d), (d, A, output)))

    def made(self, omitted=None, restored=()):
        reached = set(SEED) | set(restored)
        for target, item in self.writes.items():
            if target != omitted and set(item.inputs) <= reached:
                reached.add(target)
        return reached

    def with_omission(self, target=None, knot_index=0, restored=()):
        exact = self.knots.copy()
        if target is not None:
            marked = self.writes[target].private_knots[knot_index]
            del exact[marked]
        for block in restored:
            exact[(A, B, self.signals[block])] = (0, 1)
        return exact


def finite_piece():
    trace = Trace()
    for i in range(5):
        trace.advance(("H", i, 0))
    for i, guide_j, guide_kind, old, new in ((1, 5, 0, "A", "B"), (2, 14, 1, "B", "A"), (4, 20, 0, "A", "B")):
        for j in range(guide_j):
            trace.advance(("V", i, j))
        old_carrier, v, guide = (old, i, guide_j), ("V", i, guide_j), (f"G{guide_kind}", i, guide_j)
        signal = trace.meet(v, old_carrier, new)
        p = trace.meet(guide, v, f"P{guide_kind}")
        q = trace.meet(signal, p, f"Q{guide_kind}")
        if i == 4:
            continue
        r = trace.meet(q, guide, f"R{guide_kind}")
        while r[2]:
            r = trace.advance(r)
        trace.meet(r, ("H", 2 * i, 0), "V")
        while signal[1] < 2 * i:
            signal = trace.advance(signal)
        if i == 2:
            trace.advance(("G0", 1, 5))
    mark = trace.advance(("A", 1, 5))
    trace.meet(("V", 2, 8), mark, "B")
    return trace


def formula(knots):
    return [tuple(n if letter == 0 else -n for n in triple)
            for triple, forbidden in knots.items() for letter in forbidden]


def fits(state, knots):
    return all(not any(all(state[n] == letter for n in triple) for letter in forbidden)
               for triple, forbidden in knots.items())


def previous_assignments():
    """Quantify each fresh name locally without a solver or input restriction."""
    cases = 0
    for given, raw in ((3, ((A, B, 4), (3, 4, 5), (5, A, 6))),
                       (4, ((3, 4, 5), (5, A, 6)))):
        rows = set(product((0, 1), repeat=given))
        for new in raw:
            extended = {row + (v,) for row in rows for v in (0, 1)
                        if fits(dict(enumerate(row + (v,), start=1)), {new: (0, 1)})}
            assert {row[:-1] for row in extended} == rows
            cases += len(rows)
            rows = extended
        if given == 4:
            projected = {(a, b, c, f, r) for a, b, c, f, _, r in rows}
            expected = {word for word in product((0, 1), repeat=5)
                        if not (word[2] == word[3] == 1 - word[0] and word[4] == word[0])}
            assert projected == expected
    return cases


def source(trace):
    private = {write.d: (key, write) for key, write in trace.writes.items()}
    split = {n: int(n == B or n in private) for n in range(1, trace.last + 1)}
    assert fits(split, trace.knots)
    largest = 0
    for n in split:
        changes = {n}
        if n == B:
            changes.add(A)
        if n in private:
            key, write = private[n]
            if write.helper is not None:
                input_name = write.helper
            else:
                use = write.inputs[1] if key[0] in {"A", "B"} else write.inputs[0]
                assert frozenset((use[0], key[0])) not in {frozenset(rule[:2]) for rule in MEETINGS}
                input_name = trace.signals[use]
            changes.update((write.output, input_name))
        assert fits({n: v ^ (n in changes) for n, v in split.items()}, trace.knots), (n, changes)
        largest = max(largest, len(changes))
    return {"distinctions": len(split), "largest_change": largest}


def reads(solver, names, words):
    return frozenset(word for word in words if solver.solve(
        assumptions=[n if bit else -n for n, bit in zip(names, word)],
    ))


def knot_flags(rows, width):
    names = tuple(str(i) for i in range(width))
    report = check_knot(Relation(names, rows), names[:-1], names[-1])
    return [report.binding, report.loss_on_erasure, report.coexistence]


def word_text(words):
    return sorted("".join(str(int(v)) for v in word) for word in words)


def knotlab_check(knots, shown, expected):
    cnf = formula(knots)
    encoded = "; ".join(" ".join(f"{'~' if n < 0 else ''}v{abs(n)}" for n in clause) for clause in cnf)
    used = {n for triple in knots for n in triple}
    witnesses = sorted(used - set(shown))
    names = [f"v{n}" for n in shown]
    arguments = [executable, "-B", "-m", "knotlab", "check", "--cnf", encoded,
                 "--loops", *names[:-1], "--contact", names[-1], "--json"]
    if witnesses:
        arguments.extend(("--witnesses", *(f"v{n}" for n in witnesses)))
    raw = run(arguments, capture_output=True, text=True, check=True)
    report = json.loads(raw.stdout)
    assert report["allowed"] == word_text(expected), (shown, report["allowed"])
    return {"words": len(expected), "K1_K2_K3": [report[key] for key in ("binding", "loss_on_erasure", "coexistence")]}


def supplement(trace):
    return {
        i: (("V", i, j), (y, i, j), (x, i, j), (f"P{e}", i, j), (f"Q{e}", i, j))
        for i, j, y, x, e in ((1, 5, "A", "B", 0), (2, 14, "B", "A", 1), (4, 20, "A", "B", 0))
    }


def assembled_checks(trace):
    measured = supplement(trace)
    pulses = tuple(("V", i, 0) for i in measured)
    seed_names = (A, B, *(trace.signals[key] for key in SEED))
    seed_words = tuple(product((0, 1), repeat=len(seed_names)))
    old_expected = {row for row in seed_words if row[0] != row[1] or all(v != row[0] for v in row[2:])}
    quartets = tuple(combinations(sorted({key for group in measured.values() for key in group}), 4))
    words4 = frozenset(product((0, 1), repeat=4))
    checks = []

    def compare(target=None, knot_index=0, restored=()):
        physical = trace.with_omission(target, knot_index, restored)
        expected_made = trace.made(target, restored)
        with Solver(name="glucose4", bootstrap_with=formula(physical)) as solver:
            assert reads(solver, seed_names, seed_words) == old_expected
            for block, signal in trace.signals.items():
                want = MIXED if block in expected_made else WORDS3
                assert reads(solver, (A, B, signal), WORDS3) == want, (block, target, knot_index)
            for raw in physical:
                assert reads(solver, raw, WORDS3) == MIXED, (raw, target, knot_index)
            if target is None:
                for quartet in quartets:
                    assert reads(solver, tuple(trace.signals[key] for key in quartet), words4) == words4, quartet
            five_readings = {}
            for i, block_names in measured.items():
                want = WORDS5 if target in (block_names[2], block_names[4]) else FIVE
                actual = reads(solver, tuple(trace.signals[key] for key in block_names), WORDS5)
                assert actual == want, (i, target, knot_index, restored)
                flags = knot_flags(actual, 5)
                assert flags == [want == FIVE, True, True]
                five_readings[i] = {"words": len(actual), "K1_K2_K3": flags}
        checks.append({"omission": target, "first_or_last": knot_index, "restored": restored,
                       "pulses_made": [key[1] for key in pulses if key in expected_made],
                       "five_name_readings": five_readings})

    compare()
    for _, _, fresh, _, q in measured.values():
        for marked in (fresh, q):
            for knot_index in (0, 1):
                compare(marked, knot_index)
    compare(("H", 5, 0))
    compare(("B", 2, 8))
    first_product = measured[1][2]
    compare(first_product, restored=(("V", 2, 0),))
    compare(first_product, restored=(first_product,))
    assert checks[-2]["pulses_made"] == [1, 2]
    assert checks[-1]["pulses_made"] == [1, 2, 4]
    assert all(check["pulses_made"] == [1] for check in checks if check["omission"] == first_product and not check["restored"])
    return {"original_assignments_each_case": len(old_expected),
            "free_quartets_among_the_fifteen_measured_signals": len(quartets), "cases": checks}


def raw_checks(trace):
    cases = {}
    for i, keys in supplement(trace).items():
        output = trace.writes[keys[2]]
        dependent = trace.writes[keys[4]]
        physical = {knot: (0, 1) for knot in (*output.private_knots, *dependent.private_knots)}
        shown = tuple(trace.signals[key] for key in keys)
        intact = knotlab_check(physical, shown, FIVE)
        removed = [knotlab_check({k: literals for k, literals in physical.items() if k != marked}, shown, WORDS5)
                   for marked in physical]
        cases[i] = {"intact": intact, "after_each_of_four_local_omissions": removed,
                    "excluded_intact": word_text(WORDS5 - FIVE)}
    return cases


def polarity_and_rival():
    """Independent small discriminator for dropping half a knot or adding a rival."""
    seeds = {(1, 2, c): (0, 1) for c in (3, 4, 7, 8)}
    first, last = (3, 4, 5), (5, 1, 6)
    original = {**seeds, first: (0, 1), last: (0, 1)}
    shown = (1, 2, 6)
    intact = knotlab_check(original, shown, MIXED)
    first_gone = {k: v for k, v in original.items() if k != first}
    last_gone = {k: v for k, v in original.items() if k != last}
    opened = knotlab_check(first_gone, shown, WORDS3)
    first_half = knotlab_check({**first_gone, first: (1,)}, shown, MIXED | {(1, 1, 1)})
    last_half = knotlab_check({**last_gone, last: (1,)}, shown, MIXED | {(0, 0, 0)})
    # The final knot of the rival reuses the existing output. This is a
    # comparison relation, outside the rule that every write has a fresh name.
    rival = knotlab_check({**first_gone, (7, 8, 9): (0, 1), (9, 1, 6): (0, 1)}, shown, MIXED)
    return {"intact": intact, "one_knot_deleted": opened, "first_clause_only": first_half,
            "last_clause_only": last_half, "intact_rival_producer": rival}


def main():
    then = monotonic()
    trace = finite_piece()
    result = {
        "exhaustive_prefix_assignments": previous_assignments(),
        "physical_knots": len(trace.knots),
        "registered_signals": len(trace.signals),
        "finite_source": source(trace),
        "assembled": assembled_checks(trace),
        "knotlab_raw_five_name_readings": raw_checks(trace),
        "knotlab_polarity_and_rival": polarity_and_rival(),
    }
    result["seconds"] = round(monotonic() - then, 3)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
