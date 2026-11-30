"""Recount raw pair projections directly on small finite not-all-equal systems."""

import argparse
import json
from collections import Counter
from functools import cache
from itertools import combinations, product
from pathlib import Path


@cache
def truth_masks(width):
    states = range(1 << width)
    ones = [
        sum(1 << state for state in states if (state >> place) & 1)
        for place in range(width)
    ]
    return (1 << len(states)) - 1, ones


def nae_mask(full, ones, support, reversed_places=()):
    all_one = all_zero = full
    for place in support:
        literal = full ^ ones[place] if place in reversed_places else ones[place]
        all_one &= literal
        all_zero &= full ^ literal
    return full ^ (all_one | all_zero)


def pair_masks(full, ones, left, right):
    return tuple(
        (ones[left] if a else full ^ ones[left])
        & (ones[right] if b else full ^ ones[right])
        for a, b in product((0, 1), repeat=2)
    )


@cache
def all_pair_tests(width):
    full, ones = truth_masks(width)
    return [pair_masks(full, ones, left, right)
            for left, right in combinations(range(width), 2)]


def count_missing_pairs(allowed, tests):
    return sum(not all(allowed & pattern for pattern in patterns)
               for patterns in tests)


def recount(width, pilot):
    """Use every named distinction. Each support multiset is counted once."""
    full, ones = truth_masks(width)
    names = (1 << width) - 1
    laws = []
    for arity in range(3, width + 1):
        for support in combinations(range(width), arity):
            mask = sum(1 << place for place in support)
            laws.append((mask, nae_mask(full, ones, support)))
    tests = all_pair_tests(width)
    counts = Counter()

    def visit(start, occupied, twice, allowed):
        if occupied == names:
            counts["systems"] += 1
            counts["closed" if twice == names else "open"] += 1
            counts["pairs"] += len(tests)
            counts["allowed states summed"] += allowed.bit_count()
            counts["pairs missing a word"] += count_missing_pairs(allowed, tests)
        if (2 * width - occupied.bit_count() - twice.bit_count()) < 3:
            return
        for index in range(start, len(laws)):
            mask, satisfying = laws[index]
            if mask & twice:
                continue
            visit(index, occupied | mask, twice | (occupied & mask),
                  allowed & satisfying)

    for index, (mask, satisfying) in enumerate(laws):
        if pilot and index % 8:
            continue
        visit(index, mask, 0, satisfying)
    return {key: counts[key] for key in (
        "systems", "open", "closed", "pairs", "pairs missing a word",
        "allowed states summed",
    )}


def recount_starts(pilot):
    archived = Path(__file__).resolve().parents[2] / "FORBID-EDITS-20261126-001/starts.json"
    records = json.loads(archived.read_text())
    totals = {"open": Counter(), "closed": Counter()}
    for index, (size, meetings, loose_counts) in enumerate(records):
        if pilot and index % 8:
            continue
        by_holder = [[] for _ in range(size)]
        width = 0
        for a, b, multiplicity in meetings:
            assert a != b and multiplicity > 0
            shared = range(width, width + multiplicity)
            by_holder[a].extend(shared)
            by_holder[b].extend(shared)
            width += multiplicity
        for holder, loose_count in zip(by_holder, loose_counts, strict=True):
            holder.extend(range(width, width + loose_count))
            width += loose_count
        full, ones = truth_masks(width)
        allowed = full
        for support in by_holder:
            assert len(support) == len(set(support)) >= 3
            allowed &= nae_mask(full, ones, support)
        tests = all_pair_tests(width)
        counts = totals["open" if any(loose_counts) else "closed"]
        counts["starts"] += 1
        counts["pairs"] += len(tests)
        counts["pairs missing a word"] += count_missing_pairs(allowed, tests)
    return {key: dict(counts) for key, counts in totals.items()}


def inspect(supports, signed, pair):
    width = max(max(support) for support in supports) + 1
    full, ones = truth_masks(width)
    allowed = full
    for index, support in enumerate(supports):
        allowed &= nae_mask(full, ones, support, signed.get(index, ()))
    word_counts = [
        (allowed & pattern).bit_count()
        for pattern in pair_masks(full, ones, *pair)
    ]
    return {"knots": supports, "reversed occurrences": signed,
            "raw pair": pair, "counts in order 00 01 10 11": word_counts,
            "allowed states": allowed.bit_count()}


def controls():
    records = {}
    repeat = [(0, 1, 2), (0, 1, 2)]
    records["two knots sharing all three"] = inspect(repeat, {}, (0, 1))
    records["one occurrence reversed"] = inspect(repeat, {1: (2,)}, (0, 1))
    records["two-place law"] = inspect([(0, 1)], {}, (0, 1))
    six = [tuple((i + offset) % 7 for offset in (0, 1, 3)) for i in range(1, 7)]
    records["four distinctions with a third holder"] = inspect(six, {}, (0, 1))
    expected = ([1, 2, 2, 1], [0, 2, 2, 0], [0, 1, 1, 0], [5, 0, 0, 5])
    for record, counts in zip(records.values(), expected, strict=True):
        assert record["counts in order 00 01 10 11"] == counts
    raw = list(product((0, 1), repeat=3))
    readings = Counter((int(sum(word) >= 2), sum(word) % 2)
                       for word in raw if len(set(word)) == 2)
    assert readings == {(0, 1): 3, (1, 0): 3}
    records["two readings of the same three-place knot"] = {
        "readings": ["majority", "parity"],
        "counts in order 00 01 10 11": [readings[word] for word in product((0, 1), repeat=2)]
    }
    return records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    counts = {
        width: recount(width, args.pilot) for width in
        ((8,) if args.pilot else range(3, 9))
    }
    totals = sum((Counter(values) for values in counts.values()), Counter())
    assert not totals["pairs missing a word"]
    starts = recount_starts(args.pilot)
    assert not any(group["pairs missing a word"] for group in starts.values())
    print(json.dumps({
        "population": "All multisets of unsigned supports on each named set, "
                      "every name used at least once and at most twice, "
                      "with at least three distinct places per support. "
                      "Changing names can give another entry.",
        "pilot": args.pilot,
        "pilot rule": "At width eight, retain first-support indices divisible by eight "
                      "in increasing arity and lexicographic order. Retain census indices "
                      "divisible by eight.",
        "counts by number of distinctions": counts,
        "total": {key: totals[key] for key in next(iter(counts.values()))},
        "archived census starts": starts,
        "controls": controls(),
    }, indent=2))


if __name__ == "__main__":
    main()
