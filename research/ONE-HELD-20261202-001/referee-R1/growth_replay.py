"""Independent replay of faithful births in towers of three-group laws."""

import argparse
from collections import Counter, defaultdict, deque
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import random
import resource
import sys
import time

from pysat.solvers import Lingeling


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STUDY_OUTPUT = HERE.parent / "out"
READER = (
    ROOT / "experiments/KNOTS-ALONE-20261111-001A"
    / "KNOTS-ALONE-20261111-001A-E001_knots_alone_census/knots_alone.py"
)
READER_HASH = "aee9a2eda0907064b89eae4fe4badddb22b80fecb62bd91d5a5fa448397010de"
assert sha256(READER.read_bytes()).hexdigest() == READER_HASH
sys.path.insert(0, str(READER.parent))
from knots_alone import LAWS, read_law_sat


P6 = tuple((i, 3 + i, 6 + (i + shift) % 3) for shift in (0, 1) for i in range(3))
T7 = ((0, 3, 6), (0, 3, 8), (0, 4, 8), (1, 4, 7), (2, 4, 7), (2, 4, 8), (2, 5, 8))
PATTERNS = {
    "P6": P6,
    "P6-0": P6[1:],
    "P6-3": P6[:3] + P6[4:],
    "T7": T7,
}


def tower(pattern, height):
    """Extend the words by adding one pattern law at their last position."""
    local = [(a, b - 3, c - 6) for a, b, c in pattern]
    words = [(0, 0, 0)]
    for _ in range(height):
        words = [(3 * a + x, 3 * b + y, 3 * c + z)
                 for a, b, c in words for x, y, z in local]
    size = 3 ** height
    return [(a, b + size, c + 2 * size) for a, b, c in words]


def proposal_keys(laws, width):
    keys = [tuple(combinations(knot, width)) for knot in laws]
    holders = defaultdict(list)
    for index, subsets in enumerate(keys):
        for subset in subsets:
            holders[subset].append(index)
    return keys, holders


def breadth_first(keys, holders, founder):
    pending = deque([founder])
    discovered = {founder}
    order = []
    while pending:
        current = pending.popleft()
        order.append(current)
        neighbors = {other for key in keys[current] for other in holders[key]}
        following = sorted(neighbors - discovered)
        pending.extend(following)
        discovered.update(following)
    return order


def random_order(keys, holders, seed):
    rng = random.Random(seed)
    order = [0]
    pending = set(range(1, len(keys)))
    eligible = set()
    while pending:
        eligible.update(other for key in keys[order[-1]]
                        for other in holders[key] if other in pending)
        choice = rng.choice(sorted(eligible))
        pending.remove(choice)
        eligible.remove(choice)
        order.append(choice)
    return order


def numbered(laws, order, width):
    """Allocate consecutive names at births, then check legality on those names."""
    names = {}
    sequence = []
    for index in order:
        for distinction in laws[index]:
            if distinction not in names:
                names[distinction] = len(names)
        sequence.append(tuple(sorted(names[x] for x in laws[index])))
    assert sequence[0] == (0, 1, 2)
    old_names = set(sequence[0])
    held = set(combinations(sequence[0], width))
    deposited = {sequence[0]}
    failures = []
    for position, knot in enumerate(sequence[1:], 2):
        fresh = sorted(set(knot) - old_names)
        subsets = set(combinations(knot, width))
        if (knot in deposited or not (subsets & held)
                or fresh != list(range(len(old_names), len(old_names) + len(fresh)))):
            failures.append(position)
        held.update(subsets)
        old_names.update(knot)
        deposited.add(knot)
    return sequence, failures


def registered(sequence, length):
    prefix = sequence[:length]
    distinctions = 1 + max(max(knot) for knot in prefix)
    start = time.perf_counter()
    result = read_law_sat(distinctions, sorted(prefix), LAWS["NAE"])
    return {"prefix": length, "distinctions": distinctions, **result,
            "seconds": round(time.perf_counter() - start, 4)}


def nae_clauses(laws):
    return [tuple(sign * (x + 1) for x in knot) for knot in laws for sign in (1, -1)]


