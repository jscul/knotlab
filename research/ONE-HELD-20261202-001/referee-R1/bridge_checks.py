"""Check the recorded held-pair routes and their strictness controls.

Stages, pair legality, exact projections and deletion tests are separate from
the producers. The registered reader is used only where explicitly counted.
"""

import argparse
from collections import Counter, defaultdict, deque
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
from resource import RUSAGE_SELF, getrusage
import sys
from time import perf_counter

from pysat.solvers import MapleChrono


STUDY = Path(__file__).resolve().parents[1]
RESEARCH = STUDY.parent
REGISTERED = (
    RESEARCH.parent / "experiments" / "KNOTS-ALONE-20261111-001A"
    / "KNOTS-ALONE-20261111-001A-E001_knots_alone_census"
)
REGISTERED_SHA256 = "aee9a2eda0907064b89eae4fe4badddb22b80fecb62bd91d5a5fa448397010de"
assert sha256((REGISTERED / "knots_alone.py").read_bytes()).hexdigest() == REGISTERED_SHA256
sys.path.insert(0, str(REGISTERED))
from knots_alone import LAWS, read_law_sat


def norm(knots):
    return [tuple(sorted(knot)) for knot in knots]


def p6_tower(height):
    words = list(product(range(3), repeat=height))
    numbers = {word: index for index, word in enumerate(words)}
    size = len(words)
    return sorted(
        (index, size + index, 2 * size + numbers[word])
        for index, p in enumerate(words)
        for word in product(*((value, (value + 1) % 3) for value in p))
    )


def pair_components(knots):
    members = defaultdict(set)
    for knot in knots:
        for pair in combinations(knot, 2):
            members[pair].add(knot)
    unseen = set(knots)
    sizes = []
    while unseen:
        reachable = [unseen.pop()]
        for knot in reachable:
            for pair in combinations(knot, 2):
                additions = members[pair] & unseen
                reachable.extend(additions)
                unseen.difference_update(additions)
        sizes.append(len(reachable))
    return dict(sorted(Counter(sizes).items()))


def pair_history(order, supplied=1):
    held = set()
    pairs = set()
    illegal = []
    widths = []
    for size, knot in enumerate(order, start=1):
        knot_pairs = set(combinations(knot, 2))
        if size > supplied and not (knot_pairs & pairs):
            illegal.append(size)
        pairs.update(knot_pairs)
        held.update(knot)
        widths.append(len(held))
    return {
        "supplied": supplied,
        "births": len(order) - supplied,
        "duplicate_knots": len(order) - len(set(order)),
        "illegal_births": illegal,
        "prefix_widths": widths,
    }


def constructed_order(tower, outside_per_move):
    by_a = defaultdict(dict)
    by_c = defaultdict(set)
    for a, b, c in tower:
        by_a[a][c] = (a, b, c)
        by_c[c].add(a)
    root = max(by_a)
    order = list(by_a[root].values())
    visited = {root}
    parts = deque([root])
    next_distinction = max(by_c) + 1
    while parts:
        carrier = parts.popleft()
        for c in reversed(by_a[carrier]):
            for a in sorted(by_c[c] - visited, reverse=True):
                crossing = by_a[a][c]
                if outside_per_move == 1:
                    order.append(tuple(sorted((carrier, c, a))))
                else:
                    order.append((carrier, c, next_distinction))
                    order.append((a, c, next_distinction))
                    next_distinction += 1
                order.append(crossing)
                order.extend(knot for knot in by_a[a].values() if knot != crossing)
                parts.append(a)
                visited.add(a)
    assert visited == set(by_a)
    return order


def nae_clauses(knots):
    for knot in knots:
        yield [value + 1 for value in knot]
        yield [-value - 1 for value in knot]


def fixes(support, word):
    return [v + 1 if b else -v - 1 for v, b in zip(support, word)]


def registered(knots):
    names = {v: i for i, v in enumerate(sorted(set().union(*map(set, knots))))}
    relabelled = [tuple(names[v] for v in knot) for knot in knots]
    return read_law_sat(len(names), sorted(relabelled), LAWS["NAE"])


