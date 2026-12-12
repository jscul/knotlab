"""Count the pinned eight-name records with integer tables on physical names."""

import argparse
import importlib.util
import json
import pathlib
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations, product

from pysat.solvers import Solver

ROOT = pathlib.Path(__file__).resolve().parents[3]
SOURCE = ROOT / "research" / "LIVE-READING-20261211-001" / "census" / "check.py"
SPEC = importlib.util.spec_from_file_location("hard_binding_canonical", SOURCE)
TOOLS = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = TOOLS
SPEC.loader.exec_module(TOOLS)

FORBIDDEN = frozenset((2, 4, 6))


@dataclass(frozen=True)
class Factor:
    names: tuple
    table: tuple


def tables(rows, pins):
    factors = []
    for row in rows:
        hidden = tuple(v for v in row if v not in pins)
        fixed = sum(pins.get(v, 0) for v in row)
        factors.append(Factor(hidden, tuple(int(fixed + a.bit_count() not in FORBIDDEN)
                                            for a in range(1 << len(hidden)))))
    return factors


def eliminate(rows, pins):
    """Multiply local truth tables and sum a literal hidden bit at a time."""
    factors = tables(rows, pins)
    remaining = {v for factor in factors for v in factor.names}
    largest = max((len(factor.names) for factor in factors), default=0)
    while remaining:
        groups = {v: [factor for factor in factors if v in factor.names] for v in remaining}
        variable = min(remaining, key=lambda v: (len({w for table in groups[v] for w in table.names}), v))
        affected = groups[variable]
        factors = [factor for factor in factors if variable not in factor.names]
        names = tuple(sorted({v for f in affected for v in f.names} - {variable}))
        largest = max(largest, 1 + len(names))
        lookups = []
        for table in affected:
            index_map = [(names.index(v), i) for i, v in enumerate(table.names) if v != variable]
            insert = 1 << table.names.index(variable)
            lookups.append((table.table, index_map, insert))

        summed = []
        for assignment in range(1 << len(names)):
            zero, one = 1, 1
            for local, index_map, insert in lookups:
                key = sum(((assignment >> i) & 1) << j for i, j in index_map)
                zero *= local[key]
                one *= local[key | insert]
                if not (zero or one):
                    break
            summed.append(zero + one)
        factors.append(Factor(names, tuple(summed)))
        remaining.remove(variable)

    out = 1
    for factor in factors:
        out *= factor.table[0]
    return out, largest


def construct(n, edges):
    edges = tuple(sorted(tuple(sorted(pair)) for pair in edges))
    assert len(set(edges)) == len(edges) and all(0 <= p < q < n for p, q in edges)
    degree = Counter(v for pair in edges for v in pair)
    assert all(d <= 4 for d in degree.values())
    rows = [tuple(range(8))]
    occurrence = Counter(rows[0])
    fresh = 8

    def append(pair):
        nonlocal fresh
        assert len(set(pair)) == 2 and all(occurrence[v] == 1 for v in pair)
        row = (*pair, *range(fresh, fresh + 6))
        fresh += 6
        occurrence.update(row)
        rows.append(row)

    def available(i):
        return tuple(v for v in rows[i] if occurrence[v] == 1)

    for i in range(1, n):
        append(available(i - 1)[-2:])
    for i in range(n):
        append(available(i)[:2])
    for i, j in edges:
        append((available(n + i)[0], available(n + j)[0]))
    visible = tuple(available(i) for i in range(len(rows)))
    assert all(len(group) >= 2 for group in visible)
    role = tuple([("P", i) for i in range(n)] + [("X", i) for i in range(n)]
                 + [("connector", i, *pair) for i, pair in enumerate(edges)])
    return tuple(rows), visible, role


def pins_for(groups, weights):
    assert len(groups) == len(weights)
    return {v: int(i < w) for group, w in zip(groups, weights, strict=True)
            for i, v in enumerate(group)}


def clauses(rows):
    return [tuple(-name - 1 if bit else name + 1 for name, bit in zip(row, local, strict=True))
            for row in rows for local in product((0, 1), repeat=8) if sum(local) in FORBIDDEN]


def possible(solver, pins):
    return solver.solve(assumptions=[v + 1 if b else -v - 1 for v, b in sorted(pins.items())])


def truth_is_knot(table, width):
    return 0 < len(table) < 1 << width and all((w ^ (1 << i)) in table for w in range(1 << width)
                                               if w not in table for i in range(width))


