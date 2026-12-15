"""Literal checks of the local sixes and their prepared whole-system swap."""

from argparse import ArgumentParser
from fractions import Fraction
from itertools import combinations
import json
from math import prod
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "FIRST-USE-20261215-001/audit"))
from paired import Diagram, SEED, compact, conjunction, literal_parts, mixed, parity, pay, prepayment_price, rename


def raw(diagram, live, groups, value):
    return conjunction(diagram, [parity(diagram, live, value), *(mixed(diagram, group) for group in groups)])


class Tape:
    def __init__(self):
        self.d = Diagram()
        self.state = (self.d.primitive(SEED), frozenset(SEED))
        self.rows = []

    def spend(self, first, second):
        rank = len(self.rows) + 1
        fresh = tuple(range(9 + 6 * (rank - 1), 15 + 6 * (rank - 1)))
        pair = tuple(sorted((first, second)))
        weight = prepayment_price(self.d, self.state, pair)
        self.state, status = pay(self.d, self.state, pair, fresh)
        assert status == "paid"
        self.rows.append({"rank": rank, "paid": pair, "new": fresh, "global_price": weight})
        if len(self.d.nodes) > 29000:
            self.d, states = compact(self.d, {"main": self.state})
            self.state = states["main"]
        return fresh

    def confirm(self, local, local_missing):
        missing = self.d.negate(self.state[0])
        outside = self.d.exists(missing, set(local))
        assert self.d.and_(outside, local_missing) == missing

    def odd_filter(self, cohort):
        first = self.spend(*cohort[:2])
        second = self.spend(*cohort[2:4])
        third = self.spend(*first[:2])
        self.spend(cohort[4], first[2])
        self.spend(second[0], third[0])

    def expand_for_two(self, cohort):
        chosen, first, second = [self.spend(*cohort[i:i + 2]) for i in range(0, 6, 2)]
        self.odd_filter(chosen)
        for group in (first, second):
            self.confirm(group, raw(self.d, group, [group], 0))
        return first, second

    def ordinary_sixes_and_triples(self, initial, batches):
        a = self.spend(*initial[:2])
        b = self.spend(initial[2], a[0])
        c = self.spend(a[1], b[0])
        e = self.spend(a[2], b[1])
        groups = [c, e]
        triples = [initial[3:], a[3:]]
        four = b[2:]
        x = self.spend(*four[:2])
        y = self.spend(*four[2:])
        self.spend(x[0], y[0])
        for _ in range(batches):
            first, second, *groups = groups
            triples.extend((first[3:], second[3:]))
            groups.extend(self.spend(u, v) for u, v in zip(first[:3], second[:3]))
        for group in groups:
            self.odd_filter(group)
        return triples


def literal_sizes(diagram, root, names):
    remaining = set(names)
    sizes = []
    while remaining:
        first = min(remaining)
        others = {name for name in remaining - {first} if diagram.meet(root, (first, name))}
        sizes.append(1 + len(others))
        remaining -= {first} | others
    return sorted(sizes)


def next_local(diagram, starting, schedule):
    states = dict(starting)
    issues = []
    for index, pair in enumerate(schedule):
        fresh = tuple(range(9 + 6 * index, 15 + 6 * index))
        for label, selected in states.items():
            states[label], status = pay(diagram, selected, pair, fresh)
            assert status == "paid", (label, pair)
        issues.append(fresh)
    return states, issues


