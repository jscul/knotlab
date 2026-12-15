"""Check the two-seed controls on individual living words and names."""

import argparse
from collections import Counter
from fractions import Fraction
from itertools import combinations
import json
from pathlib import Path
import sys
from time import perf_counter


prior_audit = Path(__file__).resolve().parents[2] / "BEYOND-EIGHT-20261215-001" / "audit"
sys.path.insert(0, str(prior_audit))
from limits_check import projected


ODD_OR_CONSTANT = 8, (2, 4, 6)
UNUSUAL = 8, (0, 2, 6, 8)


def origin(name):
    return int(name > 8) + int(name > 14)


def distribution(pairs):
    counts = Counter(name for pair in pairs for name in pair)
    if not pairs:
        return {"stop": Fraction(1)}
    result = Counter()
    for a, b in pairs:
        step = tuple(sorted((origin(a), origin(b))))
        result[step] += (Fraction(1, counts[a]) + Fraction(1, counts[b])) / len(counts)
    assert sum(result.values()) == 1
    return dict(result)


def eligible(names, missing):
    # The common continuing rule has both full two-input sections.
    # Thus a double reversal has a witness iff the pair can make a legal join.
    pairs = []
    for (i, a), (j, b) in combinations(enumerate(names), 2):
        mask = (1 << i) | (1 << j)
        if any(w ^ mask in missing for w in missing):
            pairs.append((a, b))
    return pairs


def check(seed, pilot=False):
    first = [((1, 2), *ODD_OR_CONSTANT)]
    names, missing = projected(seed, first)
    second = distribution(eligible(names, missing))
    assert second == {(0, 0): Fraction(15, 66), (0, 1): Fraction(36, 66),
                      (1, 1): Fraction(15, 66)}
    if pilot:
        return
    tapes = {}
    for mark in [(3, 4), (3, 9), (9, 10)]:
        step = tuple(map(origin, mark))
        live, missing = projected(seed, first + [(mark, *ODD_OR_CONSTANT)])
        pairs = eligible(live, missing)
        want = list(combinations(live, 2))
        if seed == UNUSUAL and step == (0, 0):
            want = [(a, b) for a, b in want if a > 8 and origin(a) == origin(b)]
        if seed == UNUSUAL and step == (0, 1):
            want = [(a, b) for a, b in want if a > 8]
        assert pairs == want
        third = distribution(pairs)
        for move, mass in third.items():
            tapes[((0, 0), step, move)] = second[step] * mass
        print(seed[1], step, len(missing), len(pairs), third)
    assert sum(tapes.values()) == 1
    event = tapes[((0, 0), (0, 0), (2, 2))]
    assert event == (Fraction(5, 44) if seed == UNUSUAL else Fraction(5, 176))
    return tapes


def read_distribution(items):
    return {tuple(tuple(step) if isinstance(step, list) else step for step in row["tape"]):
            Fraction(row["probability"]) for row in items}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--receipt", type=Path)
    opts = parser.parse_args()
    started = perf_counter()
    controls = {}
    for seed in ([UNUSUAL] if opts.pilot else [UNUSUAL, ODD_OR_CONSTANT]):
        controls[seed[1]] = check(seed, opts.pilot)
    if opts.receipt:
        data = json.loads(opts.receipt.read_text())
        for row in data["two_seeds"]:
            assert controls[tuple(row["missing_weights"])] == read_distribution(row["distribution"])
        assert read_distribution(data["short_lived"]["distribution"]) == {
            ((0, 0), "stop"): Fraction(30, 66),
            ((0, 0), (1, 1), "stop"): Fraction(36, 66),
        }
        print("Matched all", *(len(table) for table in controls.values()),
              "two-seed tapes and both stopping tapes")
    print("seconds", round(perf_counter() - started, 4))
