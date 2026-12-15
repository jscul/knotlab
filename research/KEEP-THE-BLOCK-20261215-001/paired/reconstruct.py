"""Check the minimum-word rule by enumerating even partitions at 8 and 12 names."""

from argparse import ArgumentParser
from itertools import combinations, product
import json
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "FIRST-USE-20261215-001/audit"))
from paired import Diagram, SEED, conjunction, either, parity, pay


def partitions(names, remaining_groups):
    if remaining_groups == 1:
        yield (names,)
        return
    least, *rest = names
    largest = len(names) - 2 * (remaining_groups - 1)
    for size in range(2, largest + 1, 2):
        for selected in combinations(rest, size - 1):
            outside = tuple(name for name in rest if name not in selected)
            for completion in partitions(outside, remaining_groups - 1):
                yield ((least, *selected), *completion)


def reconstruct(d, actual, names):
    names = tuple(sorted(names))
    degree = len(names) // 4
    minima = {tuple(row) for row in combinations(names, degree)
              if not d.allows(actual, sum(1 << (name - 1) for name in row))}
    rebuilt, total, kept = 0, 0, 0
    for groups in partitions(names, degree):
        total += 1
        if all(tuple(sorted(row)) in minima for row in product(*groups)):
            kept += 1
            rebuilt = either(d, rebuilt, conjunction(d, [parity(d, group, 1) for group in groups]))
    assert rebuilt == d.negate(actual)
    return {"names": len(names), "minimum_words": len(minima), "even_partitions": total, "admitted": kept}


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    d = Diagram()
    start = (d.primitive(SEED), frozenset(SEED))
    rows = [reconstruct(d, *start)]
    if not args.pilot:
        next_state, status = pay(d, start, (1, 2), tuple(range(9, 15)))
        assert status == "paid"
        rows.append(reconstruct(d, *next_state))
    print(json.dumps(rows, indent=2))
