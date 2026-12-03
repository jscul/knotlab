"""Read the strictness, shared-pair pieces and gate of the rebuilt stages.

The stage construction is from this referee directory. The readings here
reuse neither the study's checkers nor either of the permitted gate readers.
"""

import argparse
import json
import resource
from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path
from time import perf_counter

from pysat.solvers import Solver

from construction import build


HERE = Path(__file__).resolve().parent
PRODUCTS = ("sub3", "paper3", "B4", "B4alt")
SEMANTIC_FIELDS = (
    "height",
    "knots",
    "strict",
    "top bound",
    "knots needed",
    "crossings bound",
    "shared-pair components",
    "gate",
)
PILOT_DELETIONS = 48
PILOT_CROSSINGS_PER_LEVEL = 24
PILOT_GATE_QUERIES = 192


def add_not_all_equal(clauses, variables, guard=()):
    clauses.append([*guard, *variables])
    clauses.append([*guard, *[-variable for variable in variables]])


def add_majority(clauses, inputs, output):
    for values in product((0, 1), repeat=3):
        majority = sum(values) >= 2
        exclude_inputs = [-variable if value else variable for variable, value in zip(inputs, values)]
        clauses.append([*exclude_inputs, output if majority else -output])


def strictness(knots, height, crossings, pilot):
    distinction_count = 3 ** (height + 1)
    readings = {height: list(range(1, distinction_count + 1))}
    clauses = []
    next_variable = distinction_count + 1
    for level in range(height - 1, -1, -1):
        previous = readings[level + 1]
        readings[level] = []
        for start in range(0, len(previous), 3):
            add_majority(clauses, previous[start : start + 3], next_variable)
            readings[level].append(next_variable)
            next_variable += 1

    active = list(range(next_variable, next_variable + len(knots)))
    for knot, selector in zip(knots, active):
        add_not_all_equal(clauses, [x + 1 for x in knot], guard=(-selector,))

    top_zeros = [-reading for reading in readings[0]]
    deleted_count = 0
    needed = None
    bound_crossings = {}
    crossings_checked = {}
    with Solver(name="m22", bootstrap_with=clauses) as solver:
        # Complementing all distinctions and readings preserves every clause
        # relation, including with any fixed selector settings.
        top_bound = not solver.solve(assumptions=active + top_zeros)
        if top_bound:
            deleted_count = min(len(knots), PILOT_DELETIONS) if pilot else len(knots)
            needed = 0
            for i in range(deleted_count):
                active[i] = -active[i]
                needed += solver.solve(assumptions=active + top_zeros)
                active[i] = -active[i]

        crossings_start = perf_counter()
        for level, triples in sorted(crossings.items()):
            checked = triples[:PILOT_CROSSINGS_PER_LEVEL] if pilot else triples
            failures = 0
            for triple in checked:
                zeros = [-readings[level][x] for x in triple]
                failures += solver.solve(assumptions=active + zeros)
            bound_crossings[str(level)] = f"{len(checked) - failures}/{len(triples)}"
            crossings_checked[str(level)] = len(checked)
        crossings_seconds = perf_counter() - crossings_start

    strict = not pilot and top_bound and needed == len(knots) and all(
        bound_crossings[str(level)] == f"{len(triples)}/{len(triples)}"
        for level, triples in crossings.items()
    )
    return {
        "strict": strict if not pilot else None,
        "top bound": top_bound,
        "knots needed": needed,
        "crossings bound": bound_crossings,
        "deletions checked": deleted_count,
        "crossings checked": crossings_checked,
        "crossings seconds": round(crossings_seconds, 6),
    }


def shared_pair_pieces(knots):
    holders = defaultdict(list)
    for i, knot in enumerate(knots):
        for pair in combinations(knot, 2):
            holders[pair].append(i)

    unseen = set(range(len(knots)))
    sizes = []
    while unseen:
        waiting = [unseen.pop()]
        size = 0
        while waiting:
            knot = knots[waiting.pop()]
            size += 1
            for pair in combinations(knot, 2):
                for holder in holders.pop(pair, ()):
                    if holder in unseen:
                        unseen.remove(holder)
                        waiting.append(holder)
        sizes.append(size)
    return sorted(sizes, reverse=True)


