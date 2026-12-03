"""Check the numbers of new knots between faithful readings of the two towers.

All laws below use one distinction per group and the not-all-equal relation.
Each knot in an accepted batch must share a pair with a knot already held at
the preceding reading. A naming by first appearance suffices for new slots.
The input files provide candidate certificates only.

For a faithful target, any substage inherits the four words on each pair,
the eight words on each nonlaw triple and the six unequal words on each
target law. An omitted target law then needs just one all-zero witness;
complementing it gives all ones. It suffices to find this witness at the
last prefix before the law is added, since it satisfies every earlier prefix.
The target is faithful at every height: a nonlaw across groups can use a
base nonlaw at a single letter, and values within one group can be chosen
freely when the other two groups have opposite constant values.

The two patterns come from the lists of the refusal kernel, in its letter
order. T7 is the seven-law pair-grown pattern binding its top. N7 is the
seven-law three-group control with its top free. Run this file with --pilot
for initial prefixes at the same solver settings, or directly for the record.
"""

import argparse
import json
from collections import Counter, defaultdict, deque
from itertools import combinations, product
from pathlib import Path
from time import perf_counter

from pysat.card import CardEnc
from pysat.solvers import Solver


RESEARCH = Path(__file__).resolve().parents[2]
LAYING = RESEARCH / "TAKE-UP-20261202-001" / "out"
ORDER_FILE = LAYING / "peel1_h3_knot_0.json"
SET_FILE = LAYING / "robust_h4_k1.json"
PATTERNS = {
    "T7": ((0, 0, 0), (0, 0, 2), (0, 1, 2), (1, 1, 1), (2, 1, 1), (2, 1, 2), (2, 2, 2)),
    "N7": ((0, 0, 0), (0, 0, 1), (0, 0, 2), (0, 1, 0), (0, 2, 0), (1, 0, 0), (2, 0, 0)),
}


def law_list(pattern, height):
    side = 3 ** height
    laws = []
    for letters in product(pattern, repeat=height):
        law = []
        for group, slots in enumerate(zip(*letters)):
            number = 0
            for slot in slots:
                number = 3 * number + slot
            law.append(1 + side * group + number)
        laws.append(tuple(law))
    assert len(set(laws)) == len(pattern) ** height
    return laws


def base_reading(laws):
    states = [
        (None,) + word for word in product((0, 1), repeat=9)
        if all(len({word[d - 1] for d in law}) > 1 for law in laws)
    ]
    for size in (1, 2, 3):
        for positions in combinations(range(1, 10), size):
            words = {tuple(state[d] for d in positions) for state in states}
            expected = set(product((0, 1), repeat=size))
            if positions in laws:
                expected -= {(0, 0, 0), (1, 1, 1)}
            assert words == expected, (positions, words, expected)
    return {"assignments": 512, "allowed": len(states), "triples": 84}


def breadth_first(laws, founder=0):
    by_pair = defaultdict(list)
    for index, law in enumerate(laws):
        for pair in combinations(law, 2):
            by_pair[pair].append(index)
    seen = {founder}
    queue = deque([founder])
    while queue:
        index = queue.popleft()
        yield index
        neighbors = set().union(*(by_pair[pair] for pair in combinations(laws[index], 2)))
        for neighbor in sorted(neighbors - seen):
            seen.add(neighbor)
            queue.append(neighbor)
    assert len(seen) == len(laws)


def add_law(solver, law):
    solver.add_clause(law)
    solver.add_clause([-d for d in law])


def n7_batches(laws, limit):
    """After proposing one law take every remaining target law it then implies."""
    remaining = set(range(1, len(laws)))
    held = set(laws[0])
    batches = []
    with Solver() as solver:
        add_law(solver, laws[0])
        for proposed in breadth_first(laws):
            if proposed not in remaining:
                continue
            remaining.remove(proposed)
            add_law(solver, laws[proposed])
            held.update(laws[proposed])
            implied = [
                index for index in sorted(remaining) if held.issuperset(laws[index])
                and not solver.solve(assumptions=[-d for d in laws[index]])
            ]
            remaining.difference_update(implied)
            batches.append([proposed, *implied])
            if len(batches) == limit:
                return batches
    assert not remaining
    return batches


