"""Check the earlier 39-law example where the actual top binds beyond the crossing test."""

from itertools import combinations, product
import json
from time import perf_counter

from pysat.solvers import Minisat22

from rates_audit import HERE, load, nae_clauses
from rates_reader import actual_state_readings, UPPER_ZERO, ALL_ZERO


def partitions(names):
    if not names:
        yield ()
        return
    for a, b in combinations(names[1:], 2):
        group = (names[0], a, b)
        remaining = tuple(x for x in names if x not in group)
        for tail in partitions(remaining):
            yield (group, *tail)


def main():
    start = perf_counter()
    source = HERE.parents[1] / "ONE-BLOCK-20261201-001/referee-R1/actual_control.json"
    known = load(source)["other_route"]
    knots = known["laws"]
    names = tuple(range(9))
    blocks = {i: tuple(range(3 * i, 3 * i + 3)) for i in names}
    masks = {i: sum(1 << x for x in block) for i, block in blocks.items()}
    offset = max(knot[-1] for knot in knots) + 1
    clauses = nae_clauses(knots)
    for i, block in blocks.items():
        v = offset + i + 1
        for a, b in combinations([x + 1 for x in block], 2):
            clauses += [[-v, a, b], [v, -a, -b]]
    image = set()
    with Minisat22(bootstrap_with=clauses) as sat:
        for word in product((0, 1), repeat=9):
            if sat.solve(assumptions=[offset + i + 1 if word[i] else -(offset + i + 1) for i in names]):
                image.add(word)
    nae_words = set(product((0, 1), repeat=3)) - {(0, 0, 0), (1, 1, 1)}
    bound = {r for r in combinations(names, 3) if {tuple(w[i] for i in r) for w in image} == nae_words}
    assert sorted(bound) == [tuple(r) for r in known["middle_NAE_triples"]]
    assert len(image) == len(known["middle_words"])
    groups = list(partitions(names))
    raw_groups = {tuple(tuple(masks[i] for i in group) for group in grouping) for grouping in groups}
    actual = actual_state_readings(knots, raw_groups)
    hits = actual["groupings with exactly the six unequal actual top words"]
    available = 0
    for grouping in groups:
        raw_zero = ALL_ZERO
        for (a, x), (b, y), (c, z) in product(*(enumerate(g) for g in grouping)):
            if tuple(sorted((x, y, z))) in bound:
                raw_zero &= UPPER_ZERO[(a, b, c)]
        available += not raw_zero
    assert {"groupings": len(groups), "actual_six": len(hits), "free_crossing_six": available} == known["counts"]
    result = {"groupings": len(groups), "actual six words": len(hits), "free crossing six words": available,
              "raw lower words": len(image), "bound lower triples": sorted(bound), "actual hits": hits,
              "seconds": perf_counter() - start}
    (HERE / "rates_reader_control.json").write_text(json.dumps(result, indent=2) + "\n")
    print(result["groupings"], result["actual six words"], result["free crossing six words"], flush=True)


if __name__ == "__main__":
    main()
