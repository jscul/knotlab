"""Certify specified birth orders under the bound and enumerate two group-state identities.

Run with the repository Python and -B, one thread. Use --pilot before the full run.
Knot triples and their positions use the saved zero-based numbering.
"""
import argparse
import itertools
import json
import time
from collections import defaultdict
from math import prod
from pathlib import Path
from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out"
CASES = ["h3_plain_F5_k0_7.json", "h3_least27_k0_10.json", "h3_plain_C7_k0_9.json"]


def units_of(crossings):
    pool = set(crossings)
    result = []
    while pool:
        pending = [min(pool)]
        pool.remove(pending[0])
        unit = set(pending)
        while pending:
            knot = pending.pop()
            joined = {other for other in pool if len(set(knot).intersection(other)) == 2}
            unit.update(joined)
            pool.difference_update(joined)
            pending.extend(joined)
        result.append(sorted(unit))
    return result


def clauses_for_knot(triple, selector=None):
    prefix = [] if selector is None else [-selector]
    return [prefix + [d + 1 for d in triple], prefix + [-d - 1 for d in triple]]


def extra_forced_triples(knots, size):
    """Group constants cover mixed words across three groups. Freely vary one group
    with the other two opposite to realise every word using at most two groups.
    Complementation leaves only 000 to query on each unwritten cross-group triple.
    """
    clauses = [c for t in knots for c in clauses_for_knot(t)]
    groups = [range(g * size, (g + 1) * size) for g in range(3)]
    listed = set(knots)
    assert listed <= set(itertools.product(*groups))
    with Solver(bootstrap_with=clauses) as solver:
        return [t for t in itertools.product(*groups) if t not in listed
                and not solver.solve(assumptions=[-d - 1 for d in t])]


def certify(path):
    source = json.loads(path.read_text())["layers"]
    first, upper = ([tuple(t) for t in source[str(j)]] for j in (1, 2))
    units = units_of(upper)
    ordered = [sorted(tuple(3 * d + off % 3 for d, off in zip(t, offsets))
                      for t in unit for offsets in first) for unit in units]
    knots = list(itertools.chain.from_iterable(ordered))
    assert len(knots) == len(set(knots)) == len(upper) * len(first)
    # A non-written triple has either unwritten upper blocks or unwritten local
    # offsets. In the former case use constant blocks, in the latter repeat the
    # same offset assignment in each block of its group.
    assert not extra_forced_triples(upper, 9)
    assert not extra_forced_triples(first, 3)
    stages = [list(range(1, 82))]
    clauses = []
    next_id = 82
    for _ in range(3):
        children = stages[-1]
        parents = list(range(next_id, next_id + len(children) // 3))
        next_id += len(parents)
        for i, parent in enumerate(parents):
            block = children[3*i:3*i + 3]
            for values in itertools.product((False, True), repeat=3):
                wrong = [(-var if bit else var) for var, bit in zip(block, values)]
                clauses.append(wrong + [parent if sum(values) >= 2 else -parent])
        stages.append(parents)
    switches = list(range(next_id, next_id + len(knots)))
    for k, switch in zip(knots, switches):
        clauses.extend(clauses_for_knot(k, switch))

    stops = []
    with Solver(bootstrap_with=clauses) as solver:
        top = stages[-1]
        assert not solver.solve(assumptions=switches + top)
        # Complement symmetry lets one use the all-true orientation of top equality.
        needed = sum(solver.solve(assumptions=switches[:i] + switches[i+1:] + top)
                     for i in range(len(knots)))
        assert needed == len(knots)
        end = 0
        for unit, births in zip(units, ordered):
            end += len(births)
            for knot in births:
                assert tuple(d // 3 for d in knot) in unit  # unit pool and k=0
            def unbound(size):
                return [t for t in unit if solver.solve(assumptions=switches[:size]
                                                        + [stages[1][d] for d in t])]
            before, after = unbound(end - 1), unbound(end)
            assert before and not after
            stops.append({"last_birth": end, "last_knot": births[-1],
                          "unit_size": len(unit), "still_unbound_one_birth_before": before})
    # All subsets pass the gate. Relaxation preserves every word realised in the
    # full stage. A removed written knot cannot be implied by a subset, since
    # deleting it alone frees the top. Every prefix is therefore legal.
    return {"source": path.name, "first_pattern": first, "knots": len(knots),
            "top_needed": needed, "birth_order": knots, "unit_stops": stops,
            "retries_used": 0, "knots_thinning_can_delete": 0}


def state_identity(layer, side):
    pairs = defaultdict(set)
    for a, b, c in layer:
        pairs[(a, b)].add(c - 2 * side)
    assert len(pairs) == len({a for a, _ in pairs}) == len({b for _, b in pairs}) == side
    # Fix the third group's bits. Each first/second pair can be opposite in two
    # ways. A third choice exists when all its third-group companions agree.
    return sum(prod(2 + (len({(bits >> c) & 1 for c in cs}) == 1)
                    for cs in pairs.values()) for bits in range(1 << side))


def main(pilot):
    start = time.perf_counter()
    cases = CASES[:1] if pilot else CASES
    result = {"routes": [certify(OUT / name) for name in cases]}
    result["upper_state_identity"] = {}
    for pattern, seed in (("P6", 1), ("S6", 5)):
        layers = json.loads((OUT / f"h3_plain_{pattern}_k0_{seed}.json").read_text())["layers"]
        result["upper_state_identity"][pattern] = {level: state_identity(layers[level], side)
                                                  for level, side in (("1", 3), ("2", 9))}
    result["seconds"] = round(time.perf_counter() - start, 3)
    if not pilot:
        (HERE / "reachability.json").write_text(json.dumps(result, separators=(",", ":")) + "\n")
    print([(r["knots"], len(r["unit_stops"])) for r in result["routes"]],
          result["upper_state_identity"], result["seconds"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    main(parser.parse_args().pilot)
