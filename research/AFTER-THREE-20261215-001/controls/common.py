"""Exact mixed-group recursion for five free cross-services of one stock."""

import argparse
from collections import defaultdict
from fractions import Fraction
from itertools import combinations
import json
from math import comb


def run(turns, initial_groups=4, check_intact=False):
    # The descriptors follow real issuing groups. The history matters only for
    # the single surviving triple whose fourth single will be observed later.
    start = ((6, (), 0),) * initial_groups
    count = {start: 1}
    probability = {start: Fraction(1)}
    dimensions = []
    for j in range(1, turns + 1):
        next_count, next_probability = defaultdict(int), defaultdict(Fraction)
        for roster, many in count.items():
            size = sum(g for g, _, _ in roster)
            before = 6 * initial_groups + 4 * (j - 1)
            if size < 2:
                continue
            unit = Fraction(2, before * (size - 1))
            for i, k in combinations(range(len(roster)), 2):
                a, b = roster[i], roster[k]
                loss = (j,) if min(a[0], b[0]) == 3 else ()
                result = [g for q, g in enumerate(roster) if q not in (i, k)]
                result.extend((size - 1, earlier + loss, origin) for size, earlier, origin in (a, b) if size > 3)
                result.append((6, (), j if check_intact else 0))
                signature = tuple(sorted(result))
                multiplicity = a[0] * b[0]
                next_count[signature] += many * multiplicity
                next_probability[signature] += probability[roster] * unit * multiplicity
        count, probability = next_count, next_probability
        dimensions.append({"rank": j, "group_states": len(count), "name_tapes": sum(count.values()),
                           "probability_all_crosses_so_far": sum(probability.values())})

    target = {(3, 4, 5) + (6,) * (initial_groups + 1): "U", (3, 5, 5, 5) + (6,) * initial_groups: "V"}
    endpoint_count, endpoint_probability = defaultdict(int), defaultdict(Fraction)
    for roster, many in count.items():
        target_type = target.get(tuple(g for g, _, _ in roster))
        if target_type is None:
            continue
        if check_intact and (len(roster[0][1]) != 1 or (6, (), roster[0][1][0]) not in roster):
            continue
        rank_label = ",".join(map(str, roster[0][1])) or "none"
        key = f"{target_type}:{rank_label}"
        endpoint_count[key] += many
        endpoint_probability[key] += probability[roster]
    return {"stages": dimensions, "endpoint_tapes": dict(endpoint_count), "endpoint_probability": dict(endpoint_probability)}


def coefficients(intact):
    counts = [run(5, m, intact)["endpoint_tapes"] for m in range(8)]
    result = {}
    for key in ("U:4", "U:5", "V:4", "V:5"):
        values = [count.get(key, 0) for count in counts]
        coefficient = []
        for m, value in enumerate(values):
            coefficient.append(value - sum(coefficient[k] * comb(m, k) for k in range(m)))
        assert all(value == 0 for value in coefficient[6:])
        result[key] = coefficient[:6]
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--coefficients", action="store_true")
    args = parser.parse_args()
    output = run(2 if args.pilot else 5) if not args.coefficients else {
        "all": coefficients(False), "intact": coefficients(True), "m4_intact": run(5, 4, True)}
    print(json.dumps(output, default=str, separators=(",", ":")))