def legality(rows):
    witnesses = []
    for i in range(1, len(rows) + 1):
        raw = rows[:i]
        occurrences = Counter(v for row in raw for v in row)
        groups = tuple(tuple(v for v in row if occurrences[v] == 1) for row in raw)
        assert all(len(g) >= 2 for g in groups)
        wrong = pins_for(groups, [1] * (len(groups) - 1) + [2])
        right = pins_for(groups, [1] * len(groups))
        with Solver(name="minisat22", bootstrap_with=clauses(raw)) as solver:
            assert not possible(solver, wrong) and possible(solver, right), i
        witnesses.append({"prefix_knots": i, "minimum_exposed_in_one_knot": min(map(len, groups)),
                          "bad_mixed_weights": [1] * (len(groups) - 1) + [2],
                          "good_mixed_weights": [1] * len(groups)})
    return witnesses


def selections(n, edges):
    for mask in range(1 << n):
        if all(not ((mask >> i) & 1 and (mask >> j) & 1) for i, j in edges):
            yield tuple(i for i in range(n) if (mask >> i) & 1)


def graph_formula(n, edges, q):
    degree = Counter(v for pair in edges for v in pair)
    m = len(edges)
    coefficient = 1 << (2 * n + m - 1)
    weighted = sum((Fraction(1, 1 << sum(degree[i] + 1 for i in s))
                    for s in selections(n, edges) if (n - len(s) + m + q) % 2 == 0), Fraction(0))
    total = coefficient * weighted
    assert total.denominator == 1
    return int(total), weighted, coefficient


def counted_word(n, m, q):
    return (1 + q, *[1] * (n - 1), *[0] * n, *[2] * m)


def exact_counts(n, edges, full_legality):
    rows, visible, roles = construct(n, edges)
    m = len(edges)
    all_odd = [1] * len(rows)
    reference, reference_scope = eliminate(rows, pins_for(visible, all_odd))
    assert reference == 1 << (2 * n + m - 1)
    wrong, wrong_scope = eliminate(rows, pins_for(visible, [2, *all_odd[1:]]))
    assert wrong == 0
    result = []
    for q in (0, 1):
        pinned = counted_word(n, m, q)
        observed, scope = eliminate(rows, pins_for(visible, pinned))
        expected, ratio, prefactor = graph_formula(n, edges, q)
        assert observed == expected and observed > 0 and reference == prefactor
        result.append({"q": q, "pins_by_role_weight": pinned, "count": observed,
                       "formula": expected, "relative_to_all_mixed": str(ratio), "largest_table_width": scope})
    return {"vertex_count": n, "pairs": edges, "physical_knots": rows, "exposed_by_role": list(zip(roles, visible, strict=True)),
            "literal_counts": result, "reference_count": reference, "reference_table_width": reference_scope,
            "wrong_mixed_count": wrong, "wrong_mixed_table_width": wrong_scope,
            "prefix_checks": legality(rows) if full_legality else None}


def connected_after_omitting(rows):
    owners = defaultdict(list)
    for i, row in enumerate(rows):
        for v in row:
            owners[v].append(i)
    joined = defaultdict(set)
    for indices in owners.values():
        if len(indices) == 2:
            a, b = indices
            joined[a].add(b)
            joined[b].add(a)
    connected = []
    for removed in range(len(rows)):
        remaining = set(range(len(rows))) - {removed}
        pending = {min(remaining)} if remaining else set()
        inspected = set()
        while pending:
            i = pending.pop()
            inspected.add(i)
            pending.update((joined[i] & remaining) - inspected)
        connected.append(inspected == remaining)
    return connected


def support_rule(groups, weights):
    return any(weight in (0, len(g)) for weight, g in zip(weights, groups, strict=True)) or \
        sum((1 - weight) % 2 for weight in weights) % 2 == 0


def count_support_from_block_sizes(groups):
    charges = [1, 0]
    for group in groups:
        n = len(group)
        odd = 1 << (n - 1)
        # Mixed odd weights give even charges, mixed even weights odd charges.
        even_charge, odd_charge = odd - (n % 2), odd - (1 + int(n % 2 == 0))
        p, q = charges
        charges = [p * even_charge + q * odd_charge, p * odd_charge + q * even_charge]
    width = sum(map(len, groups))
    return {"width": width, "allowed": (1 << width) - charges[1], "missing": charges[1]}


