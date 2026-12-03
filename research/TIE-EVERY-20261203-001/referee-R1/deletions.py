"""Recount which crossings and top readings stay bound after deletions."""

import argparse
import json
import resource
from collections import Counter, defaultdict
from itertools import combinations, islice, product
from pathlib import Path
from time import perf_counter

from pysat.solvers import Solver

from construction import build, combine, p6, s2


class Readings:
    def __init__(self, knots, height):
        next_var = 3 ** (height + 1) + 1
        self.level = {height: list(range(1, next_var))}
        clauses = []
        for layer in range(height - 1, -1, -1):
            children = self.level[layer + 1]
            self.level[layer] = []
            for i in range(0, len(children), 3):
                block = children[i : i + 3]
                for word in product((0, 1), repeat=3):
                    oppose_word = [-x if bit else x for x, bit in zip(block, word)]
                    majority = next_var if sum(word) >= 2 else -next_var
                    clauses.append(oppose_word + [majority])
                self.level[layer].append(next_var)
                next_var += 1

        self.guards = {}
        for knot in knots:
            self.guards[knot] = -next_var
            literals = [x + 1 for x in knot]
            clauses.extend([[next_var, *literals], [next_var, *(-x for x in literals)]])
            next_var += 1
        self.solver = Solver(bootstrap_with=clauses)

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.solver.delete()

    def keep(self, knots):
        return [self.guards[k] for k in knots]

    def bound(self, layer, triple, active):
        # Complementing all readings preserves NAE, majority and the active knots.
        zeros = [-self.level[layer][x] for x in triple]
        return not self.solver.solve(assumptions=active + zeros)


