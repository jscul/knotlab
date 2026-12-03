"""Independently reconstruct and replay the saved rule-A thinning runs.

Run from the repository root with the project virtual environment. The pilot
uses the row with the most saved drops in each configuration. The full run
uses the same checks, in configuration order and then rotation-class order.
"""

import argparse
import json
import os
import random
import resource
from collections import Counter, defaultdict
from functools import cache
from itertools import combinations, product
from pathlib import Path
from time import perf_counter

from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
RAW = HERE.parent / "out"
CONFIGURATIONS = (("one", "name"), ("one", 1), ("class", "name"))
FIRST = tuple((i, i, (i + step) % 3) for i in range(3) for step in range(2))
SEVEN = ((0, 0, 1), (0, 1, 2), (0, 2, 1), (0, 2, 2), (1, 1, 0), (1, 1, 2), (2, 2, 2))
LAYER1 = tuple(tuple(x + 3 * g for g, x in enumerate(knot)) for knot in FIRST)


def child(parent, slots):
    return tuple(3 * x + slot for x, slot in zip(parent, slots))


def tied_layer():
    knots = set()
    for parent, digits in zip(LAYER1, FIRST):
        i = digits[0]
        if digits[-1] != i:
            knots.update(child(parent, slots) for slots in SEVEN)
            continue
        knots.update(child(parent, slots) for slots in FIRST if slots != (0, 0, 0))
        other_first = (i - 1) % 3
        for middle, last in product((1, 2), repeat=2):
            knots.add(child((other_first, *parent[1:]), (0, middle, last)))
    return tuple(sorted(knots))


LAYER2 = tied_layer()


