"""Independently read the written substitution and its comparison layers."""

import argparse
import itertools
import json
import re
import resource
import time
from pathlib import Path

from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
RESEARCH = STUDY.parent
CHECK_ABOVE = RESEARCH / "CHECK-ABOVE-20261203-001"
PAIR_GROW = RESEARCH / "PAIR-GROW-20261203-001"
ONE_HELD = RESEARCH / "ONE-HELD-20261202-001"
PATTERNS = {
    "P6": ((0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 3, 7), (1, 4, 8), (2, 5, 6)),
    "S6": ((0, 3, 6), (0, 3, 7), (1, 4, 6), (1, 4, 7), (2, 5, 6), (2, 5, 8)),
    "F5": ((0, 3, 6), (0, 4, 7), (0, 5, 8), (1, 3, 7), (2, 4, 6)),
    "C7": ((0, 3, 6), (0, 3, 7), (0, 4, 6), (1, 4, 7), (2, 4, 8), (2, 5, 7), (2, 5, 8)),
}


def read_json(path):
    return json.loads(path.read_text())


def knots(rows):
    return tuple(sorted(tuple(triple) for triple in rows))


def substitute(upper, cover):
    suffixes = [tuple(v % 3 for v in triple) for triple in cover]
    return knots(tuple(3 * u + s for u, s in zip(parent, suffix))
                 for parent in upper for suffix in suffixes)


def supplied_layers():
    cases = {f"plain:{name}": (knots(base), substitute(base, base))
             for name, base in PATTERNS.items()}
    supplied = read_json(CHECK_ABOVE / "out/k2_supplied.json")["rows"]
    p6, p6_squared = cases["plain:P6"]
    assert knots(supplied[0]["thinned list"]) == p6_squared
    cases["least27"] = p6, knots(supplied[2]["thinned list"])
    cases["held48"] = p6, knots(supplied[1]["thinned list"])
    cases["plainplus:P6"] = p6, knots((*p6_squared, (0, 10, 24)))
    for path in (STUDY / "out").glob("h3_*.json"):
        run = read_json(path)
        source = run["argv"][0]
        assert tuple(knots(run["layers"][key]) for key in ("1", "2")) == cases[source]

    prior = read_json(PAIR_GROW / "out/subst.json")
    grown = {}
    for row in prior:
        name = row["layer above from"]
        run = read_json(PAIR_GROW / "out" / name)
        base, upper = (knots(run["layers"][key]) for key in ("1", "2"))
        predecessor = read_json(PAIR_GROW / run["argv"][1])["rows"][int(run["argv"][2])]
        assert base == p6 and upper == knots(predecessor["thinned list"])
        grown[name] = base, upper
    all_upper = {
        knots(read_json(path)["layers"]["2"])
        for path in (PAIR_GROW / "out").glob("h3_*.json")
    }
    assert len(grown) == len(all_upper) == 4
    assert {upper for _, upper in grown.values()} == all_upper
    return cases | grown


def nae_clauses(triple, condition=()):
    a, b, c = (v + 1 for v in triple)
    return [(*condition, a, b, c), (*condition, -a, -b, -c)]


def read_binding(size, lower, readings):
    """Read the top and crossings, and erase each knot once."""
    clauses = []
    current = list(range(1, size + 1))
    level = {}
    next_var = size + 1
    for triples in reversed(readings):
        outputs = []
        for block in itertools.batched(current, 3):
            output = next_var
            next_var += 1
            outputs.append(output)
            for bits in itertools.product((0, 1), repeat=3):
                exclude = tuple(-value if bit else value for bit, value in zip(bits, block))
                clauses.append((*exclude, output if sum(bits) >= 2 else -output))
        current = outputs
        level[len(current)] = (triples, current)

    active = list(range(next_var, next_var + len(lower)))
    for selector, triple in zip(active, lower):
        clauses.extend(nae_clauses(triple, (-selector,)))
    top = [-v for v in current]
    with Solver(bootstrap_with=clauses) as solver:
        # All laws and the majority readings commute with complementing every bit.
        bound = not solver.solve(assumptions=active + top)
        counts = {
            n: sum(not solver.solve(assumptions=active + [-marks[v] for v in triple])
                   for triple in triples)
            for n, (triples, marks) in level.items() if n != 3
        }
        needed = []
        if bound:
            for i, selector in enumerate(active):
                query = active[:i] + [-selector] + active[i + 1:] + top
                if solver.solve(assumptions=query):
                    needed.append(lower[i])
    return bound, counts, needed


