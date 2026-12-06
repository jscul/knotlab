"""Recheck payer orbits using the existing law and all roster automorphisms."""

import argparse
from collections import defaultdict
from itertools import combinations, permutations, product
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
OLD = HERE.parents[1] / "WEAVE-MEMORY-20261206-001" / "nine_labels"
sys.path.insert(0, str(OLD))
from replay import Roster, head_table


A, B, C, D, F = (0, 0), (1, 0), (1, 1), (0, 1), (2, 1)
SEED = frozenset((A, B, C))


def split_square(x, y):
    a, b, c, d = (x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1)
    return frozenset((a, b, c)), frozenset((a, c, d))


def other_knot(pair_owners, row):
    return next((other for other in pair_owners if other != row), None)


def automorphisms(rows):
    """Try every image of the seed, then propagate forced shared-pair matches."""
    names = set.union(*(set(row) for row in rows))
    owners = defaultdict(set)
    for row in rows:
        for pair in combinations(row, 2):
            owners[frozenset(pair)].add(row)
    assert all(len(value) in (1, 2) for value in owners.values())
    result = []
    for target in rows:
        for order in permutations(target):
            mapping = dict(zip((A, B, C), order, strict=True))
            inverse = {out: inp for inp, out in mapping.items()}
            seen = {SEED}
            pending = [SEED]
            for row in pending:
                image = frozenset(mapping[v] for v in row)
                if image not in rows:
                    break
                conflict = False
                for p, q in combinations(row, 2):
                    peer = other_knot(owners[frozenset((p, q))], row)
                    other = other_knot(owners[frozenset((mapping[p], mapping[q]))], image)
                    if (peer is None) != (other is None):
                        conflict = True
                        break
                    if peer is None:
                        continue
                    v, = peer - {p, q}
                    w, = other - {mapping[p], mapping[q]}
                    if mapping.get(v, w) != w or inverse.get(w, v) != v:
                        conflict = True
                        break
                    mapping[v] = w
                    inverse[w] = v
                    if peer not in seen:
                        seen.add(peer)
                        pending.append(peer)
                if conflict:
                    break
            else:
                assert seen == rows and set(mapping) == set(inverse) == names
                assert {frozenset(mapping[v] for v in row) for row in rows} == rows
                result.append(mapping)
    return result


def image(mapping, objects):
    return frozenset(mapping[name] for name in objects)


def check(rows, expected, name, table):
    names = {v for row in rows for v in row}
    labels = {v: (v[0] % 3, v[1] % 3) for v in names}
    actual, _, _ = Roster(labels, rows).offers(table)
    assert len(actual) == 1 and actual[0].payer == expected and actual[0].fresh_label is not None
    group = automorphisms(rows)
    marked = [m for m in group if image(m, SEED) == SEED]
    for mapping in group:
        transported = {mapping[v]: label for v, label in labels.items()}
        menus, _, _ = Roster(transported, rows).offers(table)
        assert len(menus) == 1 and menus[0] == actual[0].renamed(mapping)
    return {
        "case": name,
        "written_knots": len(rows),
        "distinctions": len(names),
        "automorphisms": len(group),
        "seed_preserving_automorphisms": len(marked),
        "compatible_unmarked_payers": sorted(sorted(pair) for pair in
                                            {image(m, expected) for m in group}),
        "compatible_seed_marked_payers": sorted(sorted(pair) for pair in
                                                 {image(m, expected) for m in marked}),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rings", type=int, nargs="*", default=[1, 2, 3, 4])
    args = parser.parse_args()
    table = head_table()
    small = {SEED, frozenset((A, C, D)), frozenset((B, C, F))}
    result = [check(small, frozenset((B, F)), "first_post_bootstrap", table)]
    assert len(result[0]["compatible_seed_marked_payers"]) == 2
    for r in args.rings:
        if r < 1:
            parser.error("use positive ring numbers")
        rows = {row for x, y in product(range(-r, r + 1), repeat=2)
                for row in split_square(x, y)}
        expected = frozenset(((r + 1, -r), (r + 1, 1 - r)))
        record = check(rows, expected, f"completed_ring_{r}", table)
        assert (record["automorphisms"], record["seed_preserving_automorphisms"]) == (4, 2)
        assert len(record["compatible_unmarked_payers"]) == 4
        assert len(record["compatible_seed_marked_payers"]) == 2
        result.append(record)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
