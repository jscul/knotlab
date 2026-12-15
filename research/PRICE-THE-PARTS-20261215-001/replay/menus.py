"""Calculate both entrance parities directly from missing words."""

import argparse
import json
from collections import Counter
from fractions import Fraction
from itertools import combinations
from pathlib import Path


ISSUE = range(6)
MIXED = tuple(tuple(w for w in range(1, 63) if w.bit_count() % 2 == p) for p in (0, 1))


def paying_projection(names, words, pair):
    """Keep a survivor assignment precisely when both payer orientations work."""
    x, y = sorted(names.index(v) for v in pair)
    low = (1 << x) - 1
    middle = ((1 << y) - 1) ^ ((1 << (x + 1)) - 1)
    flags = {}
    for word in words:
        old = (word & low) | ((word & middle) >> 1) | ((word >> (y + 1)) << (y - 1))
        orientation = ((word >> x) & 1) | (((word >> y) & 1) << 1)
        flags[old] = flags.get(old, 0) | (1 << orientation)
    surviving = tuple(name for name in names if name not in pair)
    assert all(v & 6 == 0 or v & 9 == 0 for v in flags.values())
    projection = {old: int(v == 9) for old, v in flags.items() if v in (6, 9)}
    assert projection, pair
    return surviving, projection


def offered(names, words, pair):
    toggle = sum(1 << names.index(v) for v in pair)
    return any((w ^ toggle) in words for w in words)


def issue_at(rank):
    return tuple(6 * rank + j for j in ISSUE)


def pay(state, pair, rank):
    old, projection = paying_projection(*state, pair)
    return old + issue_at(rank), {w | (f << len(old)) for w, p in projection.items() for f in MIXED[p]}


def partition(names, pairs):
    unplaced = set(names)
    sizes = []
    while unplaced:
        first = min(unplaced)
        part = {first, *(v for v in unplaced if v != first and (first, v) in pairs)}
        assert all(pair in pairs for pair in combinations(sorted(part), 2))
        assert not any((min(v, w), max(v, w)) in pairs for v in part for w in unplaced - part)
        sizes.append(len(part))
        unplaced -= part
    return tuple(sorted(sizes))


def outcome(state, pair, rank):
    old, projection = paying_projection(*state, pair)
    fresh = issue_at(rank)
    present = {p for p in combinations(old, 2) if offered(old, projection, p)}
    lost = set(combinations(old, 2)) - present
    for x in old:
        bit = 1 << old.index(x)
        if any((w ^ bit) in projection for w in projection):
            present.update((x, y) for y in fresh)
    present.update(combinations(fresh, 2))
    return lost, partition(old + fresh, present)


def arm_cases(even, odd, third_limit):
    names = even[0]
    assert names == odd[0]
    arm_groups = (names[:2], names[2:8], names[8:])
    roles = {name: role for role, group in enumerate(arm_groups) for name in group}
    cases = {}
    for pair in tuple(combinations(names, 2))[:third_limit]:
        role = tuple(roles[v] for v in pair)
        lost_even, even_parts = outcome(even, pair, 3)
        lost_odd, odd_parts = outcome(odd, pair, 3)
        record = cases.setdefault(role, {"payments": 0, "watches": 0, "restored": 0, "parts_even": Counter(),
                                         "losses_at_odd": 0, "parts_odd": Counter()})
        record["payments"] += 1
        record["watches"] += len(lost_even)
        record["restored"] += len(lost_even - lost_odd)
        record["parts_even"][str(even_parts)] += 1
        record["losses_at_odd"] += len(lost_odd)
        record["parts_odd"][str(odd_parts)] += 1
    return {str(k): v for k, v in cases.items()}


def run(pilot):
    first = (0, 1)
    second_cases = {"old double": ((2, 3), 6), "new double": ((6, 7), 15), "cross": ((2, 6), 24)}
    firsts, starters = [], []
    for parity in (0, 1):
        start = tuple(ISSUE), set(MIXED[parity])
        firsts.append(outcome(start, first, 1)[1])
        starters.append(pay(start, first, 1))
    assert firsts == [(10,), (10,)]
    results = {}
    third_limit = 9 if pilot else 91
    for label, (second, multiplicity) in second_cases.items():
        assert all(outcome(stage, second, 2)[1] == (14,) for stage in starters)
        stages = tuple(pay(stage, second, 2) for stage in starters)
        pair_count, losses_even, losses_odd, fully_restored = 0, 0, 0, 0
        even_shapes, odd_shapes = Counter(), Counter()
        for third in tuple(combinations(stages[0][0], 2))[:third_limit]:
            lost_even, even_shape = outcome(stages[0], third, 3)
            lost_odd, odd_shape = outcome(stages[1], third, 3)
            pair_count += 1
            losses_even += bool(lost_even)
            losses_odd += bool(lost_odd)
            fully_restored += bool(lost_even) and not (lost_even & lost_odd)
            even_shapes[str(even_shape)] += 1
            odd_shapes[str(odd_shape)] += 1
        results[label] = {"second_draws": multiplicity, "third_pairs_tested": pair_count,
                          "loss_eligible_even": losses_even, "loss_eligible_odd": losses_odd,
                          "all_even_watches_restored_at_odd": fully_restored,
                          "after_even": even_shapes, "after_odd": odd_shapes}
        if label == "old double":
            arm = arm_cases(*stages, third_limit)
    if not pilot:
        exact = tuple(Fraction(sum(row["second_draws"] * row[f"loss_eligible_{p}"] for row in results.values()),
                               45 * 91) for p in ("even", "odd"))
        assert exact == (Fraction(128, 455), 0), exact
        assert all(r["all_even_watches_restored_at_odd"] == r["loss_eligible_even"] for r in results.values())
    else:
        exact = None
    return {"pilot": pilot, "levels_one_two": ((10,), (14,)), "third_draw": results,
            "third_exact_even_odd": exact, "armed_fourteen_roles_0T_1A_2B": arm}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.write_text(json.dumps(run(args.pilot), default=str, indent=2) + "\n")


if __name__ == "__main__":
    main()
