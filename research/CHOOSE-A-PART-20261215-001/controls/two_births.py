"""Exact anonymous fresh-issue comparison for the two 24-name parts."""

from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction
from itertools import combinations_with_replacement
import json
from math import comb, prod
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "KEEP-THE-BLOCK-20261215-001/paired"))
from physical import Tape, raw
from paired import compact, issue_groups, literal_parts, pay


def compare_common(tape, left, right):
    schedules = {"A": tuple(zip(left[:3], right[:3])),
                 "B": ((left[0], right[0]), (left[1], None), (right[1], None))}
    results = {}
    names0 = set(left + right)
    rank0 = len(tape.rows)
    original_outside = tape.d.exists(tape.d.negate(tape.state[0]), names0)
    for label, schedule in schedules.items():
        diagram, stored = compact(tape.d, {"whole": tape.state, "outside": (original_outside, tape.state[1] - names0)})
        state, outside = stored["whole"], stored["outside"]
        names = set(names0)
        prior_issue = None
        cost = []
        paid_named = []
        for j, (a, b) in enumerate(schedule):
            pair = (a, prior_issue[0] if b is None else b)
            size = len(names)
            assert frozenset(names) in literal_parts(diagram, state)
            issue = tuple(range(9 + 6 * (j + rank0), 15 + 6 * (j + rank0)))
            cost.append(Fraction(2, len(state[1]) * (size - 1)))
            state, status = pay(diagram, state, pair, issue)
            assert status == "paid"
            paid_named.append(pair)
            names = (names - set(pair)) | set(issue)
            prior_issue = issue
        assert frozenset(names) in literal_parts(diagram, state)
        missing = diagram.negate(state[0])
        assert diagram.exists(missing, names) == outside[0]
        assert len(names) == 24
        roster = len(state[1])
        fresh = tuple(range(9 + 6 * (3 + rank0), 15 + 6 * (3 + rank0)))
        counts = first_issue_sizes(diagram, state, names, fresh)
        share = sum(Fraction(count, comb(24, 2) * (size - 1)) for size, count in counts.items())
        results[label] = {"chosen_pairs": paid_named, "whole_tape_price": prod(cost),
                          "part_sizes": sorted(map(len, literal_parts(diagram, state))),
                          "target_first_issue_size_counts": dict(sorted(counts.items())),
                          "first_issue_odds_factor": share, "target_conditional_double_price": 30 * share / (roster + 4)}
    a, b = results["A"], results["B"]
    assert a["whole_tape_price"] == b["whole_tape_price"]
    assert a["part_sizes"] == b["part_sizes"]
    assert b["target_first_issue_size_counts"] == {28: 276}
    assert a["target_first_issue_size_counts"] == {6: 6, 24: 9, 26: 108, 28: 153}
    gap = a["target_conditional_double_price"] - b["target_conditional_double_price"]
    return {"prefix_rank": rank0, "opening_rank": rank0 + 3, "N": roster, "two_openings": results,
            "conditional_on_target_first_price_gap": gap, "actual_whole_first_price_gap": 24 * gap / roster}


def first_issue_sizes(diagram, state, names, fresh):
    groups = issue_groups(names)
    counts = Counter()
    for i, j in combinations_with_replacement(range(len(groups)), 2):
        left, right = groups[i], groups[j]
        if i == j:
            if len(left) == 1:
                continue
            paid = left[:2]
            multiplicity = comb(len(left), 2)
        else:
            paid = left[0], right[0]
            multiplicity = len(left) * len(right)
        child, status = pay(diagram, state, paid, fresh)
        assert status == "paid"
        local = (names - set(paid)) | set(fresh)
        size = 1 + sum(diagram.meet(child[0], (fresh[0], name)) for name in local - {fresh[0]})
        counts[size] += multiplicity
    assert sum(counts.values()) == comb(len(names), 2)
    return counts


def seed_compare():
    tape = Tape()
    issue = tape.spend(1, 2)
    return compare_common(tape, tuple(range(3, 9)), issue)


def privately_prepared():
    tape = Tape()
    for pair in ((1, 2), (3, 9), (4, 10), (5, 11), (6, 12), (7, 8)):
        even = tape.spend(*pair)
    tape.confirm(even, raw(tape.d, even, (even,), 0))
    u = tape.spend(*even[:2])
    first = tape.spend(even[2], u[0])
    second = tape.spend(even[3], u[1])
    x = tape.spend(*u[2:4])
    y = tape.spend(*u[4:6])
    tape.spend(x[0], y[0])
    names = first + second
    tape.confirm(names, raw(tape.d, names, (first, second), 1))
    return compare_common(tape, first, second)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    result = {"seed_controls": seed_compare()}
    if not args.pilot:
        result["same_private_exterior"] = privately_prepared()
    print(json.dumps(result, indent=2, default=str))