def three_group_read(laws, side):
    """Exact independent faithfulness check on the distinctions held by these laws.

    Opposite constants in two groups leave the third arbitrary. This witnesses
    every pair word and all triple words except equal words across three groups.
    If a pair of a cross-group triple is absent, give zero to the whole third
    group and the marked pair, and one to the rest: every law is unequal. Only
    triples holding all three pairs can require queries for the equal words.
    Global complement gives the other equal word.
    """
    by_a = defaultdict(set)
    by_b = defaultdict(set)
    present = set(laws)
    pairs_ab = set()
    for a, b, c in laws:
        assert 0 <= a < side <= b < 2 * side <= c < 3 * side
        pairs_ab.add((a, b))
        by_a[a].add(c)
        by_b[b].add(c)
    covered_triples = {(a, b, c) for a, b in pairs_ab for c in by_a[a] & by_b[b]}
    assert present <= covered_triples
    candidates = sorted(covered_triples - present)
    extra = []
    with Lingeling(bootstrap_with=nae_clauses(laws)) as solver:
        for t in candidates:
            if not solver.solve(assumptions=[-(x + 1) for x in t]):
                extra.append(t)
    group_sizes = [len({knot[i] for knot in laws}) for i in range(3)]
    cross_triples = group_sizes[0] * group_sizes[1] * group_sizes[2]
    return {"faithful": not extra, "cross_triples": cross_triples,
            "cross_triples_with_all_pairs_held": len(covered_triples),
            "omitted_triples_queried": len(candidates), "extra_bonds": extra}


def verify_p6_deletions(laws, side):
    """Find and verify a state falsifying each deleted law alone."""
    allowed_c = defaultdict(set)
    for a, b, c in laws:
        assert a + side == b
        allowed_c[a].add(c)
    for a, b, c in laws:
        witness = [0] * (3 * side)
        witness[side:2 * side] = [1] * side
        witness[b] = 0
        for other in allowed_c[a] - {c}:
            witness[other] = 1
        failures = [(x, y, z) for x, y, z in laws if witness[x] == witness[y] == witness[z]]
        assert failures == [(a, b, c)], ((a, b, c), failures)
    return len(laws)


def certified_prefixes(laws, order):
    """Count omitted laws in scope of each prefix, using verified deletion states."""
    masks = [sum(1 << x for x in knot) for knot in laws]
    distinct = 0
    held = set()
    counts = []
    for index in order:
        held.add(index)
        distinct |= masks[index]
        counts.append(sum(index not in held and mask & distinct == mask
                          for index, mask in enumerate(masks)))
    return {"passing_prefixes": len(order), "first_refusal": None,
            "prefixes_with_in_scope_omitted_laws": sum(count > 0 for count in counts),
            "in_scope_omitted_law_instances": sum(counts), "most_at_one_prefix": max(counts)}


def scan_prefixes(laws, order):
    """Query missing in-scope laws with an independently built incremental solver."""
    distinctions = set()
    pending = set(range(len(laws)))
    passed = 0
    with Lingeling() as solver:
        for index in order:
            birth = laws[index]
            pending.remove(index)
            distinctions.update(birth)
            for clause in nae_clauses([birth]):
                solver.add_clause(clause)
            forced = [missing for missing in sorted(pending) if set(laws[missing]) <= distinctions
                      and not solver.solve(assumptions=[-(x + 1) for x in laws[missing]])]
            if forced:
                return {"passing_prefixes": passed, "first_refusal": passed + 1,
                        "proposed_law": birth, "forced_law_indices": forced,
                        "forced_laws": [laws[missing] for missing in forced]}
            passed += 1
    return {"passing_prefixes": passed, "first_refusal": None}


def forced_deletions(laws):
    """Test if each law is implied by the remaining set."""
    latest_name = max(max(law) for law in laws) + 1
    switches = [latest_name + 1 + i for i in range(len(laws))]
    declared = [(-switch, *clause) for switch, knot in zip(switches, laws)
                for clause in nae_clauses([knot])]
    with Lingeling(bootstrap_with=declared) as solver:
        implied = []
        for i, knot in enumerate(laws):
            use = switches[:i] + [-switches[i]] + switches[i + 1:]
            if not solver.solve(assumptions=use + [-(x + 1) for x in knot]):
                implied.append(i)
    return implied


