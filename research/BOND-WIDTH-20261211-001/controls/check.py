"""Literal projection controls for minimal bonds and named support recovery."""

import argparse
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, product
import json
from pathlib import Path
from random import Random
from subprocess import run
import sys
from time import monotonic

from pysat.solvers import Solver

from bookkeeping import Incidences, as_mask, bits, distance, recover

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "LIVE-READING-20261211-001/replay"))
from diagram import Diagram


def extending(roster, a, b):
    arity = len(roster[0])
    first = max(roster[-1]) + 1
    row = (a, b, *range(first, first + arity - 2))
    roster.append(row)
    return row


def doubled(r, knots):
    rows = [tuple(range(1, r + 1))]
    for _ in range(knots - 1):
        extending(rows, *rows[-1][-2:])
    return tuple(rows)


def one_helper(r):
    rows = [tuple(range(1, r + 1))]
    helper = extending(rows, *rows[0][:2])
    extending(rows, rows[0][2], helper[2])
    return tuple(rows)


def two_helpers(r):
    rows = [tuple(range(1, r + 1))]
    first = extending(rows, *rows[0][:2])
    second = extending(rows, *first[2:4])
    extending(rows, rows[0][2], second[2])
    return tuple(rows)


def detached_route():
    rows = [(1, 2, 3, 4)]
    extending(rows, 1, 2)
    extending(rows, 3, 5)
    extending(rows, 7, 6)
    return tuple(rows)


def weights(rule, arity):
    if rule == "parity":
        return tuple(range(1, arity + 1, 2))
    if rule == "odd_or_constant":
        return tuple(sorted({0, arity, *range(1, arity + 1, 2)}))
    if rule == "nae":
        return tuple(range(1, arity))
    raise ValueError(rule)


class Reads:
    def __init__(self, roster, allowed_weights):
        self.dag = Diagram()
        self.roster = roster
        self.allowed_weights = allowed_weights
        self.names = tuple(sorted({n for row in roster for n in row}))
        self.all_names = as_mask(self.names)
        self.locals = [self.dag.weight(row, allowed_weights) for row in roster]
        self.full = self.dag.all(self.locals)

    @lru_cache(maxsize=None)
    def forget(self, root, remove):
        if not remove or root in (0, 1):
            return root
        first = remove & -remove
        return self.dag.hide(self.forget(root, remove ^ first), first.bit_length())

    def project(self, shown, root=None):
        return self.forget(self.full if root is None else root, self.all_names ^ shown)

    def cnf(self):
        return [tuple(-n if b else n for n, b in zip(row, word))
                for row in self.roster for word in product((0, 1), repeat=len(row))
                if sum(word) not in self.allowed_weights]


def prefix_checks(actual, legal=True):
    written = Counter()
    prior = 1
    results = []
    for i, (row, local) in enumerate(zip(actual.roster, actual.locals)):
        counts = Counter(written[n] for n in row)
        assert len(set(row)) == len(row)
        assert counts[1] == 2 * bool(i) and set(counts) <= {0, 1}
        root = actual.dag.both(prior, local)
        earlier_names = as_mask(n for n, count in written.items() if count == 1)
        if i:
            assert actual.project(earlier_names, root) == actual.project(earlier_names, prior)
        written.update(row)
        shown = as_mask(n for n, count in written.items() if count == 1)
        reading = actual.project(shown, root)
        is_binding = reading not in (0, 1) and all(actual.dag.hide(reading, n) == 1 for n in bits(shown))
        assert is_binding == (legal or i == 0)
        results.append({"knots": i + 1, "visible_names": shown.bit_count(), "K1_K2_K3": [reading != 1,
                        all(actual.dag.hide(reading, n) == 1 for n in bits(shown)), reading != 0]})
        prior = root
    return results


def small_raw_check(actual):
    if len(actual.names) > 14:
        return None
    physical_allowed = 0
    for word in product((0, 1), repeat=len(actual.names)):
        values = dict(zip(actual.names, word))
        passed = all(sum(values[n] for n in row) in actual.allowed_weights for row in actual.roster)
        assert actual.dag.evaluate(actual.full, values) == passed
        physical_allowed += passed
    return physical_allowed


def literal_only_bonds(actual):
    found = []
    tested = 0
    for width in range(1, len(actual.names) + 1):
        for names in combinations(actual.names, width):
            support = as_mask(names)
            if any(b & support == b for b in found):
                continue
            tested += 1
            if actual.project(support) != 1:
                found.append(support)
    return set(found), tested


