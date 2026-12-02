"""Replay robustness counts and check the complete-pattern and start bounds.

Only the seven-law substitution builder is imported from the prior record.
The maximal-set search and direct checks use independent encodings.
"""

import argparse
from collections import Counter, defaultdict
from itertools import combinations, combinations_with_replacement, product
import json
from math import prod
from pathlib import Path
import random
import sys
import time

from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent
OUTPUTS = HERE.parent / "out"
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "research" / "PAIR-TOWER-20261202-001"))
import tower


def complete_pattern(sizes):
    groups = []
    first = 0
    for size in sizes:
        groups.append(range(first, first + size))
        first += size
    return list(product(*groups))


PATTERNS = {
    "T7": tower.T7,
    "K27": complete_pattern((3, 3, 3)),
    "N7": [(0, 3, 6), (0, 3, 7), (0, 3, 8), (0, 4, 6), (0, 5, 6), (1, 3, 6), (2, 3, 6)],
}
for removed in (0, 3, 6):
    PATTERNS[f"T7-{removed}"] = [law for i, law in enumerate(tower.T7) if i != removed]


def substitution(pattern, height):
    if pattern == "T7":
        return tower.stage(height)
    width = 3**height
    laws = []
    for word in product(PATTERNS[pattern], repeat=height):
        members = []
        for group in range(3):
            digits = (str(letter[group] % 3) for letter in word)
            members.append(group * width + int("".join(digits), 3))
        laws.append(tuple(members))
    return laws, 3 * width