def deletion_control_readings(laws, pattern, height):
    """Read the top and each designated crossing after iterating majority."""
    nodes = list(range(1, 1 + 3 ** (height + 1)))
    next_output = nodes[-1] + 1
    clauses = nae_clauses(laws)
    layers = [nodes]
    for _ in range(height):
        readings = []
        for first in range(0, len(nodes), 3):
            for x, y in combinations(nodes[first:first + 3], 2):
                clauses.extend([(-x, -y, next_output), (x, y, -next_output)])
            readings.append(next_output)
            next_output += 1
        nodes = readings
        layers.append(readings)

    def count_words(solver, watched):
        return sum(solver.solve(assumptions=[v if bit else -v for v, bit in zip(watched, word)])
                   for word in product((0, 1), repeat=3))

    with Lingeling(bootstrap_with=clauses) as solver:
        top_words = count_words(solver, layers[-1])
        crossings = []
        for layer in range(1, height):
            counts = Counter(count_words(solver, [layers[layer][x] for x in knot])
                             for knot in tower(pattern, height - layer))
            crossings.append({"layer": layer, "crossing_count_by_allowed_words": dict(counts)})
    return {"top_words": top_words, "crossings": crossings}


def original_row(pattern, height):
    return json.loads((STUDY_OUTPUT / f"onedist_{pattern}_h{height}.json").read_text())


def check_order(laws, order, width, height, from_deletion_states, independent_only):
    sequence, illegal = numbered(laws, order, width)
    fast = certified_prefixes(laws, order) if from_deletion_states else scan_prefixes(laws, order)
    refusal = fast["first_refusal"]
    scheduled = range(1, refusal or len(order) + 1, 1 if height < 4 else 50)
    registered_rows = []
    independent_rows = []
    side = 3 ** height
    for k in scheduled:
        if not independent_only and (height < 4 or max(max(knot) for knot in sequence[:k]) < 100):
            registered_rows.append(registered(sequence, k))
        if height == 4 or independent_only:
            independent_rows.append({"prefix": k,
                                     **three_group_read([laws[i] for i in order[:k]], side)})
    # The original run ended registered checks one birth before the fast refusal.
    registered_refusal = registered(sequence, refusal) if refusal is not None else None
    independent_refusal = (three_group_read([laws[i] for i in order[:refusal]], side)
                           if refusal is not None else None)
    return {"proposal_reach_before_gate": len(order), "illegal_births": illegal,
            "fast": fast, "registered_rows": registered_rows, "independent_rows": independent_rows,
            "registered_refusal_check": registered_refusal, "independent_refusal_check": independent_refusal}


def stage_review(pattern, height, independent_only):
    laws = tower(PATTERNS[pattern], height)
    original = original_row(pattern, height)
    side = 3 ** height
    exact_whole = three_group_read(laws, side)
    assert exact_whole["faithful"] == original["faithful"]
    result = {"pattern": pattern, "height": height, "law_count": len(laws),
              "distinction_count": len({x for knot in laws for x in knot}),
              "independent_whole_stage": exact_whole, "proposals": {}}
    assert result["law_count"] == original["laws"]
    assert result["distinction_count"] == original["distinctions"]
    from_deletion_states = pattern != "T7"
    if from_deletion_states:
        result["verified_deletion_states"] = verify_p6_deletions(laws, side)
        assert original["laws forced by the others"] == 0
    else:
        forced = forced_deletions(laws)
        result["laws_forced_by_the_rest_of_the_tower"] = len(forced)
        result["forced_laws_forced_by_the_rest_of_that_set"] = (
            len(forced_deletions([laws[i] for i in forced])) if forced else 0)
        assert len(forced) == original["laws forced by the others"]

    for width, kind, original_order_key in [(1, "one held distinction", "one-distinction order"),
                                            (2, "a held pair", "pair order")]:
        keys, holders = proposal_keys(laws, width)
        order = breadth_first(keys, holders, 0)
        assert order == original[original_order_key]
        row = check_order(laws, order, width, height, from_deletion_states, independent_only)
        reference = original[kind]
        assert row["proposal_reach_before_gate"] == reference["laws reached by the proposal (breadth-first)"]
        assert not row["illegal_births"] and not reference["illegal births under the proposal"]
        assert row["fast"]["passing_prefixes"] == reference["prefixes passing the fast gate"]
        assert row["fast"]["first_refusal"] == reference["first prefix the fast gate refuses"]
        assert all(k["faithful"] for k in row["registered_rows"])
        assert all(k["faithful"] for k in row["independent_rows"])
        if height == 4 or independent_only:
            assert len(row["independent_rows"]) == reference["of which faithful"]
        else:
            assert len(row["registered_rows"]) == reference["of which faithful"]
        if row["registered_refusal_check"]:
            assert not row["registered_refusal_check"]["faithful"]
            assert not row["independent_refusal_check"]["faithful"]
        row["registered_passes"] = len(row["registered_rows"])
        row["independent_passes"] = len(row["independent_rows"])
        row["study_order_and_counts_match"] = True
        if width == 2:
            reach = Counter()
            for founder in range(len(laws)):
                other_order = breadth_first(keys, holders, founder)
                _, failures = numbered(laws, other_order, width)
                assert not failures
                reach[len(other_order)] += 1
            row["founders_by_proposal_reach"] = dict(sorted(reach.items()))
            parts = Counter(original["parts under shared pairs"])
            assert reach == {size: size * count for size, count in parts.items()}
        result["proposals"][kind] = row

    if pattern in ("P6-0", "P6-3"):
        reading = deletion_control_readings(laws, PATTERNS[pattern], height)
        assert reading["top_words"] == original["top words"] == 8
        for observed, reference in zip(reading["crossings"], original["crossing triples bound"], strict=True):
            assert observed["crossing_count_by_allowed_words"] == {8: reference["crossing triples"]}
            assert reference["bound"] == 0
        result["deletion_control_readings"] = reading
    return result


