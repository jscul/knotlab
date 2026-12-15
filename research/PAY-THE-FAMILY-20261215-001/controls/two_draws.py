"""Price an anonymous two-payment event on two seed-grown 26+2 openings."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations_with_replacement, pairwise
import json
from math import comb, prod
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "KEEP-THE-BLOCK-20261215-001/paired"))
from physical import Tape
from paired import issue_groups, literal_parts, pay, rename


def take_one(diagram, state, pilot=False):
    groups = issue_groups(state[1])
    size = len(state[1])
    names_to_part = {name: part for part in literal_parts(diagram, state) for name in part}
    for group in groups:
        for a, b in pairwise(group):
            assert rename(diagram, state[0], {a: b, b: a}) == state[0]

    first_issue = tuple(range(39, 45))
    counts = Counter()
    masses = defaultdict(Fraction)
    representatives = 0
    for a, b in combinations_with_replacement(groups, 2):
        if a == b:
            if len(a) < 2:
                continue
            pair = a[:2]
            multiplicity = comb(len(a), 2)
        else:
            pair = (a[0], b[0])
            multiplicity = len(a) * len(b)
        part = names_to_part[pair[0]]
        if pair[1] not in part:
            assert not diagram.meet(state[0], pair)
            continue
        child, status = pay(diagram, state, pair, first_issue)
        assert status == "paid"
        receiver = next(part for part in literal_parts(diagram, child) if first_issue[0] in part)
        assert set(first_issue) <= receiver
        assert diagram.meet(child[0], first_issue[:2])
        counts[len(receiver)] += multiplicity
        masses[len(receiver)] += Fraction(2 * multiplicity, size * (len(part) - 1))
        representatives += 1
        if pilot:
            break

    if not pilot:
        assert sum(counts.values()) == 326
        assert sum(masses.values()) == 1
    event = sum(mass * Fraction(30, (size + 4) * (receiver - 1)) for receiver, mass in masses.items())
    return {
        "representatives": representatives,
        "first_pair_counts_by_receipt_part_size": dict(sorted(counts.items())),
        "first_draw_masses_by_receipt_part_size": dict(sorted(masses.items())),
        "chance_second_pays_two_from_first_issue": event,
    }


def run(pilot=False):
    prefix = Tape()
    for pair in ((1, 2), (3, 9), (4, 10), (5, 15)):
        prefix.spend(*pair)

    diagram = prefix.d
    openings = {}
    switches = {"four_partner": (6, 11), "six_partner": (6, 21)}
    for label, pair in switches.items():
        state, status = pay(diagram, prefix.state, pair, tuple(range(33, 39)))
        assert status == "paid"
        assert sorted(map(len, literal_parts(diagram, state))) == [2, 26]
        openings[label] = state

    x = openings["four_partner"]
    z = openings["six_partner"]
    translate = {11: 21}
    assert {frozenset(translate.get(name, name) for name in p) for p in literal_parts(diagram, z)} == set(
        literal_parts(diagram, x)
    )
    assert rename(diagram, z[0], translate) != x[0]

    rows = {label: take_one(diagram, state, pilot) for label, state in openings.items()}
    four_probability = rows["four_partner"]["chance_second_pays_two_from_first_issue"]
    six_probability = rows["six_partner"]["chance_second_pays_two_from_first_issue"]
    if not pilot:
        assert rows["four_partner"]["first_pair_counts_by_receipt_part_size"] == {6: 4, 28: 69, 30: 253}
        assert rows["six_partner"]["first_pair_counts_by_receipt_part_size"] == {6: 1, 30: 325}
        assert four_probability > six_probability

    return {
        "rank": 5,
        "prefix": prefix.rows,
        "first_four_draw_price": prod(row["global_price"] for row in prefix.rows),
        "fifth_pairs": switches,
        "fifth_pair_price_each": Fraction(1, 276),
        "open_sizes": [2, 26],
        "branches": rows,
        "difference": four_probability - six_probability,
    }


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true", help="Price only one first pair class in each opening.")
    args = parser.parse_args()
    print(json.dumps(run(args.pilot), indent=2, default=str))