def rotate(knot):
    return tuple(9 * (x // 9) + (x + 3) % 9 for x in knot)


def rotation_classes():
    unseen = set(LAYER2)
    while unseen:
        representative = min(unseen)
        orbit = representative, rotate(representative), rotate(rotate(representative))
        assert len(set(orbit)) == 3 and rotate(orbit[-1]) == representative
        unseen.difference_update(orbit)
        yield orbit


ORBITS = tuple(rotation_classes())
assert len(LAYER2) == 48 and len(ORBITS) == 16


def lay(special):
    covers = {parent: SEVEN if parent in special else FIRST for parent in LAYER2}
    return tuple(sorted(child(parent, slots) for parent, cover in covers.items() for slots in cover))


@cache
def local_cover_binds(slots):
    # To make the three block readings all zero, each has no 1 or a single 1.
    # Complementation gives the same test for the all-one word.
    return not any(
        all(0 < sum(x == y for x, y in zip(knot, ones)) < 3 for knot in slots)
        for ones in product((None, 0, 1, 2), repeat=3)
    )


def not_all_equal(triple):
    return [list(triple), [-x for x in triple]]


class StageReader:
    def __init__(self, knots, queries):
        self.knots = knots
        self.queries = queries
        self.readings = {3: tuple(range(1, 82))}
        self.covers = defaultdict(list)
        clauses = []
        next_variable = 82
        for layer in (2, 1, 0):
            previous = self.readings[layer + 1]
            outputs = []
            for start in range(0, len(previous), 3):
                inputs = previous[start : start + 3]
                outputs.append(next_variable)
                for word in product((False, True), repeat=3):
                    exclude_word = [-x if value else x for x, value in zip(inputs, word)]
                    output_literal = next_variable if sum(word) >= 2 else -next_variable
                    clauses.append([*exclude_word, output_literal])
                next_variable += 1
            self.readings[layer] = tuple(outputs)

        self.selectors = tuple(range(next_variable, next_variable + len(knots)))
        for i, knot in enumerate(knots):
            parent = tuple(x // 3 for x in knot)
            self.covers[parent].append((i, tuple(x % 3 for x in knot)))
            for clause in not_all_equal(tuple(x + 1 for x in knot)):
                clauses.append([-self.selectors[i], *clause])
        self.solver = Solver(bootstrap_with=clauses)

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.solver.delete()

    def active(self, live):
        return [a if i in live else -a for i, a in enumerate(self.selectors)]

    def permits_equal(self, active, layer, triple, query):
        # Every constraint is invariant under complementing all distinctions
        # and readings, so a single polarity covers both all-equal words.
        self.queries[query] += 1
        literals = [-self.readings[layer][x] for x in triple]
        return self.solver.solve(assumptions=active + literals)

    def needed(self, live, were_needed=()):
        # A witness that needed a knot still works after other knots go.
        # The caller supplies only needs read on a superset of this stage.
        active = self.active(live)
        needed = live.intersection(were_needed)
        for i in sorted(live - needed):
            active[i] = -active[i]
            if self.permits_equal(active, 0, (0, 1, 2), "top after deletion"):
                needed.add(i)
            active[i] = -active[i]
        return needed

    def unbound_crossings(self, live, layer, active=None, first_only=False, own=None):
        active = self.active(live) if active is None else active
        if layer == 2:
            roster = LAYER2 if own is None else (own, *(k for k in LAYER2 if k != own))
        else:
            roster = LAYER1
        unbound = []
        for crossing in roster:
            if layer == 2:
                slots = tuple(p for i, p in self.covers[crossing] if i in live)
                if local_cover_binds(slots):
                    self.queries["layer-2 local certificates"] += 1
                    continue
            if self.permits_equal(active, layer, crossing, f"layer-{layer} crossing"):
                unbound.append(crossing)
                if first_only:
                    break
        return unbound


def gate(knots, queries):
    """Test all projections by constant-group witnesses and SAT.

    Opposite constant groups extend arbitrary pair words and arbitrary triple
    words on at most two groups. Nonconstant words using all three groups have
    constant-group witnesses. For an unwritten triple with an unheld pair,
    make the third group 0 and both groups of the pair 1 except those two
    members. This realizes the all-zero word. Thus only unwritten triples
    with all three pairs held need queries.
    """
    written = set(knots)
    held_pairs = {pair for knot in knots for pair in combinations(knot, 2)}
    thirds = sorted({c for _, _, c in knots})
    assert all(tuple(x // 27 for x in knot) == (0, 1, 2) for knot in knots)
    extras = []
    clauses = [clause for knot in knots for clause in not_all_equal(tuple(x + 1 for x in knot))]
    with Solver(bootstrap_with=clauses) as solver:
        for a, b in sorted(held_pairs):
            if a >= 27 or b >= 54:
                continue
            for c in thirds:
                if (a, b, c) in written or (a, c) not in held_pairs or (b, c) not in held_pairs:
                    continue
                queries["gate"] += 1
                if not solver.solve(assumptions=[-a - 1, -b - 1, -c - 1]):
                    extras.append((a, b, c))
    return extras


def piece_sizes(knots):
    sharing = defaultdict(list)
    for i, knot in enumerate(knots):
        for pair in combinations(knot, 2):
            sharing[pair].append(i)
    unseen = set(range(len(knots)))
    sizes = []
    while unseen:
        todo = [unseen.pop()]
        size = 0
        while todo:
            knot = knots[todo.pop()]
            size += 1
            for pair in combinations(knot, 2):
                for neighbor in sharing.pop(pair, ()):
                    if neighbor in unseen:
                        unseen.remove(neighbor)
                        todo.append(neighbor)
        sizes.append(size)
    return sorted(sizes, reverse=True)


def simulate(knots, special, order, queries):
    rng = None if order == "name" else random.Random(order)
    live = set(range(len(knots)))
    needed = set()
    drops = []
    with StageReader(knots, queries) as reader:
        initial_bound = not reader.permits_equal(reader.active(live), 0, (0, 1, 2), "top")
        assert initial_bound
        while True:
            needed = reader.needed(live, needed)
            spare = sorted(live - needed)
            if not spare:
                return live, drops, "strict"
            candidates = spare if rng is None else rng.sample(spare, len(spare))
            for i in candidates:
                survivor = live - {i}
                active = reader.active(survivor)
                knot = knots[i]
                parent = tuple(x // 3 for x in knot)
                if reader.unbound_crossings(survivor, 2, active, first_only=True, own=parent):
                    continue
                if reader.unbound_crossings(survivor, 1, active, first_only=True):
                    continue
                if not reader.permits_equal(active, 3, knot, "forced"):
                    continue
                drops.append({
                    "dropped": list(knot),
                    "from the seven-knot cover": parent in special,
                    "spare before": len(spare),
                })
                live = survivor
                break
            else:
                return live, drops, f"stuck with {len(spare)} spare"


def read_endpoint(knots, queries):
    live = set(range(len(knots)))
    spare_details = []
    with StageReader(knots, queries) as reader:
        bound = not reader.permits_equal(reader.active(live), 0, (0, 1, 2), "top")
        needed = reader.needed(live) if bound else None
        unbound = {layer: reader.unbound_crossings(live, layer) for layer in (1, 2)}
        strict = bound and len(needed) == len(knots) and not any(unbound.values())
        for i in sorted(live - needed) if bound else ():
            survivor = live - {i}
            active = reader.active(survivor)
            knot = knots[i]
            parent = tuple(x // 3 for x in knot)
            layer1 = reader.unbound_crossings(survivor, 1, active)
            layer2 = reader.unbound_crossings(survivor, 2, active)
            spare_details.append({
                "knot": knot,
                "own layer-2 crossing": parent,
                "own layer-2 crossing freed": parent in layer2,
                "layer-1 crossings freed": layer1,
                "layer-2 crossings freed": layer2,
                "forced": not reader.permits_equal(active, 3, knot, "forced"),
            })
    pieces = piece_sizes(knots)
    extras = gate(knots, queries)
    return {
        "strict": strict,
        "knots needed": len(needed) if needed is not None else None,
        "crossings bound": {
            str(layer): f"{len(roster) - len(unbound[layer])}/{len(roster)}"
            for layer, roster in ((1, LAYER1), (2, LAYER2))
        },
        "shared-pair components": len(pieces),
        "gate": not extras,
    }, spare_details, pieces, extras, bound


def saved_endpoint(knots, drops):
    surviving = set(knots)
    for drop in drops:
        surviving.remove(tuple(drop["dropped"]))
    return tuple(knot for knot in knots if knot in surviving)


def differences(replay, raw, path=()):
    if isinstance(replay, dict) and isinstance(raw, dict) and replay.keys() == raw.keys():
        for key in replay:
            yield from differences(replay[key], raw[key], (*path, key))
    elif isinstance(replay, list) and isinstance(raw, list) and len(replay) == len(raw):
        for i, (actual, original) in enumerate(zip(replay, raw)):
            yield from differences(actual, original, (*path, i))
    elif replay != raw or type(replay) is not type(raw):
        yield {"path": list(path), "replayed": replay, "raw": raw}


def replay_case(mode, order, orbit, raw):
    start = perf_counter()
    queries = Counter()
    special = orbit[:1] if mode == "one" else orbit
    knots = lay(special)
    initial_extras = gate(knots, queries)
    simulation_start = perf_counter()
    live, drops, end = simulate(knots, special, order, queries)
    simulation_end = perf_counter()
    ending = tuple(knots[i] for i in sorted(live))
    saved_errors = []
    try:
        saved = saved_endpoint(knots, raw["drops"])
    except KeyError as error:
        saved = None
        saved_errors.append(f"Unknown or repeated saved drop {error.args[0]}")
    reading, spare, pieces, extras, top_bound = read_endpoint(ending, queries)
    if saved is not None and saved != ending:
        saved_reading, *_ = read_endpoint(saved, queries)
        saved_errors.extend(differences(saved_reading, {key: raw[key] for key in reading}))
    num_special_drops = sum(step["from the seven-knot cover"] for step in drops)
    replay = {
        "special": [list(knot) for knot in special],
        "end": end,
        "knots before": len(knots),
        "knots after": len(ending),
        "dropped from the seven-knot cover(s)": num_special_drops,
        "dropped from first covers": len(drops) - num_special_drops,
        "drops": drops,
        **reading,
    }
    return {
        "replayed row": replay,
        "raw differences": list(differences(replay, raw)),
        "saved endpoint matches": saved == ending,
        "saved endpoint errors": saved_errors,
        "initial gate extras": initial_extras,
        "endpoint gate extras": extras,
        "top bound at endpoint": top_bound,
        "piece sizes": pieces,
        "spare knots": spare,
        "queries": dict(queries),
        "seconds": {
            "construction and initial gate": round(simulation_start - start, 5),
            "thinning choices": round(simulation_end - simulation_start, 5),
            "endpoint readings and why": round(perf_counter() - simulation_end, 5),
        },
    }


def why_cases(cases):
    reasons = Counter()
    crossing_types = Counter()
    for case in cases:
        for detail in case["spare knots"]:
            first = detail["layer-1 crossings freed"]
            second = detail["layer-2 crossings freed"]
            releases = "frees a crossing" if first or second else "keeps every crossing"
            forced = "forced" if detail["forced"] else "not forced"
            reasons[f"{releases}, {forced}"] += 1
            own = detail["own layer-2 crossing freed"]
            key = "own layer-2 crossing" if own else "no own layer-2 crossing"
            if len(second) > int(own):
                key += " + other layer-2 crossing"
            if first:
                key += " + layer-1 crossing"
            crossing_types[key] += 1
    return dict(reasons), dict(crossing_types)


def compare_orders(results):
    name = results["thin_one_name.json"]["cases"]
    seed = results["thin_one_1.json"]["cases"]
    comparison = []
    for index in sorted(name.keys() & seed.keys()):
        a, b = name[index]["replayed row"], seed[index]["replayed row"]
        da = {tuple(step["dropped"]) for step in a["drops"]}
        db = {tuple(step["dropped"]) for step in b["drops"]}
        if a["drops"] != b["drops"]:
            comparison.append({
                "special": a["special"],
                "endings differ": da != db,
                "name only drops": sorted(da - db),
                "seed only drops": sorted(db - da),
                "spare counts": [len(name[index]["spare knots"]), len(seed[index]["spare knots"])],
                "drop counts": [len(da), len(db)],
                "top-needed counts": [a["knots needed"], b["knots needed"]],
            })
    return comparison


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--limit", type=int)
    args = parser.parse_args()
    start = perf_counter()
    results = {}
    completed = 0
    raw_why = json.loads((RAW / "why.json").read_text())
    coverage_errors = []
    for mode, order in CONFIGURATIONS:
        filename = f"thin_{mode}_{order}.json"
        raw = json.loads((RAW / filename).read_text())
        if raw.keys() != {"mode", "order", "rows"} or raw["mode"] != mode or raw["order"] != order:
            coverage_errors.append(f"Wrong configuration metadata in {filename}")
        if len(raw["rows"]) != len(ORBITS):
            coverage_errors.append(f"Wrong number of saved rows in {filename}")
        indices = range(len(ORBITS))
        if args.pilot:
            indices = [max(indices, key=lambda i: len(raw["rows"][i]["drops"]))]
        cases = {}
        for i in indices:
            if args.limit is not None and completed >= args.limit:
                break
            case = replay_case(mode, order, ORBITS[i], raw["rows"][i])
            cases[i] = case
            completed += 1
            print(json.dumps({
                "file": filename,
                "case": i,
                "special": case["replayed row"]["special"],
                "differences": len(case["raw differences"]),
                "saved endpoint matches": case["saved endpoint matches"],
                "seconds": case["seconds"],
                "queries": case["queries"],
            }), flush=True)
        why, crossings = why_cases(cases.values())
        results[filename] = {
            "cases checked": len(cases),
            "cases not run": sorted(set(range(len(ORBITS))) - cases.keys()),
            "why": why,
            "why matches": why == raw_why.get(filename) if len(cases) == len(ORBITS) else None,
            "crossing types": crossings,
            "cases": cases,
        }
    if results.keys() != raw_why.keys():
        coverage_errors.append("Wrong configuration keys in why.json")
    order_comparison = compare_orders(results)
    all_cases = [case for result in results.values() for case in result["cases"].values()]
    why_total, crossing_types_total = why_cases(all_cases)
    report = {
        "raw coverage errors": coverage_errors,
        "cases checked": completed,
        "cases not run": 48 - completed,
        "replay rows matching every raw field": sum(not case["raw differences"] for case in all_cases),
        "saved endpoint sets matching the fresh runs": sum(
            case["saved endpoint matches"] for case in all_cases
        ),
        "why total": why_total,
        "crossing types total": crossing_types_total,
        "two-order comparisons with different drop histories": order_comparison,
        "different endpoint sets between the two orders": sum(x["endings differ"] for x in order_comparison),
        "different spare counts between the two orders": sum(
            x["spare counts"][0] != x["spare counts"][1] for x in order_comparison
        ),
        "runs": results,
        "wall seconds": round(perf_counter() - start, 5),
        "peak resident KiB": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "address space limit bytes": resource.getrlimit(resource.RLIMIT_AS)[0],
        "OMP_NUM_THREADS": os.environ.get("OMP_NUM_THREADS"),
    }
    if args.pilot:
        print(json.dumps({key: value for key, value in report.items() if key != "runs"}), flush=True)
    else:
        (HERE / "replay_counts.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
