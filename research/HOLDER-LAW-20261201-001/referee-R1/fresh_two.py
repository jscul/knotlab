"""Look for a chronological substitution with all five crossing laws at the top."""

import argparse
import itertools
import json
import random
import time
from collections import Counter

from pysat.solvers import Solver


UPPER = ((0, 4, 8), (1, 4, 7), (2, 5, 8), (0, 5, 7), (0, 3, 6))
FOUR = ((0, 0, 0), (0, 1, 1), (1, 0, 1), (1, 1, 0))
FIVE = tuple(tuple(x % 3 for x in law) for law in UPPER)
PERMS = tuple(itertools.permutations(range(3)))


def make_supports(rng):
    family = []
    for k, upper in enumerate(UPPER):
        if k == 0:
            lower = FOUR
        else:
            part_order = rng.choice(PERMS)
            member_orders = [rng.choice(PERMS) for _ in upper]
            lower = [tuple(member_orders[g][t[part_order[g]]] for g in range(3))
                     for t in FIVE]
        family.extend(tuple(3 * u + p for u, p in zip(upper, l)) for l in lower)
    return family


def fresh_order(laws):
    masks = [sum(1 << x for x in law) for law in laws]
    seen = 0
    for m in masks[:4]:
        seen |= m
    for first in range(4, len(laws)):
        if (masks[first] & ~seen).bit_count() != 2:
            continue
        current = seen | masks[first]
        order = list(range(4)) + [first]
        while True:
            change = False
            for i in range(4, len(laws)):
                unseen = masks[i] & ~current
                if unseen.bit_count() == 1:
                    order.append(i)
                    current |= unseen
                    change = True
            if not change:
                break
        if current.bit_count() == 27:
            assert len(order) == len(laws)
            return order
    return None


def majority_clauses(inputs, output):
    for a, b in itertools.combinations(inputs, 2):
        yield [-a, -b, output]
        yield [a, b, -output]


def inspect(laws):
    clauses = []
    for i, law in enumerate(laws):
        switch = 40 + i
        places = [x + 1 for x in law]
        clauses += [[-switch, *places], [-switch, *(-x for x in places)]]
    for i in range(9):
        clauses += list(majority_clauses(range(3 * i + 1, 3 * i + 4), 28 + i))
    for i in range(3):
        clauses += list(majority_clauses(range(28 + 3 * i, 31 + 3 * i), 37 + i))
    switches = [40 + i for i in range(len(laws))]
    with Solver(bootstrap_with=clauses) as solver:
        assert not solver.solve(assumptions=switches + [-37, -38, -39])
        deleted = []
        for i in range(len(laws)):
            flags = switches.copy()
            flags[i] *= -1
            if not solver.solve(assumptions=flags + [-37, -38, -39]):
                return {"needed_prefix": i}
            state = solver.get_model()
            bits = [int(x > 0) for x in state[:27]]
            failed = [j for j, support in enumerate(laws) if len({bits[t] for t in support}) == 1]
            assert failed == [i]
            deleted.append(bits)
        result = []
        for w in itertools.product(range(2), repeat=9):
            literals = [(28 + i) * (2 * b - 1) for i, b in enumerate(w)]
            present = solver.solve(assumptions=switches + literals)
            expected = all(len({w[d] for d in law}) > 1 for law in UPPER)
            assert expected == present
            if present:
                result.append("".join(map(str, w)))
        return {"needed_prefix": len(laws), "deletion_witnesses": deleted,
                "nine_majority_words": result}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--count", type=int, required=True)
    args = parser.parse_args()
    start = time.monotonic()
    rng = random.Random(1201551)
    counts = Counter()
    witness = None
    for index in range(args.count):
        laws = make_supports(rng)
        order = fresh_order(laws)
        if not order:
            counts["no fresh order"] += 1
            continue
        ordered = [laws[i] for i in order]
        result = inspect(ordered)
        if result["needed_prefix"] < len(laws):
            counts["fresh order with a redundant law"] += 1
            continue
        counts["fresh order with every law needed"] += 1
        witness = {"draw": index, "laws": ordered, **result}
        break
    print(json.dumps({"sample_seed": 1201551, "limit": args.count, "examined": sum(counts.values()),
                      "outcomes": counts, "witness": witness,
                      "elapsed_seconds": round(time.monotonic() - start, 6)}, indent=2))


if __name__ == "__main__":
    main()
