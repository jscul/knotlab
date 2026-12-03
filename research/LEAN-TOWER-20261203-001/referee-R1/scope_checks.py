"""Distinguishing examples for the statement audit, and comparisons to archived data."""

import argparse
from collections import Counter, defaultdict
from itertools import combinations, permutations, product
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
SLOTS = range(3)
PAIRS = tuple(product(SLOTS, repeat=2))
STOCK = tuple((i, j) for i, j in PAIRS if (j - i) % 3 < 2)


def majority(bits):
    return int(sum(bits) >= 2)


def compatible(state, laws):
    return all(len({state[i] for i in law}) > 1 for law in laws)


def connect_in_order(order, shared):
    return all(any(len(set(law) & set(older)) >= shared for older in order[:k])
               for k, law in enumerate(order) if k)


def check_states(pilot):
    ambiguous = []
    for missing in (range(1) if pilot else SLOTS):
        laws = [(i, 3+i, 6+j) for i, j in PAIRS if j != missing]
        held = sorted(set().union(*map(set, laws)))
        tops = defaultdict(set)
        for state in product(range(2), repeat=9):
            if compatible(state, laws):
                top = tuple(majority(state[k:k+3]) for k in (0, 3, 6))
                tops[tuple(state[i] for i in held)].add(top)
        counts = (len(tops), sum(len(words) > 1 for words in tops.values()))
        assert counts == (70, 16)
        ambiguous.append(counts)
    print("Held assignments, and those giving two tops:", ambiguous)

    # An allowed height-two state distinguishes the two orders of reading.
    # Opposite constants for B and C make every A assignment admissible.
    a = ((1, 1, 0), (1, 0, 1), (0, 0, 0))
    assert majority(map(majority, a)) == 1
    assert majority(map(majority, zip(*a))) == 0

    laws = [(i, 3+i, 6+j) for i, j in STOCK]
    founders = Counter(order[0] for order in permutations(laws) if connect_in_order(order, 1))
    assert sorted(founders.values()) == [16]*6
    assert not any(connect_in_order(order, 2) for order in permutations(laws))
    print("Complete legal orders of the stock-take pattern:", sum(founders.values()), "of 720")

    # In this larger pattern every B,C pair identifies its law. Test the
    # extra hypothesis in the earlier argument using all nine held inputs.
    counterexample = ((0,3,6), (1,3,7), (1,4,6), (0,4,7), (2,3,8), (2,5,8))
    assert len({t[1:] for t in counterexample}) == len(counterexample)
    assert connect_in_order(counterexample, 1)
    allowed = [s for s in product(range(2), repeat=9) if compatible(s, counterexample)]
    assert len(allowed) == 90
    assert len({tuple(majority(s[i:i+3]) for i in (0, 3, 6)) for s in allowed}) == 6
    assert all(len({(s[i], s[j]) for s in allowed}) == 4 for i, j in combinations(range(9), 2))
    extra = [t for t in combinations(range(9), 3) if t not in counterexample
             and len({tuple(s[i] for i in t) for s in allowed}) < 8]
    assert len(extra) == 4
    print("Extra constrained triples in the unique-pair control:", extra)

    totals = []
    for h in range(1, 2 if pilot else 5):
        laws = {tuple(zip(*choices)) for choices in product(STOCK, repeat=h)}
        parts = Counter(p for p, _ in laws)
        assert len(laws) == 6**h and len(parts) == 3**h
        assert set(parts.values()) == {2**h}
        totals.append((len(laws), len(parts), 2**h))
    print("Stock-take law count, founder parts, laws per part:", totals)


def check_archives(pilot):
    covers = json.loads((RESEARCH / "FIVE-LAYER-20261201-001/out/covers.json").read_text())["sets"]
    # The archive enumerates (a,b,c) in alphabetical slot order.
    fixed = sum(1 << (9*i + 3*i + j) for i, j in PAIRS)
    found = {mask for mask in (covers[:1000] if pilot else covers) if mask & ~fixed == 0}
    expected = {
        sum(1 << (12*i + j) for i, j in PAIRS if j != omission[i]): len(set(omission))
        for omission in product(SLOTS, repeat=3)
    }
    assert found <= expected.keys()
    if not pilot:
        assert len(covers) == 37800 and found == expected.keys()
        print("Matching covers in prior catalogue by distinct omissions:", dict(Counter(expected.values())))

    original = json.loads((HERE.parent / "out/count_check.json").read_text())
    referee = json.loads((HERE / "recount.json").read_text())
    expected_rows = [
        (r["choices per slot"], r["binds its top"], r["every law needed"], r["patterns"])
        for r in original["rows"]
    ]
    rows = [
        (r["choices per slot"], r["binds its top"], r["every deletion allows 000"], r["patterns"])
        for r in referee["rows"]
    ]
    assert sorted(rows) == sorted(expected_rows) and len(rows) == 10
    assert len(referee["pattern_records"]) == len({r["row_masks"] for r in referee["pattern_records"]}) == 343
    print("The ten archived census rows agree under the literal deletion test.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    check_states(args.pilot)
    check_archives(args.pilot)