def exact_read(knots):
    """Test support projections directly, using global complementation."""
    variables = sorted(set().union(*map(set, knots)))
    imposed = set(knots)
    pairs = list(combinations(variables, 2))
    triples = list(combinations(variables, 3))
    with MapleChrono(bootstrap_with=nae_clauses(knots)) as solver:
        if not solver.solve():
            return {"faithful": False, "allowed": False}
        tied = {
            pair for pair in pairs
            if any(not solver.solve(assumptions=fixes(pair, (0, b))) for b in (0, 1))
        }
        extra = []
        own_deviations = []
        checked = 0
        for support in triples:
            if tied and any(pair in tied for pair in combinations(support, 2)):
                if support in imposed:
                    own_deviations.append({"support": support, "has_tied_pair": True})
                continue
            checked += 1
            missing = [
                "0" + str(b) + str(c) for b, c in product((0, 1), repeat=2)
                if not solver.solve(assumptions=fixes(support, (0, b, c)))
            ]
            if support in imposed and missing != ["000"]:
                own_deviations.append({"support": support, "missing_up_to_complement": missing})
            if support not in imposed and missing:
                extra.append({"support": support, "missing_up_to_complement": missing})
    return {
        "distinctions": len(variables),
        "faithful": not (tied or extra or own_deviations),
        "allowed": True,
        "pairs_tested_up_to_complement": len(pairs),
        "triples_tested_up_to_complement": checked,
        "tied_pairs": sorted(tied),
        "extra_bonds": extra,
        "listed_supports_with_other_reading": own_deviations,
    }


def encoded_majorities(n, core):
    clauses = []
    level = tuple(range(core))
    levels = [level]
    while len(level) > 3:
        next_level = []
        for j in range(0, len(level), 3):
            inputs = level[j:j + 3]
            output = n + len(next_level)
            for word in product((0, 1), repeat=3):
                expected = output + 1 if sum(word) >= 2 else -output - 1
                clauses.append([-literal for literal in fixes(inputs, word)] + [expected])
            next_level.append(output)
        n += len(next_level)
        level = tuple(next_level)
        levels.append(level)
    return clauses, levels


def top_read(knots, core, upper_layers):
    majority, levels = encoded_majorities(max(max(knot) for knot in knots) + 1, core)
    top = levels[-1]
    with MapleChrono(bootstrap_with=[*nae_clauses(knots), *majority]) as solver:
        words = ["".join(map(str, word)) for word in product((0, 1), repeat=3)
                 if solver.solve(assumptions=fixes(top, word))]
        layer_counts = []
        for level, crossings in zip(levels[1:-1], upper_layers, strict=True):
            exact = 0
            for crossing in crossings:
                support = [level[b] for b in crossing]
                present = [solver.solve(assumptions=fixes(support, (0, b, c)))
                           for b, c in product((0, 1), repeat=2)]
                exact += present == [False, True, True, True]
            layer_counts.append({"tested": len(crossings), "exact_nae": exact})
    raw_deletions = []
    top_deletions = []
    for index, knot in enumerate(knots):
        remainder = knots[:index] + knots[index + 1:]
        with MapleChrono(bootstrap_with=[*nae_clauses(remainder), *majority]) as solver:
            if solver.solve(assumptions=fixes(knot, (0, 0, 0))):
                raw_deletions.append(index)
            if solver.solve(assumptions=fixes(top, (0, 0, 0))):
                top_deletions.append(index)
    return {
        "top_words": words,
        "crossings_by_layer": layer_counts,
        "raw_deletions_allowing_000": raw_deletions,
        "top_deletions_allowing_000": top_deletions,
    }