def local_checks():
    d = Diagram()
    a, b = (1, 2, 3), (4, 5, 6)
    live = frozenset((*a, *b))
    target = {"T": (d.negate(raw(d, live, (a, b), 1)), live),
              "O": (d.negate(raw(d, live, (), 1)), live)}
    raw_inputs = {f"free_{p}": (d.negate(parity(d, live, p)), live) for p in (0, 1)}
    first_draws = []
    for pair in combinations(sorted(live), 2):
        result, (fresh,) = next_local(d, target, (pair,))
        remaining = live - set(pair)
        aim = raw(d, (*remaining, *fresh), (fresh,), 0)
        assert d.negate(result["O"][0]) == aim
        if set(pair) & set(a) and set(pair) & set(b):
            constraints = [parity(d, set(group) - set(pair), 1) for group in (a, b)]
        else:
            constraints = [raw(d, remaining, (remaining,), 0)]
        aim = conjunction(d, [raw(d, fresh, (fresh,), 0), *constraints])
        assert d.negate(result["T"][0]) == aim
        first_draws.append({"paid": pair, "T_after_sizes": literal_sizes(d, result["T"][0], result["T"][1]),
                            "O_after_sizes": literal_sizes(d, result["O"][0], result["O"][1])})

    cross_schedule = ((1, 4), (2, 3), (5, 6))
    cut, new = next_local(d, target | raw_inputs, cross_schedule)
    expected = {"T": conjunction(d, [raw(d, group, (group,), 0) for group in new]),
                "O": raw(d, cut["O"][1], new, 0),
                "free": conjunction(d, [mixed(d, group) for group in new])}
    for label in target:
        assert d.negate(cut[label][0]) == expected[label]
    assert d.negate(d.and_(cut["free_0"][0], cut["free_1"][0])) == expected["free"]

    odd_schedule = ((1, 2), (3, 9), (4, 15), (5, 21), (6, 27))
    odd, _ = next_local(d, {"O": target["O"]} | raw_inputs, odd_schedule)
    actual, terminal = odd["O"]
    raw_words = d.negate(d.and_(odd["free_0"][0], odd["free_1"][0]))
    assert d.and_(raw_words, parity(d, terminal, 0)) == d.negate(actual)
    assert d.and_(raw_words, parity(d, terminal, 1))
    return {"all_first_draws": first_draws, "T_pin": {"tape": cross_schedule, "flexible_pieces": 3,
                                                      "T_signatures": ["111"], "O_signatures": ["001", "010", "100", "111"]},
            "O_pin": {"tape": odd_schedule, "flexible_pieces": 1, "O_signatures": ["1"]}}


def swap_control(tape, a, b, pairs):
    match = dict(zip(a, b)) | dict(zip(b, a))
    d, actual = tape.d, tape.state
    rival = (rename(d, actual[0], match), actual[1])
    states = {"actual": actual, "transport": rival}
    target = set(a)
    observations = []
    for rank, pair in enumerate(pairs, len(tape.rows) + 1):
        fresh = tuple(range(9 + 6 * (rank - 1), 15 + 6 * (rank - 1)))
        prices, profiles = {}, {}
        for label, state in states.items():
            root, live = state
            size = 1 + sum(d.meet(root, (pair[0], n)) for n in target - {pair[0]})
            prices[label] = Fraction(2, len(live) * (size - 1))
            states[label], status = pay(d, state, pair, fresh)
            assert status == "paid"
            profiles[label] = literal_sizes(d, states[label][0], (target - set(pair)) | set(fresh))
        target = (target - set(pair)) | set(fresh)
        observations.append({"paid": pair, "price": prices, "target_parts": profiles})
    return {"swap": match, "chosen_common_suffix": observations}


def run(pilot):
    local = local_checks()
    tape = Tape()
    for pair in ((1, 2), (3, 9), (4, 10), (5, 11), (6, 12), (7, 8)):
        initial = tape.spend(*pair)
    first, second = tape.expand_for_two(initial)
    left = tape.ordinary_sixes_and_triples(first, 0)
    t = sum(left, ())
    tape.confirm(t, raw(tape.d, t, left, 1))
    if pilot:
        return {"local_first_draws": len(local["all_first_draws"]), "T_ready_birth": len(tape.rows), "T": t}
    right = tape.ordinary_sixes_and_triples(second, 2)
    even = tuple(tape.spend(*group[:2]) for group in right)
    odd = tuple(group[2] for group in right)
    tape.confirm(t, raw(tape.d, t, left, 1))
    tape.confirm(odd, raw(tape.d, odd, (), 1))
    tape.confirm(even[0], raw(tape.d, even[0], (even[0],), 0))
    t_payers = ((left[0][0], left[1][0]), left[0][1:], left[1][1:])
    t_o = swap_control(tape, t, odd, t_payers)
    e_o = swap_control(tape, even[0], odd, (even[0][:2],))
    return {"rank": len(tape.rows), "all_prices": tape.rows,
            "exact_seed_to_cut_price": prod(row["global_price"] for row in tape.rows),
            "local": local, "parts": sorted(map(len, literal_parts(tape.d, tape.state))),
            "T": t, "O": odd, "E": even[0], "swapped_T_O": t_o, "swapped_E_O": e_o}


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    options = parser.parse_args()
    print(json.dumps(run(options.pilot), indent=2, default=str))
