"""Check a pair of independently reproducible 26-name opening types."""

from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction
from itertools import combinations_with_replacement, pairwise
import json
from math import comb, prod
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "KEEP-THE-BLOCK-20261215-001/paired"))
from physical import raw
from paired import Diagram, conjunction, parity, pay, rename


def literal_parts(diagram, state):
    relation, names = state
    pending = set(names)
    parts = []
    while pending:
        first = min(pending)
        part = frozenset([first, *(name for name in pending - {first} if diagram.meet(relation, (first, name)))])
        parts.append(part)
        pending.difference_update(part)
    return parts


def price_of(diagram, state, pair):
    part = next(part for part in literal_parts(diagram, state) if pair[0] in part)
    assert pair[1] in part
    return Fraction(2, len(state[1]) * (len(part) - 1))


def grow_prefix(diagram):
    seed = frozenset(range(1, 7))
    state = diagram.negate(raw(diagram, seed, [seed], 0)), seed
    rows = []
    for rank, pair in enumerate(((1, 2), (3, 7), (4, 8), (13, 19), (9, 14)), start=1):
        price = price_of(diagram, state, pair)
        fresh = tuple(range(6 * rank + 1, 6 * rank + 7))
        state, status = pay(diagram, state, pair, fresh)
        assert status == "paid"
        rows.append({"paid": pair, "fresh": fresh, "price": price})
    groups = ((10, 11, 12), (15, 16, 17, 18), tuple(range(20, 25)), tuple(range(25, 31)), tuple(range(31, 37)))
    pair = (5, 6)
    missing = conjunction(diagram, [raw(diagram, state[1] - set(pair), groups, 0), parity(diagram, pair, 1)])
    assert diagram.negate(state[0]) == missing
    return state, rows, groups


def opening(diagram, state, pair):
    price = price_of(diagram, state, pair)
    full, status = pay(diagram, state, pair, tuple(range(37, 43)))
    assert status == "paid"
    parts = literal_parts(diagram, full)
    assert sorted(map(len, parts)) == [2, 2, 26]
    main = next(part for part in parts if len(part) == 26)
    missing = diagram.negate(full[0])
    factor = diagram.exists(missing, set(full[1] - main))
    exterior = conjunction(diagram, [parity(diagram, (5, 6), 1), parity(diagram, (11, 12), 1)])
    assert diagram.and_(factor, exterior) == missing
    return (diagram.negate(factor), main), price


def reuse_event(diagram, state, groups, pilot):
    counts = Counter()
    for group in groups:
        for a, b in pairwise(group):
            assert rename(diagram, state[0], {a: b, b: a}) == state[0]
    fresh = tuple(range(43, 49))
    for a, b in combinations_with_replacement(groups, 2):
        if a == b:
            pair = a[:2]
            multiplicity = comb(len(a), 2)
        else:
            pair = a[0], b[0]
            multiplicity = len(a) * len(b)
        child, status = pay(diagram, state, pair, fresh)
        assert status == "paid"
        part = next(part for part in literal_parts(diagram, child) if fresh[0] in part)
        assert set(fresh) <= part
        counts[len(part)] += multiplicity
        if pilot:
            break
    if not pilot:
        assert sum(counts.values()) == 325
    event = sum(Fraction(count, 325 * (size - 1)) for size, count in counts.items())
    return {"first_pairs_by_fresh_part_size": dict(sorted(counts.items())), "second_reuses_two": event}


def run(pilot):
    diagram = Diagram()
    prefix, rows, groups = grow_prefix(diagram)
    x, x_price = opening(diagram, prefix, (10, 15))
    z, z_price = opening(diagram, prefix, (10, 25))
    assert x_price == z_price == Fraction(1, 299)
    assert rename(diagram, z[0], {15: 25}) != x[0]
    assert {25 if name == 15 else name for name in z[1]} == set(x[1])
    assert literal_parts(diagram, x) == [x[1]] and literal_parts(diagram, z) == [z[1]]
    fresh = tuple(range(37, 43))
    x_gr = (groups[1][1:], *groups[2:], fresh)
    z_gr = (*groups[1:3], groups[3][1:], groups[4], fresh)
    xd = reuse_event(diagram, x, x_gr, pilot)
    zd = reuse_event(diagram, z, z_gr, pilot)
    difference = xd["second_reuses_two"] - zd["second_reuses_two"]
    if not pilot:
        assert difference == Fraction(878, 424125)
    return {
        "prefix_from_E6": rows,
        "prefix_price_in_its_family": prod(row["price"] for row in rows),
        "alternative_payment_price_in_its_family": x_price,
        "common_detached_pairs": ((5, 6), (11, 12)),
        "triple_meets_four": xd,
        "triple_meets_six": zd,
        "probability_difference": difference,
    }


if __name__ == "__main__":
    args = ArgumentParser(description=__doc__)
    args.add_argument("--pilot", action="store_true")
    print(json.dumps(run(args.parse_args().pilot), indent=2, default=str))
