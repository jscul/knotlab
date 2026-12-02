"""Audit five-law uniqueness and the class catalogue used by the sampling replay."""

import argparse
import importlib.util
import itertools
import json
import resource
import time
from collections import Counter

from pysat.solvers import Minisat22

from rates_replay import (
    BLOCKS,
    COVER_LAWS,
    GROWN,
    GROWN_NAMES,
    HERE,
    PREDECESSOR_OUTPUT,
    STUDY_OUTPUT,
    binds,
    canon,
    faithful,
    offered,
    orbit,
    pattern_tuple,
    read_json,
    strict,
)


EIGHT_SLOT = tuple((a, a + 3, c) for a in range(3) for c in (6, 7))


def registered_reader():
    path = HERE.parents[2] / "experiments/KNOTS-ALONE-20261111-001A/KNOTS-ALONE-20261111-001A-E001_knots_alone_census/knots_alone.py"
    spec = importlib.util.spec_from_file_location("registered_gate", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.read_law_sat, module.LAWS["NAE"]


def compare_to_registered(pattern, reader):
    read_law_sat, nae = reader
    used = sorted({x for law in pattern for x in law})
    rename = {x: i for i, x in enumerate(used)}
    stage = [tuple(rename[x] for x in law) for law in pattern]
    result = read_law_sat(len(used), stage, nae)["faithful"]
    assert result == faithful(pattern)
    return result


def small_census(limit):
    result = {}
    for size in range(1, 6):
        patterns = itertools.combinations(COVER_LAWS, size)
        if limit is not None:
            patterns = itertools.islice(patterns, limit)
        count = Counter()
        classes = Counter()
        for pattern in patterns:
            count["labelled subsets"] += 1
            if not binds(pattern):
                continue
            count["binding"] += 1
            keeps_all = len({x for law in pattern for x in law}) == 9
            passes = faithful(pattern)
            count["binding faithful"] += passes
            count["binding faithful and all slots held"] += passes and keeps_all
            if strict(pattern, BLOCKS):
                count["least binding"] += 1
                count["least binding faithful"] += passes
                count["least binding all slots held"] += keeps_all
                classes[canon(pattern)] += 1
        if limit is None:
            assert all(len(orbit(pattern)) == n for pattern, n in classes.items())
        result[size] = {
            **count,
            "least binding classes": [{"representative": pattern, "labelled members": n} for pattern, n in classes.items()],
        }
    if limit is None:
        assert result[4]["least binding"] == 54 and result[4]["least binding faithful"] == 0
        assert result[5]["least binding"] == result[5]["least binding faithful"] == result[5]["least binding all slots held"] == 324
        assert result[5]["least binding classes"] == [{"representative": GROWN["F5"], "labelled members": 324}]
    return result


def power(pattern, variables, height):
    return [
        tuple(variables[g, tuple(law[g] % 3 for law in word)] for g in range(3))
        for word in itertools.product(pattern, repeat=height)
    ]


def tower_reading(pattern, height):
    variables = {
        key: i
        for i, key in enumerate(
            ((g, word) for g in range(3) for n in range(height + 1) for word in itertools.product(range(3), repeat=n)),
            start=1,
        )
    }
    majorities = []
    for (g, word), parent in variables.items():
        if len(word) < height:
            majorities.append((parent, tuple(variables[g, word + (i,)] for i in range(3))))
    clauses = []
    for parent, children in majorities:
        for values in itertools.product((0, 1), repeat=3):
            clauses.append([x if not v else -x for x, v in zip(children, values)] + [parent if sum(values) >= 2 else -parent])
    base_laws = power(pattern, variables, height)
    selectors = list(range(len(variables) + 1, len(variables) + 1 + len(base_laws)))
    for (a, b, c), enabled in zip(base_laws, selectors):
        clauses.extend([[-enabled, a, b, c], [-enabled, -a, -b, -c]])
    top = [-variables[g, ()] for g in range(3)]
    with Minisat22(bootstrap_with=clauses) as solver:
        bound = not solver.solve(assumptions=selectors + top)
        needed = 0
        if bound:
            for i, law in enumerate(base_laws):
                kept = selectors[:i] + [-selectors[i]] + selectors[i + 1:]
                if not solver.solve(assumptions=kept + top):
                    continue
                ones = {x for x in solver.get_model() if x > 0}
                assert all(-x not in ones for x in top)
                assert len({x in ones for x in law}) == 1
                assert all(len({x in ones for x in t}) == 2 for t in base_laws if t != law)
                assert all((parent in ones) == (sum(x in ones for x in children) >= 2) for parent, children in majorities)
                needed += 1
        crossings = []
        for inner in range(1, height):
            tests = power(pattern, variables, height - inner)
            crossings.append({"layer": inner, "tested": len(tests), "bound": sum(
                not solver.solve(assumptions=selectors + [-x for x in crossing]) for crossing in tests
            )})
    return {
        "height": height,
        "laws": len(base_laws),
        "held slots": len({x for law in base_laws for x in law}),
        "top bound": bound,
        "laws needed at the top": needed,
        "crossings": crossings,
        "strict": bound and needed == len(base_laws) and all(r["bound"] == r["tested"] for r in crossings),
    }


def connected(pattern):
    remaining = set(pattern)
    held = set(remaining.pop())
    while remaining:
        added = {law for law in remaining if not held.isdisjoint(law)}
        if not added:
            return False
        remaining -= added
        held.update(x for law in added for x in law)
    return True


def differing_groups(pattern):
    return sorted({g for a, b in itertools.combinations(pattern, 2) for g in range(3) if a[g] != b[g]
                   and all(a[i] == b[i] for i in range(3) if i != g)})


def audit_catalogue(limit):
    raw_rows = [
        row for name in ("strict_h3.json", "strict_h3_patterns_5.json")
        for row in read_json(PREDECESSOR_OUTPUT / name)["classes"]
        if row["strict at height 3"] and row["one held distinction"]["grown to the whole stage"]
    ]
    by_pattern = {pattern_tuple(row["class"]): row for row in raw_rows}
    assert set(by_pattern) == set(GROWN_NAMES)
    reader = registered_reader()
    result = {}
    for name, pattern in list(GROWN.items())[:limit]:
        raw = by_pattern[pattern]
        assert canon(pattern) == pattern
        assert connected(pattern) and len(differing_groups(pattern)) < 3 and compare_to_registered(pattern, reader)
        computed = [tower_reading(pattern, h) for h in (1, 2, 3)]
        assert all(row["strict"] for row in computed)
        height3 = computed[-1]
        growth = raw["one held distinction"]
        assert growth["laws reached by the proposal (breadth-first)"] == height3["laws"] == raw["laws at height 3"]
        assert growth["prefixes passing the fast gate"] == height3["laws"]
        assert growth["of which faithful"] == growth["prefixes checked with the registered gate (exact reader above 100 distinctions)"]
        assert height3["laws needed at the top"] == raw["laws needed at the top"]
        assert height3["crossings"] == [
            {"layer": row["layer"], "tested": row["crossing triples"], "bound": row["bound"]} for row in raw["crossings"]
        ]
        copying = read_json(STUDY_OUTPUT / f"copy_{name}_r3.json")
        first_cover = tuple(tuple(3 * g + s for g, s in enumerate(law)) for law in copying["rounds"][0]["first cover (slots)"])
        assert canon(first_cover) == pattern
        assert all(row["equals R^r under the record"] for row in copying["rounds"])
        assert copying["readings"]["strict"] and copying["readings"]["laws needed at the top"] == height3["laws"]
        result[name] = {"representative": pattern, "labelled members": len(orbit(pattern)), "readouts": computed,
                        "groups with differing pairs": differing_groups(pattern), "archived faithful copying prefixes": sum(
                            row["prefixes faithful"] for row in copying["rounds"]
                        ), "exact first-layer and registered gate agree": True}
    return result


def audit_sampled_classes(limit):
    classes = read_json(STUDY_OUTPUT / "firstcover_bound_2000.json")["class table"]
    runs = read_json(STUDY_OUTPUT / "classcopy_strict_r2.json")["runs"]
    eight_slot = canon(EIGHT_SLOT)
    assert all(pattern_tuple(row["class"]) != eight_slot for row in classes)
    result = []
    for run in runs[:limit]:
        i = run["class index"]
        pattern = pattern_tuple(classes[i]["class"])
        assert faithful(pattern) and strict(pattern, BLOCKS)
        reading = tower_reading(pattern, 2)
        if run["rounds completed"] == 2:
            for key in ("top bound", "laws needed at the top", "strict"):
                assert reading[key] == run[key], (i, reading, run)
        result.append({
            "class index": i,
            "seeds": run["seeds"],
            "held slots": len({x for law in pattern for x in law}),
            "archived round 2 finished": run["rounds completed"] == 2,
            "archived first refusal": run["first refusal"],
            "round 2 reading for the full power": reading,
        })
    return result


def padded_example():
    # Such a priority ordering is in the support of the uniform-permutation weighting.
    order = EIGHT_SLOT[1:] + tuple(law for law in COVER_LAWS if law not in EIGHT_SLOT)
    endpoint, tests, refusals, _ = offered(order, "bound")
    assert endpoint == EIGHT_SLOT and tests == EIGHT_SLOT[1:] and not refusals
    assert connected(endpoint) and len(differing_groups(endpoint)) == 1
    assert compare_to_registered(endpoint, registered_reader())
    readings = [tower_reading(endpoint, h) for h in (1, 2, 3)]
    assert all(row["strict"] for row in readings)
    return {"representative": canon(endpoint), "labelled members": len(orbit(endpoint)), "readouts": readings,
            "priority prefix sufficient for W_offer bound": tests, "refusals with those priorities": len(refusals),
            "in sampled W_offer class table": False,
            "number of held slots in first cover": 8,
            "whole power growth justification": "The base is faithful and connected by shared distinctions. For a group without a differing pair, the slot words of the other two groups determine each law at every height, permitting an assignment that breaks exactly one law."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=lambda path: HERE / path)
    args = parser.parse_args()
    start = time.monotonic()
    result = {
        "direct four- and five-law counts": small_census(1000 if args.pilot else None),
        "four named nine-slot classes": audit_catalogue(1 if args.pilot else None),
        "offered strict class readings": audit_sampled_classes(3 if args.pilot else None),
        "eight-slot example under supplied free readings": padded_example(),
    }
    result["resource use"] = {"seconds": round(time.monotonic() - start, 3),
                              "maximum resident memory KiB": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    if args.output is None:
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        with args.output.open("x") as file:
            json.dump(result, file, indent=2, sort_keys=True)
            file.write("\n")


if __name__ == "__main__":
    main()