def gate_replay_indices(order, width, supplied=1):
    if len(order) <= 60:
        return list(range(supplied, len(order) + 1))
    # The full-stage projection and deletion checks cover every prefix. Call
    # the registered reader on positions around the study's change of reader.
    boundary = sum(value <= 100 for value in width)
    return sorted({supplied, len(order) // 2, boundary, boundary + 1, len(order)} - {0, len(order) + 1})


def replay(order, core, upper_layers, supplied=1, gate=True):
    history = pair_history(order, supplied=supplied)
    widths = history.pop("prefix_widths")
    full = exact_read(order)
    projection = top_read(order, core, upper_layers)
    raw_deletions = projection.pop("raw_deletions_allowing_000")
    top_deletions = projection.pop("top_deletions_allowing_000")
    # Every word allowed at the full stage survives all deletions. Each
    # missing law is free in a prefix since its two equal words are possible
    # on deleting it alone and its six unequal words extend at the full stage.
    certified = full["faithful"] and len(raw_deletions) == len(order)
    direct = gate_replay_indices(order, widths, supplied) if gate else []
    direct_failures = [size for size in direct if not registered(order[:size]).get("faithful")]
    return {
        **history,
        "knots": len(order),
        "full_exact_read": full,
        **projection,
        "top_needed": len(top_deletions),
        "raw_deletions_allowing_000": len(raw_deletions),
        "prefixes_certified_by_projection_and_deletions": len(order) - supplied + 1 if certified else 0,
        "registered_reader_direct_prefixes": direct,
        "registered_reader_direct_failures": direct_failures,
    }, top_deletions, widths


def bridge_check(height, source=True):
    tower = p6_tower(height)
    core = 3 ** (height + 1)
    upper_layers = [p6_tower(layer) for layer in reversed(range(1, height))]
    constructions = {
        "independent_two_outside_knots": constructed_order(tower, 2),
        "independent_one_outside_knot": constructed_order(tower, 1),
    }
    original = None
    if source:
        saved = "bridges.json" if height == 2 else "bridges_h3.json"
        original = json.loads((STUDY / "out" / saved).read_text())
        constructions["recorded_two_outside_knots"] = norm(original["bridged order"])
    outcomes = {"components_by_size": pair_components(tower), "tower_laws": len(tower)}
    for name, order in constructions.items():
        start = perf_counter()
        result, needed, widths = replay(order, core, upper_layers, gate=name != "independent_two_outside_knots")
        tower_set = set(tower)
        assert tower_set <= set(order)
        outside = set(order) - tower_set
        result.update({
            "outside_knots": len(outside),
            "outside_knots_needed_at_top": sum(order[i] in outside for i in needed),
            "tower_knots_needed_at_top": sum(order[i] in tower_set for i in needed),
        })
        if name == "recorded_two_outside_knots":
            registered_count = sum(value <= 100 for value in widths)
            result["recorded_reader_split"] = {"registered": registered_count, "exact_other": len(widths) - registered_count}
            reported = original["bridges"]
            assert reported["knots"] == len(order)
            assert reported["prefixes"] == len(order)
            assert reported["laws of P6^2 among them"] == len(tower)
            assert reported["outside knots"] == len(outside)
            assert reported["illegal held-pair births"] == result["illegal_births"]
            assert reported["prefixes faithful (registered gate)"] == result["prefixes_certified_by_projection_and_deletions"]
            assert reported["outside knots needed at the top"] == result["outside_knots_needed_at_top"]
            assert reported["tower laws needed at the top"] == result["tower_knots_needed_at_top"]
            bound = {"000", "111"}.isdisjoint(result["top_words"])
            assert reported["top bound"] == bound
            assert reported["strict (every knot needed at the top)"] == (bound and len(needed) == len(order))
        else:
            result["order"] = order
        result["seconds"] = round(perf_counter() - start, 4)
        outcomes[name] = result
    return outcomes


def prior_carriers():
    records = RESEARCH / "TWO-STACK-20261130-001" / "referee-R1" / "growth_reach.json"
    rows = json.loads(records.read_text())["variants"]
    original = json.loads((STUDY / "out" / "bridges.json").read_text())["carriers"]
    results = {}
    p6 = p6_tower(1)
    for key, data in rows.items():
        growth = data["growth"]
        order = norm(growth["initial"] + growth["proposed_order"])
        result, _, _ = replay(order, 27, [p6], supplied=len(growth["initial"]), gate=key == "six")
        result["registered_full_stage"] = registered(order)
        reading = result["full_exact_read"]
        assert reading["faithful"] == original[key]["faithful (exact reader)"] == growth["raw_faithful"]
        assert result["registered_full_stage"]["faithful"] == reading["faithful"]
        assert len(reading["extra_bonds"]) == original[key]["implied relations of the knot shape on no knot"]
        assert all(extra["missing_up_to_complement"] == ["000"] for extra in reading["extra_bonds"])
        result["components_by_size"] = pair_components(order)
        if key == "six":
            assert set(order) == set(p6_tower(2))
        results[key] = result
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--height", type=int, choices=(1, 2, 3), action="append", default=[])
    parser.add_argument("--controls", action="store_true")
    args = parser.parse_args()
    start = perf_counter()
    results = {"heights": {height: bridge_check(height, source=height != 1) for height in args.height}}
    if args.controls:
        results["two_stack"] = prior_carriers()
    results["seconds"] = round(perf_counter() - start, 4)
    results["max_resident_kib"] = getrusage(RUSAGE_SELF).ru_maxrss
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