def read_gate(lower, group_size):
    """Count unexpected projections. Only monochromatic three-group words need SAT."""
    # For any tested word in one group, set two other groups to opposite constants.
    # For a word on two groups, at least one group has just one prescribed bit.
    # Set that group and the unused group to opposite constants.
    # For a mixed word on three groups, use two of its opposite bits as the constants.
    # Along with complement symmetry, these witnesses leave only 000 on three groups.
    held = [sorted({triple[g] for triple in lower}) for g in range(3)]
    assert all(g * group_size <= v < (g + 1) * group_size
               for g, distinctions in enumerate(held) for v in distinctions)
    present = set(lower)
    missed = []
    calls = 0
    with Solver(bootstrap_with=[c for t in lower for c in nae_clauses(t)]) as solver:
        for triple in itertools.product(*held):
            if triple in present:
                continue
            calls += 1
            if not solver.solve(assumptions=[-(v + 1) for v in triple]):
                missed.append(triple)
    return not missed, calls, missed


def count_states(upper, side):
    """Count states exactly using masks of the second group's assignments."""
    all_assignments = (1 << (1 << side)) - 1
    bit_masks = [sum(1 << assignment for assignment in range(1 << side)
                     if assignment & (1 << bit)) for bit in range(side)]
    by_third = [[] for _ in range(side)]
    for a, b, c in upper:
        by_third[c - 2 * side].append((a, bit_masks[b - side]))

    total = 0
    for first in range(1 << side):
        free_counts = [all_assignments]
        for pairs in by_third:
            needs_zero = needs_one = 0
            for a, second_ones in pairs:
                if first & (1 << a):
                    needs_zero |= second_ones
                else:
                    needs_one |= all_assignments ^ second_ones
            free = all_assignments ^ (needs_zero | needs_one)
            fixed = needs_zero ^ needs_one
            next_counts = [0] * (len(free_counts) + 1)
            for free_count, possible in enumerate(free_counts):
                next_counts[free_count] |= possible & fixed
                next_counts[free_count + 1] |= possible & free
            free_counts = next_counts
        total += sum(mask.bit_count() << free_count
                     for free_count, mask in enumerate(free_counts))
    return total


