"""Recheck the hand counterexamples from the allowed states of their ordinary knots."""

import argparse
import json
import sys
from collections import Counter, defaultdict
from heapq import heappop, heappush
from itertools import combinations
from pathlib import Path
from time import perf_counter

from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools"))
from knotlab.knots import check_knot
from knotlab.relations import Relation


OUTSIDE = "outside"


def indices(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


class Pattern:
    def __init__(self, meetings):
        self.meetings = [tuple(sorted(pair)) for pair in meetings]
        assert len(self.meetings) == len(set(self.meetings))
        self.stars = defaultdict(int)
        self.adjacent = defaultdict(set)
        for i, (a, b) in enumerate(self.meetings):
            assert a != b
            for knot, other in ((a, b), (b, a)):
                self.stars[knot] |= 1 << i
                self.adjacent[knot].add(other)
        self.ordinary = sorted(set(self.stars) - {OUTSIDE})
        assert all(self.stars[k].bit_count() >= 3 for k in self.ordinary)
        assert self.joined(set(self.stars))

    def joined(self, knots):
        if not knots:
            return False
        seen = {next(iter(knots))}
        todo = list(seen)
        while todo:
            fresh = (self.adjacent[todo.pop()] & knots) - seen
            seen.update(fresh)
            todo.extend(fresh)
        return seen == knots

    def cut(self, knots):
        mask = 0
        for k in knots:
            mask ^= self.stars[k]
        return mask

    def names(self, mask):
        return ["-".join(self.meetings[i]) for i in indices(mask)]

    def fields(self):
        return {
            "meetings_in_distinction_order": self.names((1 << len(self.meetings)) - 1),
            "ordinary_places": {k: self.stars[k].bit_count() for k in self.ordinary},
        }

    def formula(self, law, omit=()):
        clauses = []
        for k in self.ordinary:
            if k in omit:
                continue
            places = [i + 1 for i in indices(self.stars[k])]
            if law == "not-all-equal":
                clauses.extend([places, [-p for p in places]])
            elif law == "even parity":
                for row in range(1 << len(places)):
                    if row.bit_count() % 2:
                        clauses.append(
                            [-p if row & (1 << j) else p for j, p in enumerate(places)]
                        )
            else:
                raise ValueError(law)
        return clauses

    def cheapest_paths(self, u, v):
        queue = []
        endpoints = {u, v, OUTSIDE}
        for k in self.adjacent[u] - endpoints:
            heappush(queue, (self.stars[k].bit_count() - 2, (k,)))
        best = None
        paths = []
        while queue:
            cost, path = heappop(queue)
            if best is not None and cost > best:
                break
            last = path[-1]
            if last in self.adjacent[v]:
                best = cost
                paths.append(path)
            else:
                for k in self.adjacent[last] - endpoints - set(path):
                    heappush(queue, (cost + self.stars[k].bit_count() - 2, path + (k,)))
        return best, sorted(paths)


def projection(solver, support):
    variables = [i + 1 for i in indices(support)]
    allowed = set()
    for row in range(1 << len(variables)):
        pins = [v if row & (1 << j) else -v for j, v in enumerate(variables)]
        if solver.solve(assumptions=pins):
            allowed.add(row)
    return allowed


def semantic_check(rows, width):
    forgotten = [
        len({row & ~(1 << j) for row in rows}) for j in range(width)
    ]
    return {
        "size": width,
        "allowed_rows": len(rows),
        "rows_after_each_forgetting": forgotten,
        "K1": len(rows) < 1 << width,
        "K2": all(n == 1 << (width - 1) for n in forgotten),
        "K3": bool(rows),
    }


def relation_summary(pattern, solver, mask):
    names = pattern.names(mask)
    rows = projection(solver, mask)
    check = semantic_check(rows, len(names))
    check["distinctions"] = names
    if len(names) >= 3:
        relation = Relation(
            tuple(names),
            frozenset(tuple(bool(row & (1 << j)) for j in range(len(names))) for row in rows),
        )
        canonical = check_knot(relation, names[:-1], names[-1]).is_knot
        assert canonical == (check["K1"] and check["K2"] and check["K3"])
        check["canonical_bond"] = canonical
    else:
        check["canonical_bond"] = False
    return check


def both_members(pattern, mask):
    return all(mask & pattern.stars[k] for k in ("u", "v"))


def direct_minimum(pattern, law, through_size):
    sizes = {}
    with Solver(bootstrap_with=pattern.formula(law)) as solver:
        for width in range(1, through_size + 1):
            checked = constrained_minimal = 0
            first = None
            for group in combinations(range(len(pattern.meetings)), width):
                mask = sum(1 << i for i in group)
                if not both_members(pattern, mask):
                    continue
                checked += 1
                stats = semantic_check(projection(solver, mask), width)
                if stats["K1"] and stats["K2"] and stats["K3"]:
                    constrained_minimal += 1
                    if first is None:
                        first = group
            sizes[width] = {
                "member_supports_tested": checked,
                "minimal_constrained_supports": constrained_minimal,
                "canonical_bonds": constrained_minimal if width >= 3 else 0,
            }
            if first is not None:
                sizes[width]["first_minimal_support"] = pattern.names(sum(1 << i for i in first))
    return sizes


def parity_floor():
    core = [pair for pair in combinations(["u", "v", "a", "b", OUTSIDE], 2)
            if pair != ("u", "v")]
    closed = ["d0", "d1", "d2", "d3"]
    pattern = Pattern(core + [("w", "u"), ("w", "v"), ("w", "d0")] + list(combinations(closed, 2)))
    results = {
        **pattern.fields(),
        "W_and_cheapest_paths": pattern.cheapest_paths("u", "v"),
        "not_all_equal": direct_minimum(pattern, "not-all-equal", 3),
        "even_parity": direct_minimum(pattern, "even parity", 4),
    }
    binary = pattern.cut({"w", *closed})
    canonical_cut = pattern.cut({"u", "w", *closed})
    with Solver(bootstrap_with=pattern.formula("even parity")) as solver:
        results["two_distinction_parity_cut"] = relation_summary(pattern, solver, binary)
        results["four_distinction_parity_cut"] = relation_summary(pattern, solver, canonical_cut)
    with Solver(bootstrap_with=pattern.formula("not-all-equal")) as solver:
        results["central_three_distinction_bond"] = relation_summary(pattern, solver, pattern.stars["w"])
    assert results["even_parity"][2]["minimal_constrained_supports"]
    assert not results["even_parity"][3]["canonical_bonds"]
    assert results["four_distinction_parity_cut"]["canonical_bond"]
    assert results["central_three_distinction_bond"]["canonical_bond"]
    return results


def all_open_parity_floor():
    core = [pair for pair in combinations(["u", "v", "p", "q", "r", OUTSIDE], 2)
            if pair != ("u", "v")]
    inner = [("x", "a"), ("x", "b"), ("x", "c"), ("a", "b"), ("b", "c")]
    pattern = Pattern(core + inner + [("u", "a"), ("v", "c")])
    four = {"a", "b", "c", "x"}
    binary = pattern.cut(four)
    two_chords = binary
    for i, pair in enumerate(pattern.meetings):
        if pair in [("a", "b"), ("b", "c")]:
            two_chords |= 1 << i
    five = pattern.cut({"u", *four})
    result = {
        **pattern.fields(), "W_and_cheapest_paths": pattern.cheapest_paths("u", "v"),
        "two_laws": {},
    }
    for law, limit in [("not-all-equal", 4), ("even parity", 5)]:
        sizes = direct_minimum(pattern, law, limit)
        assert not any(sizes[i]["canonical_bonds"] for i in range(1, limit))
        assert sizes[limit]["canonical_bonds"]
        with Solver(bootstrap_with=pattern.formula(law)) as solver:
            stars = [k for k in pattern.ordinary
                     if relation_summary(pattern, solver, pattern.stars[k])["canonical_bond"]]
            open_distinctions = sum(
                len(projection(solver, 1 << i)) == 2 for i in range(len(pattern.meetings))
            )
            assert len(stars) == len(pattern.ordinary)
            assert open_distinctions == len(pattern.meetings)
            result["two_laws"][law] = {
                "minimum_canonical_distance": limit - 1, "by_size": sizes,
                "open_distinctions": open_distinctions, "canonical_ordinary_knots": stars,
                "two_distinction_cut": relation_summary(pattern, solver, binary),
                "least_member_bond": relation_summary(pattern, solver, five if law == "even parity" else two_chords),
            }
    return result


def tree_examples():
    leaves = ["l1", "l2", "l3"]
    boundary = [(k, other) for k in leaves for other in ["q", OUTSIDE]]
    star = Pattern([("centre", k) for k in leaves] + boundary + [("q", OUTSIDE)])
    cut = star.cut({"centre", *leaves})
    pins = [-(i + 1) for i in indices(cut)]
    with Solver(bootstrap_with=star.formula("not-all-equal")) as solver:
        centre = relation_summary(star, solver, cut)
        star_state = solver.solve(assumptions=pins)
    with Solver(bootstrap_with=star.formula("not-all-equal", omit=["centre"])) as solver:
        omitted_state = solver.solve(assumptions=pins)
    assert not star_state and omitted_state and centre["canonical_bond"]

    three = ["c1", "c2", "c3"]
    cycle = Pattern(list(combinations(three, 2)) + list(zip(three, leaves)) + boundary + [("q", OUTSIDE)])
    with Solver(bootstrap_with=cycle.formula("not-all-equal")) as solver:
        cyclic = relation_summary(cycle, solver, cycle.cut({*three, *leaves}))
    assert cyclic["allowed_rows"] == 64

    chords = Pattern([("x", k) for k in ["a", "b", "c"]]
                     + [("a", "b"), ("b", "c"), ("a", OUTSIDE), ("c", OUTSIDE)])
    fixed = sum(1 << i for i, (a, b) in enumerate(chords.meetings) if "x" not in (a, b))
    with Solver(bootstrap_with=chords.formula("not-all-equal")) as solver:
        two_chords = relation_summary(chords, solver, fixed)
    assert two_chords["canonical_bond"]
    return {
        "unpinned_centre": {
            **star.fields(), "cut": centre, "all_boundary_zero_extends": star_state,
            "all_boundary_zero_extends_when_centre_rule_removed": omitted_state,
        },
        "odd_free_cycle_with_every_cycle_knot_unpinned": {**cycle.fields(), "cut": cyclic},
        "odd_fundamental_cycles_can_coexist_with_an_even_cycle": {
            **chords.fields(), "bond": two_chords,
            "cycles": [["x", "a", "b"], ["x", "b", "c"], ["x", "a", "b", "c"]],
        },
    }


def two_routes():
    first, second = ["x", "z", "b"], ["a", "c", "d"]
    chain = [f"t{i}" for i in range(1, 8)]
    route = ["u", *chain, "v"]
    pattern = Pattern(
        [(x, y) for x in first for y in second]
        + [("u", "x"), ("v", "z")] + list(zip(route, route[1:]))
        + [(k, OUTSIDE) for k in route]
    )
    return pattern, chain


def wired_bipartite():
    first, second = ["x", "z", "b"], ["a", "c", "d"]
    auxiliaries = [f"p{i}" for i in range(1, 7)]
    pattern = Pattern(
        [(x, y) for x in first for y in second]
        + [("u", "x"), ("v", "z"), ("u", "h"), ("v", "h"), ("u", OUTSIDE), ("v", OUTSIDE)]
        + [(p, other) for p in auxiliaries for other in ("h", "j", OUTSIDE)]
    )
    one_colour = {*first, "h", "j", OUTSIDE}
    assert all((a in one_colour) != (b in one_colour) for a, b in pattern.meetings)
    return pattern, ["h"]


def candidate_supports(pattern, limit):
    """Item 2 alone covers every bond. List its whole cut plus any internal meetings."""
    supports = set()
    exclusions = {}
    for n in range(1, len(pattern.ordinary) + 1):
        for group in combinations(pattern.ordinary, n):
            knots = set(group)
            cut = pattern.cut(knots)
            width = cut.bit_count()
            if width > limit or not pattern.joined(knots):
                continue
            incident = 0
            for k in knots:
                incident |= pattern.stars[k]
            internal = list(indices(incident ^ cut))
            if len(internal) == n - 1:
                # The colour of the incident knot gives a failed assignment on this cut.
                # Every such assignment is verified against the whole system below.
                colours = {group[0]: False}
                todo = list(colours)
                while todo:
                    k = todo.pop()
                    for other in (pattern.adjacent[k] & knots) - colours.keys():
                        colours[other] = not colours[k]
                        todo.append(other)
                exclusions[cut] = [
                    i + 1 if colours[a if a in knots else b] else -(i + 1)
                    for i in indices(cut) for a, b in [pattern.meetings[i]]
                ]
            if both_members(pattern, cut):
                for extra in range(min(limit - width, len(internal)) + 1):
                    for fixed in combinations(internal, extra):
                        supports.add(cut | sum(1 << i for i in fixed))
    return supports, exclusions


def counts_by_size(masks):
    return dict(sorted(Counter(mask.bit_count() for mask in masks).items()))


def upper_bound(pattern, attaining_set, pilot):
    W, cheapest = pattern.cheapest_paths("u", "v")
    assert W == 5 and len(cheapest) == 3
    attaining_cut = pattern.cut(attaining_set)
    limit = attaining_cut.bit_count() - 1
    candidate_sets, exclusions = candidate_supports(pattern, limit)
    with Solver(bootstrap_with=pattern.formula("not-all-equal")) as solver:
        for pins in exclusions.values():
            assert not solver.solve(assumptions=pins)
        available = set(candidate_sets)
        for constrained in exclusions:
            available = {m for m in available if m == constrained or m & constrained != constrained}
        available = sorted(available, key=lambda mask: (mask.bit_count(), mask))
        if pilot:
            start = perf_counter()
            trial = available[::max(1, len(available) // 20)]
            for m in trial:
                projection(solver, m)
            return {
                "possible_supports": counts_by_size(candidate_sets),
                "remaining_for_projection": counts_by_size(available),
                "trial_projection_count": len(trial),
                "trial_projection_seconds": round(perf_counter() - start, 3),
            }
        rejected = Counter()
        for m in available:
            stats = semantic_check(projection(solver, m), m.bit_count())
            if stats["K1"] and stats["K2"] and stats["K3"]:
                raise ValueError(f"Unexpected smaller bond {pattern.names(m)}")
            rejected["K1" if not stats["K1"] else "K2"] += 1
        path_checks = []
        for path in cheapest:
            path_checks.append({
                "path": path,
                "cut": relation_summary(pattern, solver, pattern.cut(path)),
            })
        attaining = relation_summary(pattern, solver, attaining_cut)
    assert attaining["size"] > W + 2 and attaining["canonical_bond"]
    return {
        **pattern.fields(),
        "W": W, "cheapest_paths": path_checks,
        "support_size_limit_for_lower_bound": limit,
        "all_candidates_from_item_2": counts_by_size(candidate_sets),
        "directly_confirmed_constrained_subsets_available_for_K2": len(exclusions),
        "candidates_rejected_by_a_strict_constrained_subset": len(candidate_sets) - len(available),
        "remaining_candidates_fully_projected": counts_by_size(available),
        "failed_condition_in_remaining_candidates": dict(rejected),
        "attaining_ordinary_knots": attaining_set,
        "minimum_bond": attaining, "B_NAE": attaining["size"] - 1,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true", help="size and time the largest check")
    args = parser.parse_args()
    if args.pilot:
        print(json.dumps({
            "two_routes": upper_bound(*two_routes(), True),
            "bipartite_including_the_outside": upper_bound(*wired_bipartite(), True),
        }, indent=2))
        return
    record = {
        "tree_cases": tree_examples(),
        "canonical_parity_floor_reverses_lower_bound": parity_floor(),
        "canonical_parity_floor_reversal_with_every_distinction_open": all_open_parity_floor(),
        "disconnected_complement_reverses_upper_bound": upper_bound(*two_routes(), False),
        "upper_bound_fails_even_when_the_wired_pattern_is_bipartite":
            upper_bound(*wired_bipartite(), False),
    }
    destination = HERE / "hand_checks.json"
    destination.write_text(json.dumps(record, indent=2) + "\n")
    print(destination.name)


if __name__ == "__main__":
    main()