def support_checks(record, *, exhaustive=False):
    rows = record["physical_knots"]
    groups = tuple(g for _, g in record["exposed_by_role"])
    connectivity = connected_after_omitting(rows)
    assert all(connectivity)
    if exhaustive:
        cases = product(*(range(len(g) + 1) for g in groups))
    else:
        # Every copy appears as a single constant pin in turn, with all other
        # copies mixed. Also check the two all-mixed parities independently.
        weights = [[1] * len(rows), [2, *[1] * (len(rows) - 1)]]
        for i, g in enumerate(groups):
            for w in (0, len(g)):
                trial = [1] * len(rows)
                trial[i] = w
                weights.append(trial)
        cases = iter(weights)
    result = Counter()
    with Solver(name="minisat22", bootstrap_with=clauses(rows)) as solver:
        for weights in cases:
            wanted = support_rule(groups, weights)
            answer = possible(solver, pins_for(groups, weights))
            assert answer == wanted, (weights, answer, wanted)
            result["allowed" if answer else "missing"] += 1
    return {"remaining_copies_connected_after_each_single_omission": connectivity,
            "all_weight_patterns_tested": exhaustive, "whole_support_from_proved_rules": count_support_from_block_sizes(groups),
            **result}


def small_projection():
    rows, groups, roles = construct(1, ())
    visible = tuple(sorted(v for g in groups for v in g))
    width = len(visible)
    support = set()
    with Solver(name="minisat22", bootstrap_with=clauses(rows)) as solver:
        for w in range(1 << width):
            actual = possible(solver, {v: (w >> j) & 1 for j, v in enumerate(visible)})
            wave = {v: (w >> j) & 1 for j, v in enumerate(visible)}
            weights = [sum(wave[v] for v in g) for g in groups]
            assert actual == support_rule(groups, weights)
            if actual:
                support.add(w)
    assert truth_is_knot(support, width)
    assert count_support_from_block_sizes(groups)["allowed"] == len(support)
    return {"physical_knots": rows, "visible": visible, "exposed_by_role": list(zip(roles, groups, strict=True)),
            "allowed": len(support), "missing": (1 << width) - len(support), "K1_K2_K3_literal": True}


def disconnected_control():
    rows, groups, _ = construct(2, ())
    weights = (0, 2, 2, 1)
    assert support_rule(groups, weights) and not all(connected_after_omitting(rows))
    count, peak = eliminate(rows, pins_for(groups, weights))
    assert count == 0
    return {"auxiliary_edges": [], "physical_knots": rows, "exposed": groups, "pins_by_weight": weights,
            "nonmixed_but_missing": True, "count": count, "largest_table_width": peak}


def path_partition(k):
    sums = [Fraction(1), Fraction(5, 4)]
    for _ in range(2, k + 1):
        sums.append(sums[-1] + sums[-2] / 8)
    return sums[k], sums[k - 1] / sums[k]


def decorate(n, edges, k_by_degree):
    counts = Counter(v for pair in edges for v in pair)
    new = n
    extended = list(edges)
    for v in range(n):
        tail = v
        for _ in range(k_by_degree[counts[v]]):
            extended.append((tail, new))
            tail, new = new, new + 1
    return new, sorted(extended)


def interpolate(xs, ys):
    n = len(xs)
    rows = [[x ** j for j in range(n)] + [y] for x, y in zip(xs, ys, strict=True)]
    for col in range(n):
        position = next(i for i in range(col, n) if rows[i][col])
        rows[col], rows[position] = rows[position], rows[col]
        pivot = rows[col][col]
        rows[col] = [v / pivot for v in rows[col]]
        for i, line in enumerate(rows):
            if i == col:
                continue
            lead = line[col]
            rows[i] = [v - lead * other for v, other in zip(line, rows[col], strict=True)]
    return [line[-1] for line in rows]