def bipartition_audit(actual, graph):
    sides = graph.cuts()
    result = []
    with Solver(name="cadical153", bootstrap_with=actual.cnf()) as solver:
        for support, inside in sorted(sides.items()):
            shown = tuple(bits(support))
            reading = actual.project(support)
            assert reading not in (0, 1)
            assert all(actual.dag.hide(reading, n) == 1 for n in shown)
            interior = actual.dag.all(actual.locals[i] for i in sorted(inside))
            assert actual.project(support, interior) == reading
            for erased in inside:
                incomplete = actual.dag.all(actual.locals[i] for i in sorted(inside - {erased}))
                assert actual.project(support, incomplete) == 1
                whole_without_one = actual.dag.all(local for i, local in enumerate(actual.locals) if i != erased)
                assert actual.project(support, whole_without_one) == 1
            witness = actual.dag.example(actual.dag.negate(reading), shown)
            assert not solver.solve(assumptions=[n if b == "1" else -n for n, b in zip(shown, witness)])
            result.append({"support": shown, "ordinary_side": sorted(inside),
                           "allowed": actual.dag.count(reading, shown), "missing_example": witness,
                           "every_single_ordinary_side_omission_releases_support": True})

    tested = 0
    for tree in graph.trees():
        assert actual.forget(actual.full, tree) == 1
        tested += 1
    assert tested
    return sides, result, tested


def canonical(actual, support):
    shown = tuple(bits(support))
    labels = [f"v{n}" for n in shown]
    reading = actual.project(support)
    allowed, missing = set(), []
    with Solver(name="cadical153", bootstrap_with=actual.cnf()) as solver:
        for word in product((0, 1), repeat=len(shown)):
            truth = solver.solve(assumptions=[n if b else -n for n, b in zip(shown, word)])
            assert truth == actual.dag.evaluate(reading, dict(zip(shown, word)))
            if truth:
                allowed.add("".join(map(str, word)))
            else:
                missing.append(" ".join(("~" if b else "") + label for b, label in zip(word, labels)))
    cmd = [sys.executable, "-B", "-m", "knotlab", "check", "--cnf", "; ".join(missing), "--loops",
           *labels[:-1], "--contact", labels[-1], "--json"]
    answer = json.loads(run(cmd, text=True, capture_output=True, check=True).stdout)
    assert set(answer["allowed"]) == allowed
    assert all(answer[key] for key in ("binding", "loss_on_erasure", "coexistence"))
    return {"support": shown, "allowed_words": len(allowed), "K1_K2_K3": [True, True, True]}


def check_case(label, rule, roster, canonical_size=None, sharp=None, brute=False):
    r = len(roster[0])
    actual = Reads(roster, weights(rule, r))
    graph = Incidences(roster)
    result = {"rule": rule, "arity": r, "label": label, "physical_roster": roster,
              "prefixes": prefix_checks(actual), "brute_physical_allowed_count": small_raw_check(actual)}
    candidates, supports, maxima = bipartition_audit(actual, graph)
    result["actual_minimal_bonds"] = supports
    result["maximal_cut_free_sets_literal_free"] = maxima
    if brute:
        blind, read_count = literal_only_bonds(actual)
        assert blind == set(candidates)
        result["graph_blind_projection_queries"] = read_count
    if canonical_size is not None:
        sample = next(mask for mask in candidates if mask.bit_count() == canonical_size)
        result["canonical"] = canonical(actual, sample)
    table, steps = distance(candidates, graph.names), graph.steps()
    reconstructed, supports_read = recover(table)
    assert reconstructed == r
    result["recovered_supports"] = sorted(supports_read)
    profiles = defaultdict(list)
    for pair, d in steps.items():
        observed = table[pair]
        if r >= 5:
            assert (r - 4) * d + 3 <= observed <= (r - 2) * d + 1
            assert (observed == r - 1) == (d == 1)
        profiles[d].append(observed)
    result["distance_min_max_by_steps"] = {d: [min(values), max(values), len(values)] for d, values in profiles.items()}
    if r >= 5:
        assert supports_read == {tuple(sorted(row)) for row in roster}
    if sharp is not None:
        x = next(n for n in roster[0] if n in graph.boundary_names)
        y = next(n for n in roster[-1] if n in graph.boundary_names)
        pair = tuple(sorted((x, y)))
        d, observed = steps[pair], table[pair]
        expected = (r - 4) * d + 3 if sharp == "lower" else (r - 2) * d + 1
        assert observed == expected
        result["sharp_example"] = {"kind": sharp, "names": [x, y], "steps": d, "distance": observed}
    result["named_pair_distances"] = [[*key, d] for key, d in sorted(table.items())]
    return result