def gate(knots, group_size, pilot):
    """Test the registered projections using the three groups.

    Fixing two entire groups oppositely satisfies every knot and leaves the
    third free. For any prescribed pair word, or triple word using at most two
    groups, fix two groups oppositely so that any repeated group remains free
    and any fixed used group matches its requested singleton. This also covers
    every nonuniform word on a triple using all three groups.

    Only uniform words on triples using all three groups need further work.
    For such a triple with an unheld pair, setting the remaining entire group
    to zero and setting just the specified pair to zero in its two groups
    realizes 000. Complementation realizes 111. A SAT check of 000 on each
    remaining unwritten triple therefore completes the gate.
    """
    clauses = []
    pair_ab = defaultdict(set)
    pair_ac = defaultdict(set)
    pair_bc = defaultdict(set)
    for a, b, c in knots:
        if (a // group_size, b // group_size, c // group_size) != (0, 1, 2):
            raise ValueError(f"Knot does not use the three groups in order: {(a, b, c)}")
        add_not_all_equal(clauses, [a + 1, b + 1, c + 1])
        pair_ab[a].add(b)
        pair_ac[a].add(c)
        pair_bc[b].add(c)

    written = set(knots)
    candidates = [
        (a, b, c)
        for a, middle in sorted(pair_ab.items())
        for b in sorted(middle)
        for c in sorted(pair_ac[a] & pair_bc[b])
        if (a, b, c) not in written
    ]
    checked = candidates[:PILOT_GATE_QUERIES] if pilot else candidates
    with Solver(name="m22", bootstrap_with=clauses) as solver:
        extra = [triple for triple in checked if not solver.solve(assumptions=[-x - 1 for x in triple])]

    return {
        "gate": not extra if len(checked) == len(candidates) else None,
        "gate eligible unwritten triples": len(candidates),
        "gate queries checked": len(checked),
        "gate extra knots": extra,
        "held distinctions": len({x for knot in knots for x in knot}),
    }


def read_stage(name, special, pilot):
    start = perf_counter()
    knots, height, crossings = build(name, special)
    pieces = shared_pair_pieces(knots)
    strict_start = perf_counter()
    binding = strictness(knots, height, crossings, pilot)
    gate_start = perf_counter()
    faithfulness = gate(knots, 3 ** height, pilot)
    elapsed = perf_counter()
    return {
        "stage": name,
        "special": sorted(crossings[2])[special] if name == "A" else None,
        "height": height,
        "knots": len(knots),
        **binding,
        "shared-pair components": len(pieces),
        "shared-pair piece sizes": pieces,
        **faithfulness,
        "strictness seconds": round(gate_start - strict_start, 6),
        "gate seconds": round(elapsed - gate_start, 6),
        "row seconds": round(elapsed - start, 6),
    }


def compare_with_raw(rows):
    raw_dir = HERE.parent / "out"
    lookup = {(row["stage"], tuple(row["special"] or ())): row for row in rows}
    if len(lookup) != len(rows):
        raise ValueError("Duplicate rebuilt stage")

    raw_rows = []
    for row in json.loads((raw_dir / "height3.json").read_text())["rows"]:
        special = tuple(row["special"] or ())
        name = "A" if special else "sub3"
        raw_rows.append(("height3.json", (name, special), row))
    for name in PRODUCTS:
        filename = f"run_{name}.json"
        row = json.loads((raw_dir / filename).read_text())
        raw_rows.append((filename, (row["stage"], ()), row))

    coverage = Counter((filename, key) for filename, key, _ in raw_rows)
    if any(count != 1 for count in coverage.values()) or {key for _, key, _ in raw_rows} != lookup.keys():
        raise ValueError("Raw and rebuilt stages differ in coverage")

    differences = []
    for filename, key, raw in raw_rows:
        reread = lookup[key]
        for field in SEMANTIC_FIELDS:
            if raw[field] != reread[field]:
                differences.append({
                    "source": filename,
                    "stage": key[0],
                    "special": key[1],
                    "field": field,
                    "raw": raw[field],
                    "reread": reread[field],
                })
    return {
        "rows compared": len(raw_rows),
        "fields compared": len(raw_rows) * len(SEMANTIC_FIELDS),
        "differences": differences,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true", help="time prefixes of one placement and the four products")
    args = parser.parse_args()
    start = perf_counter()
    _, _, substitution_crossings = build("sub3")
    special_count = len(substitution_crossings[2])
    if special_count != 48:
        raise ValueError(f"Expected 48 placements of the special knot, found {special_count}")
    cases = [("A", i) for i in range(1 if args.pilot else special_count)]
    cases.extend((name, None) for name in PRODUCTS)
    rows = [read_stage(name, special, args.pilot) for name, special in cases]

    result = {
        "pilot": args.pilot,
        "stages read": len(rows),
        "rows": rows,
        "seconds": round(perf_counter() - start, 6),
        "peak RSS KiB": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    }
    if args.pilot:
        print(json.dumps(result, indent=2))
    else:
        result["comparison"] = compare_with_raw(rows)
        (HERE / "stage_counts.json").write_text(json.dumps(result, indent=2) + "\n")
        print(json.dumps({key: value for key, value in result.items() if key != "rows"}, indent=2))


if __name__ == "__main__":
    main()