def orders_review(height, start_seed, seed_count, independent_only):
    laws = tower(P6, height)
    keys, holders = proposal_keys(laws, 1)
    side = 3 ** height
    assert three_group_read(laws, side)["faithful"]
    verify_p6_deletions(laws, side)
    rows = []
    signatures = set()
    for offset in range(start_seed, start_seed + seed_count):
        seed = 20261202 + offset
        order = random_order(keys, holders, seed)
        signatures.add(tuple(order))
        sequence, illegal = numbered(laws, order, 1)
        assert not illegal
        scheduled = list(range(1, len(order) + 1, 1 if height == 2 else 10))
        if independent_only:
            checked = [{"prefix": k, **three_group_read([laws[i] for i in order[:k]], side)}
                       for k in scheduled]
        else:
            checked = [registered(sequence, k) for k in scheduled]
        assert all(row["faithful"] for row in checked)
        rows.append({"seed": seed, "first_ten_laws": order[:10], "illegal_births": illegal,
                     "fast": certified_prefixes(laws, order), "exact_checks": checked})
    reference = json.loads((STUDY_OUTPUT / "orders_random.json").read_text())[f"height {height}"]
    assert all(len(row["exact_checks"]) == reference["registered checks"] // reference["orders"] for row in rows)
    summary = {"orders": len(rows),
               "orders with a refused prefix": sum(r["fast"]["first_refusal"] is not None for r in rows),
               "registered checks": sum(len(r["exact_checks"]) for r in rows),
               "of which faithful": sum(k["faithful"] for r in rows for k in r["exact_checks"]),
               "orders with an illegal birth": sum(bool(r["illegal_births"]) for r in rows)}
    if start_seed == 0 and seed_count == reference["orders"]:
        assert summary == reference
    return {"height": height, "orders": len(rows), "distinct_orders": len(signatures),
            "fast_prefixes": sum(r["fast"]["passing_prefixes"] for r in rows),
            "in_scope_omitted_law_instances": sum(r["fast"]["in_scope_omitted_law_instances"] for r in rows),
            "exact_checks": summary["of which faithful"],
            "exact_reader": "three-group reader" if independent_only else "registered read_law_sat",
            "study_schedule_and_counts_match": True, "rows": rows}


def stress_height_five():
    height = 5
    laws = tower(P6, height)
    side = 3 ** height
    whole = three_group_read(laws, side)
    assert whole["faithful"]
    witnesses = verify_p6_deletions(laws, side)
    order = breadth_first(*proposal_keys(laws, 1), 0)
    _, illegal = numbered(laws, order, 1)
    assert len(order) == len(laws) and not illegal
    keys, holders = proposal_keys(laws, 2)
    pair_reach = Counter(len(breadth_first(keys, holders, start)) for start in range(len(laws)))
    assert pair_reach == {2 ** height: len(laws)}
    return {"height": height, "laws": len(laws), "whole_stage_exact_read": whole,
            "verified_deletion_states": witnesses, "one_distinction_fast": certified_prefixes(laws, order),
            "founders_by_pair_proposal_reach": dict(pair_reach)}


def small_reader_controls():
    """In each case the omitted law has all three pairs already held."""
    omitted = (0, 3, 6)
    sparse = [(0, 3, 7), (0, 4, 6), (1, 3, 6)]
    labelled = [((a, b + 3, c + 6), (a + b + c) % 2)
                for a, b, c in product((0, 1), repeat=3)]
    seven = [knot for knot, _ in labelled if knot != omitted]
    odd = [knot for knot, parity in labelled if parity == 1]
    even = [knot for knot, parity in labelled if parity == 0]
    result = {}
    cases = [("three_laws", sparse, 1, []),
             ("seven_of_eight_laws", seven, 1, [omitted]),
             ("four_necessary_laws", odd, 4, even)]
    for name, laws, candidates, extra in cases:
        independent = three_group_read(laws, 3)
        seq, _ = numbered(laws, range(len(laws)), 1)
        original = registered(seq, len(seq))
        forced = forced_deletions(laws)
        assert independent["omitted_triples_queried"] == candidates
        assert independent["extra_bonds"] == extra
        assert original["faithful"] == independent["faithful"] == (not extra)
        assert original["extra_bonds3"] == len(extra)
        if name == "four_necessary_laws":
            assert not forced
        result[name] = {"knots": laws, "independent": independent, "registered": original,
                        "laws_forced_by_the_others": [laws[i] for i in forced]}
    return result


def probe():
    rows = []
    selections = [("P6", 2, [36]), ("P6", 3, [101, 151, 216]),
                  ("P6-0", 3, [91, 125]), ("P6-3", 3, [125]), ("T7", 3, [44]),
                  ("P6", 4, [251])]
    for pattern, height, positions in selections:
        laws = tower(PATTERNS[pattern], height)
        order = breadth_first(*proposal_keys(laws, 1), 0)
        sequence, illegal = numbered(laws, order, 1)
        assert not illegal
        for position in positions:
            row = {"pattern": pattern, "height": height, **registered(sequence, position)}
            print(json.dumps(row), flush=True)
            rows.append(row)
    laws = tower(P6, 3)
    keys, holders = proposal_keys(laws, 1)
    sequence, _ = numbered(laws, random_order(keys, holders, 20261202), 1)
    for position in (101, 161, 211):
        row = {"pattern": "P6", "height": 3, "random_seed": 20261202,
               **registered(sequence, position)}
        print(json.dumps(row), flush=True)
        rows.append(row)
    return {"representative_registered_checks": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("stage", "orders", "probe", "registered-h4-full", "stress-h5", "small-controls"))
    parser.add_argument("--pattern", choices=PATTERNS, default="P6")
    parser.add_argument("--height", type=int, choices=range(1, 5), default=3)
    parser.add_argument("--start-seed", type=int, default=0)
    parser.add_argument("--seed-count", type=int, default=20)
    parser.add_argument("--independent-only", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.output is not None:
        name = args.output.resolve()
        if name.parent != HERE or not name.name.startswith("growth") or name.suffix != ".json":
            parser.error("--output must be a growth*.json file beside this script")

    started = time.perf_counter()
    if args.mode == "stage":
        result = stage_review(args.pattern, args.height, args.independent_only)
    elif args.mode == "orders":
        if args.height not in (2, 3) or not 0 <= args.start_seed < args.start_seed + args.seed_count <= 20:
            parser.error("orders samples offsets 0 through 19 at heights 2 and 3")
        result = orders_review(args.height, args.start_seed, args.seed_count, args.independent_only)
    elif args.mode == "registered-h4-full":
        laws = tower(P6, 4)
        order = breadth_first(*proposal_keys(laws, 1), 0)
        sequence, illegal = numbered(laws, order, 1)
        assert not illegal
        result = registered(sequence, len(sequence))
        assert result["faithful"]
    elif args.mode == "stress-h5":
        result = stress_height_five()
    elif args.mode == "small-controls":
        result = small_reader_controls()
    else:
        result = probe()
    result["runtime_seconds"] = round(time.perf_counter() - started, 3)
    result["peak_memory_kib"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    if args.output is not None:
        args.output.write_text(json.dumps(result, indent=2) + "\n")
        print(f"{args.output.name}: {result['runtime_seconds']} seconds, "
              f"{result['peak_memory_kib']} KiB peak memory", flush=True)
    else:
        print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