def word_digits(index, base, height):
    return tuple((index // base**power) % base for power in reversed(range(height)))


def swap_adjacent(index, base, lower_power):
    lower = base**lower_power
    higher = lower * base
    return index + (higher - lower) * ((index // lower) % base - (index // higher) % base)


def law_orbits(laws, base, height):
    """Check the adjacent swaps generating the position permutations."""
    grouped = defaultdict(list)
    width = 3**height
    assert len(laws) == base**height and len(set(laws)) == len(laws)
    for index, law in enumerate(laws):
        assert all(member // width == group for group, member in enumerate(law))
        for power in range(height - 1):
            swapped = tuple(
                group * width + swap_adjacent(member % width, 3, power)
                for group, member in enumerate(law)
            )
            assert laws[swap_adjacent(index, base, power)] == swapped
        grouped[tuple(sorted(word_digits(index, base, height)))].append(index)
    return list(grouped.values())


def add_break_indicators(solver, laws, active, distinctions, rho):
    """An indicator is true exactly when the corresponding knot is all equal."""
    indicators = []
    for offset, index in enumerate(active, start=1):
        a, b, c = (member + 1 for member in laws[index])
        broken = distinctions + offset
        indicators.append(broken)
        solver.append_formula([
            [a, b, c, broken], [-a, -b, -c, broken],
            [-broken, -a, b], [-broken, a, -b],
            [-broken, -b, c], [-broken, b, -c],
        ])
    solver.add_atmost(indicators, rho)


def largest_set(pattern, height, rho, query_limit):
    started = time.monotonic()
    laws, distinctions = substitution(pattern, height)
    orbits = law_orbits(laws, len(PATTERNS[pattern]), height)
    orbit_of = {member: i for i, orbit in enumerate(orbits) for member in orbit}
    active_orbits = list(range(len(orbits)))
    rounds = []
    total_queries = 0
    result = {
        "pattern": pattern,
        "height": height,
        "robustness": rho,
        "laws": len(laws),
        "position permutation orbits": len(orbits),
        "adjacent swap incidences checked": len(laws) * (height - 1),
        "rounds": rounds,
        "completed": False,
    }
    while active_orbits:
        active = sorted(member for i in active_orbits for member in orbits[i])
        active_laws = [(i, *laws[i]) for i in active]
        removed_orbits = set()
        checked_orbits = 0
        checked_states = 0
        with Solver(name="minicard") as solver:
            add_break_indicators(solver, laws, active, distinctions, rho)
            for orbit_index in active_orbits:
                if orbit_index in removed_orbits:
                    continue
                if query_limit is not None and total_queries >= query_limit:
                    result.update({
                        "prefix queries": total_queries,
                        "seconds": round(time.monotonic() - started, 3),
                    })
                    return result
                target = orbits[orbit_index][0]
                all_zero = [-(member + 1) for member in laws[target]]
                checked_orbits += 1
                total_queries += 1
                if not solver.solve(assumptions=all_zero):
                    continue
                model = solver.get_model()
                state = [literal > 0 for literal in model[:distinctions]]
                broken = [i for i, a, b, c in active_laws if state[a] == state[b] == state[c]]
                assert target in broken and len(broken) <= rho
                assert all(not state[member] for member in laws[target])
                removed_orbits.update(orbit_of[i] for i in broken)
                checked_states += 1
        rounds.append({
            "laws at start": len(active),
            "tested orbit representatives": checked_orbits,
            "witness states checked by direct evaluation": checked_states,
            "laws excluded by witnesses and their position permutations": sum(
                len(orbits[i]) for i in removed_orbits
            ),
        })
        if not removed_orbits:
            break
        active_orbits = [i for i in active_orbits if i not in removed_orbits]
    survivors = sorted(member for i in active_orbits for member in orbits[i])
    file_key = f"h{height}_k{rho - 1}"
    if pattern != "T7":
        file_key = f"{pattern}_{file_key}"
    path = OUTPUTS / f"robust_{file_key}.json"
    result.update({
        "completed": True,
        "largest robust set": len(survivors),
        "exact same law identifiers as record": (
            survivors == json.loads(path.read_text())["set"] if path.is_file() else None
        ),
        "seconds": round(time.monotonic() - started, 3),
    })
    if pattern == "T7" and height in (3, 4, 5) and survivors:
        result["starts"] = start_overlaps(height, rho, len(laws), survivors)
    return result


def start_overlaps(height, rho, stage_size, survivors):
    cutoff = len(survivors) - rho - 1
    histograms = [[0] * 7 for _ in range(height)]
    for member in survivors:
        for position, letter in enumerate(word_digits(member, 7, height)):
            histograms[position][letter] += 1
    one_knot_starts = int(cutoff >= 0) * (stage_size - len(survivors)) + int(cutoff >= 1) * len(survivors)
    stages = {
        "start cutoff of Lemma 4": cutoff,
        "one-knot starts within cutoff": one_knot_starts,
        "recorded previous-height copy intersection": histograms[-1][0],
        "previous-height copies checked": height * 7,
        "intersections by fixed position and fixed base law": histograms,
        "previous-height copies within cutoff": sum(
            count <= cutoff for row in histograms for count in row
        ),
    }
    if (height, rho) == (4, 2):
        dead_ends = [json.loads(path.read_text()) for path in sorted(OUTPUTS.glob("peel1_h4_*.json"))]
        ids = set(survivors)
        stages["stored dead-end sets"] = sum("left set" in row for row in dead_ends)
        stages["stored dead-end sets containing every survivor"] = sum(
            ids <= set(row["left set"]) for row in dead_ends if "left set" in row
        )
    return stages


def omission_witnesses(laws, distinctions, selected, omissions):
    selectors = {i: distinctions + j for j, i in enumerate(selected, start=1)}
    clauses = []
    for i in selected:
        a, b, c = (member + 1 for member in laws[i])
        clauses.extend([[selectors[i], a, b, c], [selectors[i], -a, -b, -c]])
    failures = []
    queries = 0
    with Solver(name="lingeling", bootstrap_with=clauses) as solver:
        for removed in omissions:
            omit = set(removed)
            enable = [selectors[i] if i in omit else -selectors[i] for i in selected]
            for target in removed:
                all_zero = [-(member + 1) for member in laws[target]]
                queries += 1
                if solver.solve(assumptions=enable + all_zero):
                    state = [literal > 0 for literal in solver.get_model()[:distinctions]]
                    broken = [i for i in selected if len({state[v] for v in laws[i]}) == 1]
                    assert target in broken and set(broken) <= omit
                    failures.append({"removed laws": removed, "freed laws": broken, "all-zero target": target})
    return queries, failures


def pair_census(pair_limit):
    started = time.monotonic()
    control = complete_pattern((2, 2, 2))
    control_queries, control_failures = omission_witnesses(control, 6, range(8), [(0,), (0, 4)])
    assert len(control_failures) == 2 and all(row["removed laws"] == (0, 4) for row in control_failures)

    record = json.loads((OUTPUTS / "robust_h4_k1.json").read_text())
    selected = record["set"]
    laws, distinctions = tower.stage(4)
    assert len(selected) == len(set(selected)) == 303
    assert all(0 <= index < len(laws) for index in selected)
    available = list(combinations(selected, 2))
    seed = 20261202
    sample = random.Random(seed).sample(available, 200)
    sample_set = set(sample)
    tested_pairs = sample + [pair for pair in available if pair not in sample_set]
    if pair_limit is not None:
        tested_pairs = tested_pairs[:pair_limit]
    singletons = [(target,) for target in selected]
    queries, failures = omission_witnesses(laws, distinctions, selected, singletons + tested_pairs)
    return {
        "listed laws": len(selected),
        "uniform sample without replacement seed": seed,
        "sampled pairs checked": sum(pair in sample_set for pair in tested_pairs),
        "all singletons tested": len(singletons),
        "distinct pairs tested": len(tested_pairs),
        "distinct pairs available": len(available),
        "direct implication queries": queries,
        "freed law witnesses": failures,
        "two-by-two-by-two complete-pattern control": {
            "direct implication queries": control_queries,
            "freed law witnesses": control_failures,
        },
        "seconds": round(time.monotonic() - started, 3),
    }


def mask(indices):
    return sum(1 << i for i in indices)


def check_complete_patterns(largest_group):
    cases = []
    for sizes in combinations_with_replacement(range(1, largest_group + 1), 3):
        laws = complete_pattern(sizes)
        target = set(laws[0])
        free = [i for i in range(sum(sizes)) if i not in target]
        laws_mask = [mask(law) for law in laws]
        group_masks = [mask(range(sum(sizes[:g]), sum(sizes[:g + 1]))) for g in range(3)]
        frequency = Counter()
        for values in product((0, 1), repeat=len(free)):
            state = mask(i for i, value in zip(free, values) if value)
            direct = sum((state & law) in (0, law) for law in laws_mask)
            ones = tuple((state & group).bit_count() for group in group_masks)
            zeros = tuple(size - count for size, count in zip(sizes, ones))
            assert direct == prod(zeros) + prod(ones)
            frequency[direct] += 1
        assert min(frequency) == min(sizes)
        cases.append({
            "group sizes": sizes,
            "states making a representative law all zero": sum(frequency.values()),
            "minimum laws made all equal": min(frequency),
            "states attaining minimum": frequency[min(frequency)],
        })
    return cases


def check_start_boundary(size, bound, maximum_missing):
    laws = complete_pattern((size, size, size))
    masks = [mask(law) for law in laws]
    pairs_by_law = [set(combinations(law, 2)) for law in laws]
    full_states = (1 << (1 << (3 * size))) - 1
    reject = [mask(state for state in range(1 << (3 * size)) if (state & law) in (0, law)) for law in masks]
    allowed = [state for state in range(1 << (3 * size)) if all((state & law) not in (0, law) for law in masks)]
    laws_set = set(laws)
    all_triples = list(combinations(range(3 * size), 3))
    for triple in all_triples:
        words = {state & mask(triple) for state in allowed}
        expected = {mask(subset) for length in range(4) for subset in combinations(triple, length)}
        if triple in laws_set:
            expected -= {0, mask(triple)}
        assert words == expected
    cutoff = len(laws) - bound - 2
    counts = []
    for missing_count in range(1, maximum_missing + 1):
        row = Counter({
            "starts": 0,
            "closed starts": 0,
            "candidate births sharing a held pair": 0,
            "refused births exceeding the bound": 0,
            "accepted births": 0,
            "accepted births from at or below cutoff to above cutoff": 0,
            "accepted births reaching the whole pattern": 0,
            "closed-start accepted births reaching the whole pattern": 0,
        })
        whole_pattern_witness = None
        for missing in combinations(range(len(laws)), missing_count):
            row["starts"] += 1
            held = set(range(len(laws))) - set(missing)
            initial_pairs = set().union(*(pairs_by_law[i] for i in held))
            before = full_states
            for i in held:
                before &= ~reject[i]
            start_closed = all(before & reject[i] for i in missing)
            row["closed starts"] += start_closed
            for born in missing:
                if not (pairs_by_law[born] & initial_pairs):
                    continue
                row["candidate births sharing a held pair"] += 1
                after = before & ~reject[born]
                implied = [i for i in missing if i != born and not (after & reject[i])]
                held_members = set().union(*(set(laws[i]) for i in held | {born}))
                assert all(set(laws[i]) <= held_members for i in implied)
                if len(implied) > bound:
                    row["refused births exceeding the bound"] += 1
                    continue
                row["accepted births"] += 1
                final_size = len(held) + 1 + len(implied)
                row["accepted births from at or below cutoff to above cutoff"] += len(held) <= cutoff < final_size
                if final_size == len(laws):
                    row["accepted births reaching the whole pattern"] += 1
                    row["closed-start accepted births reaching the whole pattern"] += start_closed
                    if whole_pattern_witness is None:
                        whole_pattern_witness = {
                            "missing laws at start": [laws[i] for i in missing],
                            "born law": laws[born],
                            "implied knots laid": [laws[i] for i in implied],
                        }
        counts.append({
            "missing laws at start": missing_count,
            **dict(row),
            "first witness reaching the whole pattern": whole_pattern_witness,
        })
    return {
        "group sizes": [size] * 3,
        "bound": bound,
        "allowed states of whole pattern": len(allowed),
        "triple projections checked in whole pattern": len(all_triples),
        "start cutoff of Lemma 4": cutoff,
        "coverage by starting omissions": counts,
    }


CORE = (
    [("T7", h, rho) for h in range(2, 5) for rho in range(1, 5)]
    + [("K27", 1, rho) for rho in range(1, 4)]
    + [("K27", 2, 3), ("N7", 3, 1), ("T7-0", 2, 2), ("T7-0", 3, 1), ("T7-0", 3, 2)]
    + [("T7-3", 3, 1), ("T7-6", 3, 1)]
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("core", "h5-3", "h5-4", "pairs", "lemmas"))
    parser.add_argument("--query-limit", type=int)
    parser.add_argument("--pair-limit", type=int)
    parser.add_argument("--small", action="store_true")
    args = parser.parse_args()
    if args.mode == "pairs":
        result = pair_census(args.pair_limit)
    elif args.mode == "lemmas":
        started = time.monotonic()
        result = {
            "complete-pattern minima, one representative law by group permutations": check_complete_patterns(
                3 if args.small else 5
            ),
            "start checks": [check_start_boundary(2, 0, 3 if args.small else 8)],
        }
        if not args.small:
            result["start checks"].append(check_start_boundary(3, 1, 4))
        result["seconds"] = round(time.monotonic() - started, 3)
    else:
        cases = CORE if args.mode == "core" else [("T7", 5, int(args.mode[-1]))]
        result = [largest_set(pattern, height, rho, args.query_limit) for pattern, height, rho in cases]
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