def verify_order(laws, batches, limit, founder=0, laying_certificate=True):
    """Check all-zero witness states directly and test pair support before each batch."""
    prefixes = set()
    pairs = set(combinations(laws[founder], 2))
    held_distinctions = set(laws[founder])
    held = {founder}
    sizes = Counter()
    refused_intermediate = 0
    first_refused = None
    max_new_distinctions = 0
    with Solver() as solver:
        add_law(solver, laws[founder])
        for batch in batches[:limit]:
            assert len(set(batch)) == len(batch) and batch and held.isdisjoint(batch)
            for index in batch:
                law = laws[index]
                assert pairs.intersection(combinations(law, 2)), ("no old held pair", index)
                assert solver.solve(assumptions=[-d for d in law]), ("already implied", index)
                values = {abs(lit): lit > 0 for lit in solver.get_model()}
                assert not any(values[d] for d in law)
                assert all(len({values[d] for d in laws[i]}) == 2 for i in held)
                prefixes.add(index)
            new_distinctions = set().union(*(laws[i] for i in batch)) - held_distinctions
            max_new_distinctions = max(max_new_distinctions, len(new_distinctions))
            add_law(solver, laws[batch[0]])
            if len(batch) > 1:
                implied = []
                for index in batch[1:]:
                    if not solver.solve(assumptions=[-d for d in laws[index]]):
                        assert set(laws[index]) <= held_distinctions | set(laws[batch[0]])
                        implied.append(index)
                if laying_certificate:
                    assert implied == batch[1:]
                if implied:
                    refused_intermediate += 1
                    if first_refused is None:
                        first_refused = {"old_knots": len(held), "batch": batch}
            for index in batch[1:]:
                add_law(solver, laws[index])
            for index in batch:
                pairs.update(combinations(laws[index], 2))
                held_distinctions.update(laws[index])
            held.update(batch)
            sizes[len(batch)] += 1
    if laying_certificate:
        assert max_new_distinctions <= 1
    if limit is None:
        assert held == set(range(len(laws)))
    return {
        "target_knots": len(laws), "founder_law_index": founder, "knots_reached": len(held),
        "batches_after_founder": sum(sizes.values()),
        "batch_sizes": dict(sorted(sizes.items())), "last_omission_witnesses": len(prefixes),
        "batches_failing_if_read_after_first_knot": refused_intermediate,
        "first_such_batch_in_law_list_order": first_refused,
        "largest_number_of_new_distinctions_in_any_batch": max_new_distinctions,
    }


def exactly_two(laws, reference, pilot_limit):
    """Remove two at a time while the remaining laws stay connected by held pairs."""
    adjacent_pairs = [set(combinations(law, 2)) for law in laws]
    neighbors = [
        {j for j, other in enumerate(adjacent_pairs) if i != j and pairs & other}
        for i, pairs in enumerate(adjacent_pairs)
    ]
    reverse_preference = list(reversed(reference))
    held = set(range(len(laws)))
    first_selector = 1 + max(max(law) for law in laws)
    selectors = [first_selector + index for index in range(len(laws))]
    removed = []
    pairs_tried = 0
    with Solver() as solver:
        for law, select in zip(laws, selectors):
            solver.add_clause([-select, *law])
            solver.add_clause([-select, *[-d for d in law]])
        while len(held) > 1 and len(removed) != pilot_limit:
            candidates = [i for i in reverse_preference if i in held]
            chosen = None
            for second in range(1, min(32, len(candidates))):
                for first in range(second):
                    pair = (candidates[first], candidates[second])
                    pairs_tried += 1
                    remaining = held.difference(pair)
                    if any(neighbors[i].isdisjoint(remaining) for i in pair):
                        continue
                    selected = [selectors[i] for i in remaining]
                    if not all(solver.solve(assumptions=selected + [-d for d in laws[i]]) for i in pair):
                        continue
                    stack = [next(iter(remaining))]
                    seen = set(stack)
                    while stack:
                        found = (neighbors[stack.pop()] & remaining) - seen
                        seen.update(found)
                        stack.extend(found)
                    if seen == remaining:
                        chosen = list(pair)
                        break
                if chosen:
                    break
            if chosen is None:
                raise ValueError(("two-law search stopped", len(held), sorted(held)))
            held.difference_update(chosen)
            removed.append(chosen)
    stats = {"pairs_removed_backwards": len(removed), "candidate_pairs_tried": pairs_tried}
    if len(held) == 1:
        batches = list(reversed(removed))
        stats.update(verify_order(laws, batches, None, founder=held.pop(), laying_certificate=False))
        stats["batches_in_law_list_order"] = batches
    return stats