def randomized_recovery(case):
    chosen = Random(418)
    rows = case["physical_roster"]
    names = sorted({n for row in rows for n in row})
    positions = names.copy()
    chosen.shuffle(positions)
    replace = dict(zip(names, positions))
    fresh = [tuple(replace[n] for n in reversed(row)) for row in rows]
    chosen.shuffle(fresh)
    actual = Reads(fresh, weights(case["rule"], case["arity"]))
    graph = Incidences(fresh)
    candidates, _, _ = bipartition_audit(actual, graph)
    actual_table = distance(candidates, graph.names)
    expected = {tuple(sorted((replace[a], replace[b]))): d for a, b, d in case["named_pair_distances"]}
    assert expected == actual_table
    arity, recovered = recover(actual_table)
    assert arity == case["arity"] and recovered == {tuple(sorted(row)) for row in fresh}
    return {"permutation": replace, "shuffled_physical_roster": fresh, "supports_recovered": sorted(recovered)}


def failures():
    double = doubled(4, 3)
    transposition = {double[0][0]: double[-1][-1], double[-1][-1]: double[0][0]}
    changed = [tuple(transposition.get(n, n) for n in row) for row in double]
    left = check_case("arity_four", "parity", double, brute=True)
    right = check_case("arity_four_relabelled", "parity", changed, brute=True)
    assert left["named_pair_distances"] == right["named_pair_distances"]
    assert {tuple(sorted(row)) for row in double} != {tuple(sorted(row)) for row in changed}
    assert all(d == 3 for _, _, d in left["named_pair_distances"])

    all_rows = detached_route()
    detached = check_case("arity_four_detached_route", "parity", all_rows, brute=True)
    graph = Incidences(all_rows)
    route = {0, 2, 3}
    cut = graph.boundary(route)
    assert graph.steps()[4, 9] == 3
    assert len(graph.components(graph.all_names ^ cut)) == 3 and cut not in graph.cuts()
    detached["shortest_route_has_three_remaining_components"] = sorted(route)

    overlaps = doubled(6, 2)
    graph = Incidences(overlaps)
    bad = Reads(overlaps, weights("nae", 6))
    seen = prefix_checks(bad, legal=False)
    exterior = as_mask(graph.boundary_names)
    assert exterior in graph.cuts() and bad.project(exterior) == 1
    with Solver(name="cadical153", bootstrap_with=bad.cnf()) as solver:
        for word in product((0, 1), repeat=len(graph.boundary_names)):
            assert solver.solve(assumptions=[n if bit else -n for n, bit in zip(graph.boundary_names, word)])
    blind, queries = literal_only_bonds(bad)
    assert exterior not in blind
    return {"four_place_ambiguity": [left, right], "four_place_route": detached,
            "global_binding_dropped": {"physical_roster": overlaps, "prefixes": seen,
                                        "minimal_cut_but_free_reading": graph.boundary_names,
                                        "SAT_confirmed_all_exterior_words": 1 << len(graph.boundary_names),
                                        "literal_minimal_bonds": [tuple(bits(b)) for b in sorted(blind)],
                                        "graph_blind_projection_queries": queries}}


def execute(pilot):
    start = monotonic()
    rule = "odd_or_constant"
    if pilot:
        records = [check_case("six_small_pilot", rule, doubled(6, 2), 8, "lower", True)]
    else:
        records = [check_case("six_doubled", rule, doubled(6, 3), None, "lower", True),
                   check_case("six_single_helper", rule, one_helper(6), 10, "upper", True),
                   check_case("eight_doubled", rule, doubled(8, 3), None, "lower"),
                   check_case("eight_single_helper", rule, one_helper(8), 8, "upper"),
                   check_case("five_doubled", "parity", doubled(5, 3), None, "lower", True),
                   check_case("five_two_helpers", "parity", two_helpers(5), 8, "upper", True)]
    out = {"histories": records}
    if not pilot:
        out["eight_graph_blind_control"] = check_case("eight_small", rule, doubled(8, 2), brute=True)
        out["renamed_and_unordered_eight"] = randomized_recovery(records[3])
        out["hypothesis_drops"] = failures()
    lines = Path("/proc/self/status").read_text().splitlines()
    out["seconds"] = round(monotonic() - start, 6)
    out["peak_kib"] = int(next(row.split()[1] for row in lines if row.startswith("VmHWM:")))
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    print(json.dumps(execute(parser.parse_args().pilot), separators=(",", ":")))


if __name__ == "__main__":
    main()