def interpolation():
    n, edges = 3, ((0, 1), (1, 2))
    endpoint_lengths, middle_lengths = (1, 2, 3), (1, 2)
    params = {k: path_partition(k) for k in range(1, 4)}
    for k in (2, 3):
        assert params[k][1] == 1 / (1 + params[k - 1][1] / 8)
    end_x = [params[k][1] / 8 for k in endpoint_lengths]
    mid_x = [params[k][1] / 16 for k in middle_lengths]
    observed = []
    evidence = []
    for j in middle_lengths:
        values = []
        for i in endpoint_lengths:
            size, new_edges = decorate(n, edges, {1: i, 2: j})
            records = exact_counts(size, new_edges, full_legality=True)
            component = params[i][0] ** 2 * params[j][0]
            add = sum(query["count"] for query in records["literal_counts"])
            value = Fraction(add, records["reference_count"]) / component
            values.append(value)
            evidence.append({"path_lengths_degree_1_degree_2": (i, j), "decorated_vertices": size,
                             "decorated_edges": new_edges, "complete_counts_per_q": records["literal_counts"],
                             "normalization": records["reference_count"], "constant_path_factor": str(component),
                             "polynomial_value": str(value), "prefixes_vetted": len(records["prefix_checks"])})
        observed.append(interpolate(end_x, values))
    recovered = [interpolate(mid_x, values) for values in zip(*observed, strict=True)]
    expected = [[0, 0] for _ in range(3)]
    for subset in selections(n, edges):
        expected[sum(v in (0, 2) for v in subset)][int(1 in subset)] += 1
    assert recovered == expected == [[1, 1], [2, 0], [1, 0]]
    return {"original_pairs": edges, "path_weights": {k: {"Z": str(z), "r": str(r)} for k, (z, r) in params.items()},
            "degree_1_activities": list(map(str, end_x)), "degree_2_activities": list(map(str, mid_x)),
            "queries": evidence, "coefficient_matrix_degree_1_by_degree_2": expected, "unweighted_count": 5}


def same_support_examples():
    k33 = tuple((i, j) for i in (0, 1, 2) for j in (3, 4, 5))
    prism = ((0, 1), (0, 2), (1, 2), (3, 4), (3, 5), (4, 5), (0, 3), (1, 4), (2, 5))
    cases = {tag: exact_counts(6, graph, full_legality=True) for tag, graph in (("K33", k33), ("prism", prism))}
    a, b = cases.values()
    assert [g for _, g in a["exposed_by_role"]] == [g for _, g in b["exposed_by_role"]]
    assert [(r["count"], s["count"]) for r, s in zip(a["literal_counts"], b["literal_counts"], strict=True)] == [
        (393728, 393216), (1073152, 1073152)]
    for case in cases.values():
        case["support_controls"] = support_checks(case)
        incidence = defaultdict(list)
        for row_index, row in enumerate(case["physical_knots"]):
            for v in row:
                incidence[v].append(row_index)
        # This recovery discards the construction's role labels. In these two
        # rosters the X copies are the ones with five shared names.
        degrees = Counter(i for rows in incidence.values() if len(rows) == 2 for i in rows)
        xs = sorted(i for i, degree in degrees.items() if degree == 5)
        ids = {i: j for j, i in enumerate(xs)}
        connectors = {i for i, degree in degrees.items() if degree == 2}
        rebuilt = set()
        for i in connectors:
            adjacent = [j for both in incidence.values() if len(both) == 2 and i in both
                        for j in both if j != i]
            assert len(adjacent) == 2 and all(j in ids for j in adjacent)
            rebuilt.add(tuple(sorted(ids[j] for j in adjacent)))
        assert rebuilt == set(case["pairs"])
        triangles = sum(all(edge in rebuilt for edge in combinations(triple, 2)) for triple in combinations(range(6), 3))
        case["recovered_auxiliary_graph_from_incidence"] = {"X_copies": xs, "edges": sorted(rebuilt), "triangles": triangles}
    assert a["recovered_auxiliary_graph_from_incidence"]["triangles"] == 0
    assert b["recovered_auxiliary_graph_from_incidence"]["triangles"] == 2
    assert a["support_controls"]["whole_support_from_proved_rules"] == b["support_controls"]["whole_support_from_proved_rules"]
    assert a["reference_count"] == b["reference_count"] == 1048576
    return cases


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pilot", action="store_true")
    args = p.parse_args()
    seed = (tuple(range(8)),)
    names = seed[0]
    seed_relation = TOOLS.sat_table(seed, names, FORBIDDEN)
    pilot = exact_counts(2, ((0, 1),), full_legality=True)
    result = {"canonical_seed": TOOLS.canonical_check(seed, names, FORBIDDEN, seed_relation),
              "two_vertex_check": pilot, "small_full_projection": small_projection()}
    if not args.pilot:
        pilot["support_controls"] = support_checks(pilot, exhaustive=True)
        result.update({"same_named_support": same_support_examples(), "interpolation": interpolation(),
                       "disconnected_control": disconnected_control()})
    print(json.dumps(result, sort_keys=True, separators=(",", ":")))