def embedded_complete(pattern_name):
    base = PATTERNS[pattern_name]
    alternatives = ((3, 4), (1, 2), (0, 1)) if pattern_name == "T7" else ((0, 5, 6), (0, 3, 4), (0, 1, 2))
    laws = law_list(base, 3)
    subset = {laws[49 * a + 7 * b + c] for a, b, c in product(*alternatives)}
    groups = [sorted({law[g] for law in subset}) for g in range(3)]
    assert subset == set(product(*groups))
    distinctions = sum(groups, [])
    violations = Counter()
    for word in product((False, True), repeat=len(distinctions)):
        values = dict(zip(distinctions, word))
        violations[sum(values[a] == values[b] == values[c] for a, b, c in subset)] += 1
    minimum = min(number for number in violations if number > 0)
    assert violations[0] and minimum == len(groups[0])
    return {
        "height": 3, "group_sizes": [len(group) for group in groups], "knots": len(subset),
        "assignments": sum(violations.values()), "minimum_positive_violations": minimum,
        "assignments_attaining_minimum": violations[minimum],
    }


def core_check(laws, ids, bound, limit, stop_at_witness):
    """Allow at most bound relaxed laws, then demand one specified all-zero law."""
    highest = max(max(laws[index]) for index in ids)
    clauses = []
    exceptions = []
    for position, index in enumerate(ids, 1):
        exception = highest + position
        exceptions.append(exception)
        law = laws[index]
        clauses += [[exception, *law], [exception, *[-d for d in law]]]
    clauses += CardEnc.atmost(lits=exceptions, bound=bound).clauses
    checked = 0
    with Solver(bootstrap_with=clauses) as solver:
        for index in ids[:limit]:
            checked += 1
            if not solver.solve(assumptions=[-d for d in laws[index]]):
                continue
            values = {abs(lit): lit > 0 for lit in solver.get_model()}
            broken = [i for i in ids if len({values[d] for d in laws[i]}) == 1]
            assert index in broken and len(broken) <= bound
            if stop_at_witness:
                return checked, broken
            raise AssertionError(("found too few broken laws", broken))
    return checked, []


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true", help="use the first eight batches and first eight marked laws")
    args = parser.parse_args()
    limit = 8 if args.pilot else None
    result = {"pilot": args.pilot, "base_readings": {}, "orders": {}, "complete_patterns": {}, "exact_two": {}}
    times = {}
    for name, base in PATTERNS.items():
        started = perf_counter()
        result["base_readings"][name] = base_reading(law_list(base, 1))
        result["complete_patterns"][name] = embedded_complete(name)
        times[name + "_base_and_complete"] = round(perf_counter() - started, 4)
        for height in (1, 2, 3):
            started = perf_counter()
            laws = law_list(base, height)
            if height < 3:
                batches = [[i] for i in breadth_first(laws) if i != 0]
            elif name == "T7":
                recorded = json.loads(ORDER_FILE.read_text())["events"]
                batches = [[proposed, *others] for proposed, others in recorded]
            else:
                batches = n7_batches(laws, limit)
            label = f"{name}_height_{height}"
            result["orders"][label] = verify_order(laws, batches, limit)
            times[label] = round(perf_counter() - started, 4)
            if name == "T7" or height < 3:
                started = perf_counter()
                founder = 5 if name == "T7" and height == 1 else 0
                if name == "T7" and height == 3:
                    reference = [0, *(i for batch in batches for i in batch)]
                else:
                    reference = list(breadth_first(laws, founder=founder))
                result["exact_two"][label] = exactly_two(laws, reference, limit)
                times[label + "_exact_two"] = round(perf_counter() - started, 4)
    started = perf_counter()
    core_ids = json.loads(SET_FILE.read_text())["set"]
    laws = law_list(PATTERNS["T7"], 4)
    assert len(core_ids) == len(set(core_ids)) == 303
    counts = Counter(d for index in core_ids for d in laws[index])
    assert min(counts.values()) > 2
    checked, _ = core_check(laws, core_ids, 2, limit, stop_at_witness=False)
    times["303_law_set_at_most_two"] = round(perf_counter() - started, 4)
    started = perf_counter()
    control_checked, broken = core_check(laws, core_ids, 3, limit, stop_at_witness=True)
    if not args.pilot:
        assert len(broken) == 3
    result["T7_height_four_obstruction"] = {
        "knots_in_tested_set": len(core_ids), "distinct_distinctions": len(counts),
        "minimum_holdings_per_distinction": min(counts.values()),
        "all_zero_targets_with_no_state_breaking_at_most_two": checked,
        "at_most_three_control_targets_tried": control_checked, "control_broken_knots": broken,
    }
    times["303_law_set_at_most_three_control"] = round(perf_counter() - started, 4)
    result["seconds_by_check"] = times
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
