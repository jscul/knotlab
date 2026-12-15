"""Literal equal-price loss and its anonymous two-payment odds."""

from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction
from itertools import combinations_with_replacement, pairwise
import json
from math import comb
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "NEXT-THREE-20261215-001/controls"))
from prepared import Diagram, conjunction, grow_prefix, literal_parts, parity, pay, price_of, raw, rename


def two_payment_law(diagram, state, groups, pilot=False):
    first_issue = tuple(range(49, 55))
    parts = {name: part for part in literal_parts(diagram, state) for name in part}
    names = len(state[1])
    masses = Counter()
    main_counts = Counter()
    legal_count = 0
    for group in groups:
        for a, b in pairwise(group):
            assert rename(diagram, state[0], {a: b, b: a}) == state[0]
    for a, b in combinations_with_replacement(groups, 2):
        if a == b:
            pair, multiplicity = a[:2], comb(len(a), 2)
        else:
            pair, multiplicity = (a[0], b[0]), len(a) * len(b)
        part = parts[pair[0]]
        if pair[1] not in part:
            assert not diagram.meet(state[0], pair)
            continue
        child, status = pay(diagram, state, pair, first_issue)
        assert status == "paid"
        receiver = next(part for part in literal_parts(diagram, child) if first_issue[0] in part)
        assert set(first_issue) <= receiver
        legal_count += multiplicity
        masses[len(receiver)] += Fraction(2 * multiplicity, names * (len(part) - 1))
        if len(part) == 30:
            main_counts[len(receiver)] += multiplicity
            if pilot:
                break

    probability = sum(mass * Fraction(30, (names + 4) * (receiver - 1)) for receiver, mass in masses.items())
    if not pilot:
        assert sum(masses.values()) == 1 and legal_count == 437
        assert sum(main_counts.values()) == comb(30, 2)
    return {
        "main_paid_pair_counts_by_issue_part_size": dict(sorted(main_counts.items())),
        "first_draw_mass_by_issue_part_size": {size: str(mass) for size, mass in sorted(masses.items())},
        "probability_second_pays_two_from_first_issue": probability,
    }


def run(pilot=False):
    diagram = Diagram()
    prefix, rows, groups = grow_prefix(diagram)
    a, b, c, d, e = groups
    prepare = (b[0], c[0])
    prepare_price = price_of(diagram, prefix, prepare)
    g = tuple(range(37, 43))
    common, status = pay(diagram, prefix, prepare, g)
    assert status == "paid"

    old_pair = (5, 6)
    source_issue = tuple(range(43, 49))
    source = {"X": (a[0], c[1]), "Z": (b[1], d[0])}
    left = (c[2:], b[1:], d, e, g, source_issue)
    right = (a, c[1:], d[1:], e, g, source_issue)
    groups_after = {"X": [old_pair, a[1:], *left], "Z": [old_pair, b[2:], *right]}
    early_watch = (a[1], c[2])
    late_watch = (c[3], g[0])
    next_pair = (c[2], e[0])
    assert diagram.meet(common[0], early_watch)
    outcomes = {}
    for label, pair in source.items():
        price = price_of(diagram, common, pair)
        assert price == Fraction(1, 405)
        state, status = pay(diagram, common, pair, source_issue)
        assert status == "paid" and sorted(map(len, literal_parts(diagram, state))) == [2, 2, 30]
        spare_pair, detached, *ordinary = groups_after[label]
        core = state[1] - set(spare_pair) - set(detached)
        missing = conjunction(diagram, [parity(diagram, spare_pair, 1), parity(diagram, detached, 1), raw(diagram, core, ordinary, 1)])
        assert diagram.negate(state[0]) == missing
        assert diagram.meet(state[0], early_watch) == (label == "Z")
        assert diagram.meet(state[0], late_watch)
        next_price = price_of(diagram, state, next_pair)
        next_state, status = pay(diagram, state, next_pair, tuple(range(49, 55)))
        assert next_price == Fraction(1, 493) and status == "paid"
        assert diagram.meet(next_state[0], late_watch) == (label == "Z")
        outcomes[label] = {"paid": pair, "price": price, "early_watch_after": label == "Z",
                           "common_next_price": next_price, "late_watch_after": label == "Z",
                           **two_payment_law(diagram, state, groups_after[label], pilot)}

    a, b = (outcome["probability_second_pays_two_from_first_issue"] for outcome in outcomes.values())
    if not pilot:
        assert outcomes["X"]["main_paid_pair_counts_by_issue_part_size"] == {6: 6, 30: 9, 32: 144, 34: 276}
        assert outcomes["Z"]["main_paid_pair_counts_by_issue_part_size"] == {6: 3, 32: 81, 34: 351}
        assert a > b
    return {"prefix_from_even_six": rows, "extra_preparation": prepare, "extra_price": prepare_price,
            "early_watch": early_watch, "common_next_pair": next_pair, "late_watch": late_watch,
            "outcomes": outcomes, "two_row_difference_X_minus_Z": a - b}


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    print(json.dumps(run(parser.parse_args().pilot), indent=2, default=str))
