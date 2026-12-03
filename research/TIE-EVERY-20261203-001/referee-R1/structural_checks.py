"""Check literal maps between the products and single-knot implication at height four."""

import argparse
import json
from collections import Counter
from itertools import permutations, product
from pathlib import Path
from time import perf_counter

from pysat.solvers import Solver

from construction import build, combine, named_parts, s2, seven


HERE = Path(__file__).resolve().parent


def all_maps():
    upper = s2()
    knots = set(build("B4")[0])
    part_names = named_parts("B4")
    alternate_parts = named_parts("B4alt")

    def rename(x):
        group = x // 81
        slot = x % 9
        return x - slot + 2 - slot if group < 2 and slot in (0, 2) else x

    def image(raw, map_member):
        return {tuple(map_member(x) for x in knot) for knot in raw}

    assert image(knots, rename) == set(build("B4alt")[0])
    assert all(image(part, rename) == set(alternate_parts[name]) for name, part in part_names.items())

    def exchange(x):
        group, index = divmod(x, 27)
        parent, last = divmod(index, 3)
        return 27 * group + 9 * last + parent

    assert image(build("sub3")[0], exchange) == set(build("paper3")[0])

    all_eight = set(product((6, 24), (100, 101), (208, 209)))
    assert all_eight <= knots
    six = sorted({x for t in all_eight for x in t})
    violations = Counter()
    for bits in product((0, 1), repeat=len(six)):
        bit = dict(zip(six, bits))
        violations[sum(bit[a] == bit[b] == bit[c] for a, b, c in all_eight)] += 1
    assert violations[1] == 0

    first, second = upper[:2]
    assert first[:2] == second[:2] and first[2] != second[2]
    equality_checks = {}
    for roots in ([first], [first, second]):
        expected = {combine(t, w, 2, 2) for t in roots for w in upper}

        def into_part(x):
            group = x // 81
            parent, suffix = divmod(x, 9)
            target = parent if any(t[group] == parent for t in roots) else first[group]
            return 9 * target + suffix

        assert image(knots, into_part) == expected
        assert all(into_part(x) == x for t in expected for x in t)
        equality_checks[len(roots)] = len(expected)

    def rotate(t):
        return tuple(9 * g + (x % 9 + 3) % 9 for g, x in enumerate(t))

    assert {rotate(t) for t in upper} == set(upper)
    raw = json.loads((HERE.parent / "out/height3.json").read_text())["rows"]
    readings = {tuple(row["special"]): row["knots needed"] for row in raw if row["special"]}
    classes = {min(t, rotate(t), rotate(rotate(t))) for t in upper}
    assert all(readings[t] == readings[rotate(t)] for t in upper)
    roles = list(permutations(range(3)))
    words = [tuple(x % 3 for x in t) for t in seven()]
    labels, fixed_roles = set(), set()
    for order in roles:
        for slot in product(roles, repeat=3):
            pattern = tuple(sorted(tuple(slot[g][w[order[g]]] for g in range(3)) for w in words))
            labels.add(pattern)
            if order == roles[0]:
                fixed_roles.add(pattern)
    def shift_image(pattern, shift):
        return tuple(sorted(tuple((x + shift) % 3 for x in w) for w in pattern))
    representatives = {min(shift_image(label, j) for j in range(3)) for label in labels}
    return {
        "original and relabelled knots matched": len(knots),
        "original and relabelled parts matched by name": len(part_names),
        "plain and top-down knots matched after exchanging the two words": len(build("sub3")[0]),
        "eight knots preventing single births with a gate after each birth": sorted(all_eight),
        "states by number broken among those eight": dict(sorted(violations.items())),
        "roots of fixed-depth example": [first, second],
        "knots fixed by each map (number of roots to knots fixed)": equality_checks,
        "rotation classes of placements": len(classes),
        "distinct numbers of needed knots": len(set(readings.values())),
        "number needed to number of placements": dict(sorted(Counter(readings.values()).items())),
        "seven-knot cover labels with group roles fixed": len(fixed_roles),
        "seven-knot cover labels including group permutations": len(labels),
        "labels up to common cyclic shifts in the three groups": len(representatives),
    }


def law_deletions(limit):
    knots, _, _ = build("B4")
    n = 243
    selectors = [n + 1 + i for i in range(len(knots))]
    clauses = []
    for k, select in zip(knots, selectors):
        variables = [x + 1 for x in k]
        clauses.extend([[-select, *variables], [-select, *(-v for v in variables)]])
    forced, witness_count = [], 0
    begin = perf_counter()
    with Solver(name="m22", bootstrap_with=clauses) as solver:
        for i, knot in enumerate(knots[:limit]):
            selectors[i] *= -1
            assumptions = selectors + [-(x + 1) for x in knot]
            if solver.solve(assumptions=assumptions):
                bits = [v > 0 for v in solver.get_model()[:n]]
                broken = [t for t in knots if bits[t[0]] == bits[t[1]] == bits[t[2]]]
                assert broken == [knot]
                witness_count += 1
            else:
                forced.append(knot)
            selectors[i] *= -1
    return {"knots tested": min(limit, len(knots)), "forced by the other knots": forced,
            "single violations checked against original laws": witness_count,
            "seconds": round(perf_counter() - begin, 4)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    pilot = law_deletions(24)
    result = {"deletion pilot": pilot, "estimated seconds for 2304": round(pilot["seconds"] * 96, 2)}
    if args.pilot:
        print(json.dumps(result))
    else:
        result.update(all_maps())
        result["all law deletions"] = law_deletions(2304)
        (HERE / "structural_counts.json").write_text(json.dumps(result, indent=2) + "\n")
        print(result["all law deletions"]["single violations checked against original laws"])