def extends(lower, upper):
    """Check the pointwise constant-lift certificate without enumerating lifts."""
    # Assign all three members of each block the parent bit. Each lower
    # not-all-equal law then becomes precisely the law on its parent triple.
    return {tuple(v // 3 for v in triple) for triple in lower} == set(upper)


def verify(name, base, upper):
    started = time.perf_counter()
    lower = substitute(upper, base)
    assert len(set(lower)) == len(lower) == len(base) * len(upper)
    assert extends(lower, upper)
    bound, crossings, needed = read_binding(81, lower, [(), base, upper])
    gate, gate_calls, extra_knots = read_gate(lower, 27)
    source_states = count_states(upper, 9)
    spare = sorted(set(lower) - set(needed)) if bound else None
    strict = bound and len(needed) == len(lower) and crossings == {9: len(base), 27: len(upper)}
    return {
        "layer above": name,
        "its knots": len(upper),
        "substitution knots": len(lower),
        "top bound": bound,
        "needed at the top": len(needed) if bound else None,
        "spare at the top": spare,
        "parents of spare knots": sorted({tuple(v // 3 for v in k) for k in spare}) if bound else None,
        "crossings": {
            "1": {"bound": crossings[9], "total": len(base)},
            "2": {"bound": crossings[27], "total": len(upper)},
        },
        "strict": strict,
        "gate": gate,
        "positive probability under A357": True if strict and gate else None,
        "gate queries": gate_calls,
        "extra knots forced by substitution": extra_knots,
        "states of the layer above": source_states,
        "states of the layer above realised": source_states,
        "states of the layer above lost": 0,
        "constant lift certified": True,
        "seconds": round(time.perf_counter() - started, 4),
    }


def canonical(triples):
    slots = tuple(itertools.permutations(range(3)))
    return min(knots(tuple(3 * g + perm[g][t[group[g]] % 3] for g in range(3))
                     for t in triples)
               for group in slots for perm in itertools.product(slots, repeat=3))


def check_precedents(results):
    originals = read_json(STUDY / "out/subst.json")
    earlier_supplied = read_json(CHECK_ABOVE / "out/supplied.json")
    earlier_grown = read_json(PAIR_GROW / "out/subst.json")
    plain_census = read_json(ONE_HELD / "out/strict_open.json")
    comparisons = []
    for raw in originals:
        result = results[raw["layer above"]]
        comparisons.append({k: result[k] for k in raw} == raw)
    assert all(comparisons) and len(comparisons) == 6
    state_log_comparisons = 0
    for path in sorted((STUDY / "out").glob("log_*.txt")):
        with path.open() as log:
            match = re.match(r"source (\S+) layer above (\d+) .* states (\d+) ", log.readline())
        if match:
            source, upper_count, states = match.groups()
            assert results[source]["its knots"] == int(upper_count)
            assert results[source]["states of the layer above"] == int(states)
            state_log_comparisons += 1
    inherited = {}
    for label, raw in zip(("plain:P6", "held48", "least27"), earlier_supplied):
        sub = raw["substitution"]
        result = results[label]
        assert result["its knots"] == raw["knots"]
        assert (result["substitution knots"], result["strict"], result["needed at the top"],
                result["gate"]) == (sub["knots"], sub["strict"], sub["needed at the top"], sub["gate"])
        assert {key: row["bound"] for key, row in result["crossings"].items()} == sub["crossings bound"]
        inherited[label] = "CHECK-ABOVE-20261203-001/out/supplied.json"
    for raw in earlier_grown:
        label = raw["layer above from"]
        assert {k: results[label][k] for k in raw if k != "layer above from"} == {
            k: v for k, v in raw.items() if k != "layer above from"}
        inherited[label] = "PAIR-GROW-20261203-001/out/subst.json"

    five_law_census = read_json(ONE_HELD / "out/strict_open_patterns_5.json")
    plain_classes = [
        row for row in plain_census["classes"] + five_law_census["classes"]
        if row.get("strict at height 2")
    ]
    by_class = {canonical(pattern): name for name, pattern in PATTERNS.items()}
    assert len(by_class) == 4
    matches = {by_class[canonical(row["class"])]: row["class"] for row in plain_classes}
    assert set(matches) == set(PATTERNS)
    assert results["plainplus:P6"]["spare at the top"] == list(
        substitute(((0, 10, 24),), PATTERNS["P6"])
    )
    return {
        "original rows matched": len(comparisons),
        "upper-state counts matching study logs": state_log_comparisons,
        "identical earlier rows": inherited,
        "plain patterns already strict through height three": {
            "source": "ONE-HELD-20261202-001/decision.md",
            "matching representatives": matches,
        },
    }


def controls():
    implied = ((0, 3, 7), (1, 3, 6), (0, 4, 6), (1, 4, 7))
    gate, _, missing = read_gate(implied, 3)
    assert not gate and (0, 3, 6) in missing
    base = PATTERNS["P6"]
    direct_count = sum(
        all(len({state[x] for x in triple}) == 2 for triple in base)
        for state in itertools.product((0, 1), repeat=9)
    )
    assert count_states(base, 3) == direct_count == 126
    for pattern in PATTERNS.values():
        bound, _, needed = read_binding(9, pattern, [()])
        assert bound and len(needed) == len(pattern)
    return {
        "unexpected knot detected": (0, 3, 6),
        "direct check of state count": direct_count,
        "local covers bind": list(PATTERNS),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", nargs="+", help="time selected rows without writing the result")
    parser.add_argument("--smoke-seconds", type=float)
    parser.add_argument("--estimated-seconds", type=float)
    args = parser.parse_args()
    started = time.perf_counter()
    cases = supplied_layers()
    control_results = controls()
    results = {}
    for name in args.only or cases:
        results[name] = verify(name, *cases[name])
        result = results[name]
        print(name, result["strict"], result["needed at the top"], result["gate"],
              result["states of the layer above"], result["seconds"], flush=True)
    if args.only:
        return
    comparisons = check_precedents(results)
    out = {
        "method": {
            "bindings and erasures": "Eight-row majority encoding and exact satisfiability checks.",
            "registered gate": "Opposite group constants witness every required word except 000 and 111 on unlisted three-group triples. Check 000 exactly. Complement symmetry gives 111.",
            "upper states": "Count exactly by first-group assignments, partitioning second-group assignments by the number of free third-group bits. Constant lifts realise all upper states. Binding excludes other readouts.",
            "A357 support argument for strict gate-passing substitutions": [
                "Any subset still passes the gate. Final witnesses keep all required words except 000 and 111 at omitted knots of the substitution. A top-equal single-deletion witness violates its deleted knot, so that witness and its complement supply both words at every omitted knot.",
                "Every substitution knot belongs to its own unit's pool and passes the check at k = 0. A unit cannot finish with a proper subset of its substitution knots. If it did, supplying the full local covers of every other unit would bind all crossings and thus the top while omitting a knot needed at the top.",
                "The finite sequence of offers that picks just these knots in each unit has positive probability and needs no retry. Thinning keeps the whole strict substitution.",
            ],
            "independence": "Reconstructed from the source definitions and stored knot lists. Imported no study code.",
        },
        "controls": control_results,
        "coverage": comparisons,
        "rows": list(results.values()),
        "not run": ["Growth histories and proposal probabilities", "Any fourth height",
                    "Other upper layers or other covers"],
        "execution": {
            "processes": 1,
            "memory cap MiB": 1800,
            "smoke seconds": args.smoke_seconds,
            "estimated seconds": args.estimated_seconds,
            "elapsed seconds": round(time.perf_counter() - started, 4),
            "peak RSS KiB": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        },
    }
    (HERE / "substitution.json").write_text(json.dumps(out, indent=2) + "\n")


if __name__ == "__main__":
    main()