def split_copies(knots, suffix_height):
    groups = defaultdict(list)
    for knot in knots:
        prefix = tuple(x // (3**suffix_height) for x in knot)
        groups[prefix].append(knot)
    return dict(groups)


def layer_two(readings, active, pilot):
    groups = [range(9 * i, 9 * (i + 1)) for i in range(3)]
    tripartite = product(*groups)
    other = (t for t in combinations(range(27), 3) if len({x // 9 for x in t}) < 3)
    if pilot:
        tripartite = islice(tripartite, 81)
        other = islice(other, 81)

    results = {}
    for key, roster in (("one_per_group", tripartite), ("other_distinct_triples", other)):
        queries = list(roster)
        results[key] = {
            "tested": len(queries),
            "bound": [t for t in queries if readings.bound(2, t, active)],
        }
    return results


def tied_deletions(readings, knots, parents, pilot):
    groups = split_copies(knots, 2)
    assert set(groups) == set(parents)
    active = readings.keep(knots)
    top = (0, 1, 2)
    assert readings.bound(0, top, active)
    rows = []
    for t in parents[:3] if pilot else parents:
        under = groups[t]
        assert under == [combine(t, w, 2, 2) for w in parents]
        under_active = set(readings.keep(under))
        rest = [x for x in active if x not in under_active]
        top_bound = readings.bound(0, top, rest)
        if top_bound:
            witness = None
        else:
            positive = set(readings.solver.get_model())
            witness = [x for x, lit in enumerate(readings.level[2]) if lit in positive]
            ones = set(witness)
            violated_parents = [w for w in parents if len({x in ones for x in w}) == 1]
            assert violated_parents == [t]
            lifted_failures = [k for k in knots if len({x // 9 in ones for x in k}) == 1]
            assert lifted_failures == under

        needs = []
        for w, k in zip(parents, under):
            without_one = [x for x in active if x != readings.guards[k]]
            if not readings.bound(2, t, without_one):
                needs.append(w)
        rows.append({
            "height_two_knot": t,
            "top_bound_without_whole_copy": top_bound,
            "height_two_ones_in_top_equal_witness": witness,
            "own_crossing_bound_after_one_deletion_in_whole": len(under) - len(needs),
            "suffixes_needed_for_own_crossing_in_whole": needs,
        })
    return rows


def first_cover_profiles(cover):
    """Read the first cover on its nine distinctions by direct enumeration."""
    profiles = defaultdict(list)
    for state in product((0, 1), repeat=9):
        if any(sum(state[i : i + 3]) > 1 for i in (0, 3, 6)):
            continue
        failures = [t for t in cover if len({state[x] for x in t}) == 1]
        assert failures
        if len(failures) == 1:
            profiles[failures[0]].append(state)

    rows = []
    for t in cover:
        partner = next(r for r in cover if t[:2] == r[:2] and t != r)
        for state in profiles[t]:
            assert all(state[x] == 0 for x in t)
            assert state[partner[2]] == 1
            assert all(state[i] != state[i + 3] for i in range(3) if i != t[0])
        assert len(profiles[t]) == 2
        rows.append({"parent": t, "paired_parent": partner, "top_zero_states": profiles[t]})
    return rows


def paired_copy_spares(inner, pilot):
    knots, height, _ = build("paper3")
    groups = split_copies(knots, 2)
    top = (0, 1, 2)
    profiles = first_cover_profiles(p6())
    rows = []
    with Readings(knots, height) as readings:
        active = readings.keep(knots)
        assert readings.bound(0, top, active)
        for profile in profiles[:1] if pilot else profiles:
            t = profile["parent"]
            partner = profile["paired_parent"]
            under = groups[t]
            paired_active = readings.keep(under + groups[partner])
            assert under == [combine(t, w, 1, 2) for w in inner]
            spare, pair_spare = [], []
            for w, k in zip(inner, under):
                guard = readings.guards[k]
                if readings.bound(0, top, [x for x in active if x != guard]):
                    spare.append(w)
                if readings.bound(1, t, [x for x in paired_active if x != guard]):
                    pair_spare.append(w)
            rows.append({
                **profile,
                "suffixes_spare_for_top_in_whole": spare,
                "suffixes_spare_for_crossing_in_paired_copies": pair_spare,
            })
    return rows


def run(pilot):
    elapsed = {}
    inner = s2()
    knots, height, _ = build("B4")
    with Readings(knots, height) as readings:
        start = perf_counter()
        tied_triples = layer_two(readings, readings.keep(knots), pilot)
        elapsed["tied_triples"] = perf_counter() - start
        start = perf_counter()
        tied_copies = tied_deletions(readings, knots, inner, pilot)
        elapsed["tied_deletions"] = perf_counter() - start

    start = perf_counter()
    with Readings(inner, 2) as readings:
        top = (0, 1, 2)
        active = readings.keep(inner)
        isolated_bound = readings.bound(0, top, active)
        isolated_keeps = sum(
            readings.bound(0, top, active[:i] + active[i + 1 :]) for i in range(len(inner))
        )
    elapsed["isolated_copy"] = perf_counter() - start

    start = perf_counter()
    first_cover = p6()
    plain_square = [combine(t, w, 1, 1) for t, w in product(first_cover, repeat=2)]
    plain_fourth = [combine(t, w, 2, 2) for t, w in product(plain_square, repeat=2)]
    with Readings(plain_fourth, 4) as readings:
        plain_triples = layer_two(readings, readings.keep(plain_fourth), pilot)
    elapsed["plain_triples"] = perf_counter() - start

    start = perf_counter()
    paired = paired_copy_spares(inner, pilot)
    elapsed["paired_copy_spares"] = perf_counter() - start

    return {
        "tied_height_four": {
            "layer_two": tied_triples,
            "copies": tied_copies,
            "isolated_copy": {
                "bound": isolated_bound,
                "tested_deletions": len(inner),
                "bound_after_deletion": isolated_keeps,
            },
            "whole_copy_deletions_unbinding_top": sum(
                not row["top_bound_without_whole_copy"] for row in tied_copies
            ),
            "whole_stage_own_crossing_counts": dict(sorted(Counter(
                row["own_crossing_bound_after_one_deletion_in_whole"] for row in tied_copies
            ).items())),
        },
        "plain_height_four": {"layer_two": plain_triples},
        "first_cover_laying_tied_copies": {
            "copies": paired,
            "spare_at_top": sum(len(row["suffixes_spare_for_top_in_whole"]) for row in paired),
        },
        "seconds": {key: round(value, 6) for key, value in elapsed.items()},
        "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    result = run(args.pilot)
    if args.pilot:
        print(json.dumps({key: result[key] for key in ("seconds", "peak_rss_kib")}, indent=2))
    else:
        output = Path(__file__).with_name("deletion_counts.json")
        output.write_text(json.dumps(result, indent=2) + "\n")
        print(json.dumps({key: result[key] for key in ("seconds", "peak_rss_kib")}, indent=2))
