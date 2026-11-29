"""Rebuild the core readings from the growth census and the archived bond records.

Run from the repository root with PYTHONPATH=tools. The pilot selects the base
with the most archived core readings under each growth rule.
"""

import argparse
import gzip
import json
import random
import resource
import sys
from collections import Counter, defaultdict, deque
from itertools import combinations, product
from pathlib import Path
from statistics import median
from time import perf_counter

from knotlab.knots import check_knot
from knotlab.relations import Relation
from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
ARCHIVE = HERE.parent
ROOT = ARCHIVE.parents[1]
CENSUS = ROOT / "artifacts/GROW-COUNT-20261111-001A/GROW-COUNT-20261111-001A-E001_count_from_growth/census.json"
RULES = ("free", "open", "disc")
SHORT_CYCLE = "uses a cycle under six"
SPLIT = "uses a split distinction"
BRANCH = "uses a pair in three knots"
UNHELD_TRIPLE = "uses a triple with no knot"
UNFILLED = "goes around an unfilled cycle"
USES = (SHORT_CYCLE, SPLIT, BRANCH, UNHELD_TRIPLE, UNFILLED)
PRESENT = (
    "cycle under six", "cycle over six", "path", "path of six or more", "split",
    "pair in three knots", "triple with no knot",
)


def base_key(row):
    return row["rule"], row["bias"], row["seed"]


def archived_records(name):
    groups = defaultdict(list)
    with gzip.open(ARCHIVE / f"{name}.jsonl.gz", "rt") as stream:
        for line in stream:
            row = json.loads(line)
            groups[base_key(row)].append(row)
    return groups


def adjacency(pairs):
    neighbors = defaultdict(set)
    for a, b in pairs:
        neighbors[a].add(b)
        neighbors[b].add(a)
    return neighbors


def components(neighbors):
    unseen = set(neighbors)
    while unseen:
        start = min(unseen)
        unseen.remove(start)
        seen, pending = {start}, [start]
        while pending:
            for neighbor in neighbors[pending.pop()] & unseen:
                unseen.remove(neighbor)
                seen.add(neighbor)
                pending.append(neighbor)
        yield seen


def steps_from(neighbors, start):
    steps, pending = {start: 0}, deque([start])
    while pending:
        current = pending.popleft()
        for neighbor in neighbors[current]:
            if neighbor not in steps:
                steps[neighbor] = steps[current] + 1
                pending.append(neighbor)
    return steps


def rank_mod_two(rows):
    pivots = {}
    for row in rows:
        while row:
            first_bit = row & -row
            if first_bit not in pivots:
                pivots[first_bit] = row
                break
            row ^= pivots[first_bit]
    return len(pivots)


def short_cycles(pair_knot, neighbors):
    """Find each simple cycle of 3–5 knots by its least knot index."""
    for (a, b), first in pair_knot.items():
        pending = [(a, frozenset({a}), frozenset({first}))]
        while pending:
            last, seen, indices = pending.pop()
            for nxt in neighbors[last] - seen:
                index = pair_knot[tuple(sorted((last, nxt)))]
                if index <= first:
                    continue
                if nxt == b and len(indices) >= 2:
                    attached_branch = any(len(neighbors[v]) > 2 for v in seen | {b})
                    yield indices | {index}, attached_branch
                elif nxt != b and len(indices) < 4:
                    pending.append((nxt, seen | {nxt}, indices | {index}))


class MeetingPattern:
    def __init__(self, knots):
        self.knots = tuple(tuple(sorted(t)) for t in knots)
        assert len(set(self.knots)) == len(self.knots)
        self.knot_index = {knot: index for index, knot in enumerate(self.knots)}
        self.knot_pairs = [tuple(combinations(knot, 2)) for knot in self.knots]
        pairs = set().union(*self.knot_pairs)
        self.pair_bits = {pair: 1 << i for i, pair in enumerate(sorted(pairs))}
        self.neighbors = adjacency(pairs)
        self.distinctions = tuple(sorted(self.neighbors))
        self.boundaries = [sum(self.pair_bits[pair] for pair in ps) for ps in self.knot_pairs]
        self.boundary_rank = rank_mod_two(self.boundaries)
        self.unheld_triples = {
            (a, b, c) for a, b in pairs for c in self.neighbors[a] & self.neighbors[b]
            if c > b and (a, b, c) not in self.knot_index
        }

        at_distinction = defaultdict(dict)
        for index, knot in enumerate(self.knots):
            for distinction in knot:
                pair = tuple(z for z in knot if z != distinction)
                at_distinction[distinction][pair] = index

        self.labels, self.groups, self.cycles = {}, {}, {}
        for distinction, pairs_here in at_distinction.items():
            neighbors = adjacency(pairs_here)
            groups = [
                (frozenset(i for (a, _), i in pairs_here.items() if a in group),
                 all(len(neighbors[z]) == 2 for z in group))
                for group in components(neighbors)
            ]
            branching = any(len(neighbors[z]) >= 3 for z in neighbors)
            labels = {"pair in three knots"} if branching else set()
            if len(groups) > 1:
                labels.add("split")
            elif not branching:
                knots_here, closed = groups[0]
                if closed and len(knots_here) >= 6:
                    labels.add("cycle of six" if len(knots_here) == 6 else "cycle over six")
                elif not closed:
                    labels.add("path" if len(knots_here) < 6 else "path of six or more")
            if any(closed and len(indices) < 6 for indices, closed in groups):
                labels.add("cycle under six")
            self.labels[distinction] = labels
            self.groups[distinction] = groups
            self.cycles[distinction] = tuple(short_cycles(pairs_here, neighbors))

    def uses_unfilled_cycle(self, core_pairs):
        # The cycle space dimension is m − n + c. The filling span supported
        # on these pairs has dimension rank(B) − rank(B restricted outside).
        neighbors = adjacency(core_pairs)
        cycle_rank = len(core_pairs) - len(neighbors) + sum(1 for _ in components(neighbors))
        inside = sum(self.pair_bits[pair] for pair in core_pairs)
        outside_rank = rank_mod_two(boundary & ~inside for boundary in self.boundaries)
        filled_rank = self.boundary_rank - outside_rank
        assert 0 <= filled_rank <= cycle_rank
        return cycle_rank > filled_rank

    def read_core(self, core):
        distinctions = {z for i in core for z in self.knots[i]}
        present = set().union(*(self.labels[z] for z in distinctions))
        if any(set(triple) <= distinctions for triple in self.unheld_triples):
            present.add("triple with no knot")

        used, closed_cycle, split_cycle_leaks = set(), False, []
        one_cycle_present = one_cycle_used = False
        broad_cycles = set()
        for z in sorted(distinctions):
            groups = self.groups[z]
            if sum(bool(indices & core) for indices, _ in groups) >= 2:
                used.add(SPLIT)
            if "cycle under six" in self.labels[z]:
                one_cycle_present |= len(groups) == 1
                for indices, closed in groups:
                    if len(indices) < 6 and len(indices & core) >= 2:
                        used.add(SHORT_CYCLE)
                        closed_cycle |= closed
                        one_cycle_used |= closed and len(groups) == 1
                        if not closed:
                            split_cycle_leaks.append({
                                "distinction": z,
                                "short_closed_components": [
                                    sorted(self.knots[i] for i in group) for group, is_closed in groups
                                    if is_closed and len(group) < 6
                                ],
                                "other_component": sorted(self.knots[i] for i in indices),
                                "core_knots_in_other_component": sorted(self.knots[i] for i in indices & core),
                            })
            for cycle, attached_branch in self.cycles[z]:
                if len(cycle & core) >= 2:
                    broad_cycles.add((len(cycle), "pair in three knots" in self.labels[z], attached_branch))

        pair_counts = Counter(pair for i in core for pair in self.knot_pairs[i])
        if max(pair_counts.values(), default=0) >= 3:
            used.add(BRANCH)
        if any(all(pair in pair_counts for pair in combinations(t, 2)) for t in self.unheld_triples):
            used.add(UNHELD_TRIPLE)
        if self.uses_unfilled_cycle(pair_counts):
            used.add(UNFILLED)
        omitted_knot = any(
            i not in core and all(pair in pair_counts for pair in pairs)
            for i, pairs in enumerate(self.knot_pairs)
        )
        corrected_used = used if closed_cycle else used - {SHORT_CYCLE}
        return {
            "size": len(core), "present": present, "recorded_used": used,
            "same_cycle_used": corrected_used, "cycles": broad_cycles,
            "whole_distinction_cycle_present": one_cycle_present,
            "whole_distinction_cycle_used": used if one_cycle_used else used - {SHORT_CYCLE},
            "departure": bool(broad_cycles or used & {UNHELD_TRIPLE, UNFILLED}),
            "omitted_knot": omitted_knot, "split_cycle_leaks": split_cycle_leaks,
        }

    def cycles_used(self, core):
        for z, cycles in sorted(self.cycles.items()):
            for cycle, attached_branch in cycles:
                used = cycle & core
                if len(used) >= 2:
                    yield {
                        "distinction": z, "knots_on_cycle": sorted(self.knots[i] for i in cycle),
                        "core_knots_on_cycle": sorted(self.knots[i] for i in used),
                        "branch_touches_cycle": attached_branch,
                    }


class Exclusions:
    def __init__(self, pattern, solver):
        self.solver = solver
        self.lit = {z: i for i, z in enumerate(pattern.distinctions, start=1)}
        self.selectors = tuple(range(len(self.lit) + 1, len(self.lit) + 1 + len(pattern.knots)))
        self.all_knots = frozenset(range(len(pattern.knots)))
        self.projections = {}
        self.deletions = {}
        self.checked = {}
        for selector, knot in zip(self.selectors, pattern.knots):
            literals = [self.lit[z] for z in knot]
            solver.add_clause([-selector, *literals])
            solver.add_clause([-selector, *(-literal for literal in literals)])

    def fixed(self, bond, values):
        return tuple(sorted((self.lit[z] if v else -self.lit[z] for z, v in zip(bond, values)), key=abs))

    def extends(self, core, fixed):
        # Unassumed selectors can all be false, so they add no requirements.
        return self.solver.solve(assumptions=[*fixed, *(self.selectors[i] for i in core)])

    def projection(self, bond):
        if bond not in self.projections:
            patterns = tuple(product((False, True), repeat=len(bond)))
            allowed = frozenset(p for p in patterns if self.extends(self.all_knots, self.fixed(bond, p)))
            names = tuple(map(str, bond))
            verdict = check_knot(Relation(names, allowed), names[:-1], names[-1])
            excluded = tuple(tuple(map(int, p)) for p in patterns if p not in allowed)
            self.projections[bond] = verdict.is_knot, excluded
        return self.projections[bond]

    def rebuild(self, fixed, reverse):
        key = fixed, reverse
        if key not in self.deletions:
            kept = set(self.all_knots)
            for i in sorted(kept, reverse=reverse):
                trial = kept - {i}
                if not self.extends(trial, fixed):
                    kept = trial
            self.deletions[key] = frozenset(kept)
        return self.deletions[key]

    def minimal(self, core, fixed):
        key = core, fixed
        if key not in self.checked:
            self.checked[key] = not self.extends(core, fixed) and all(
                self.extends(core - {i}, fixed) for i in core
            )
        return self.checked[key]


def self_check():
    pattern = MeetingPattern([(0, 1, 2), (0, 2, 3), (0, 1, 3), (0, 4, 5), (0, 5, 6)])
    short_path = pattern.read_core(frozenset({3, 4}))
    assert SHORT_CYCLE in short_path["recorded_used"]
    assert SHORT_CYCLE not in short_path["same_cycle_used"] and not short_path["cycles"]
    pattern = MeetingPattern([(0, 1, 3), (1, 2, 4), (0, 2, 5)])
    assert UNFILLED in pattern.read_core(frozenset({0, 1, 2}))["recorded_used"]
    assert UNFILLED not in pattern.read_core(frozenset({0}))["recorded_used"]


def count_comparison(shortcuts, nulls, field, labels):
    return {label: [sum(label in r[field] for r in sample) for sample in (shortcuts, nulls)] for label in labels}


def p2_counts(shortcuts, nulls, paired, bases, pairs_at_three):
    return {
        "bases": bases, "pairs_at_three": pairs_at_three, "shortcut_cores_and_null_cores": [len(shortcuts), len(nulls)],
        "present": count_comparison(shortcuts, nulls, "present", PRESENT),
        "core_size_histograms_shortcut_and_null": [dict(sorted(Counter(r["size"] for r in sample).items()))
                                                   for sample in (shortcuts, nulls)],
        "core_sizes_median_and_maximum_shortcut_and_null": [
            [median(r["size"] for r in sample), max(r["size"] for r in sample)] for sample in (shortcuts, nulls)
        ],
        "frozen_implementation_uses": count_comparison(shortcuts, nulls, "recorded_used", USES),
        "stated_same_cycle_uses": count_comparison(shortcuts, nulls, "same_cycle_used", USES),
        "uses_any_shortcut_and_null": [sum(bool(r["recorded_used"]) for r in sample) for sample in (shortcuts, nulls)],
        "uses_any_with_same_cycle_shortcut_and_null": [
            sum(bool(r["same_cycle_used"]) for r in sample) for sample in (shortcuts, nulls)
        ],
        "two_orders_agree_on_frozen_uses": sum(a["recorded_used"] == b["recorded_used"] for a, b in paired),
        "two_orders_agree_on_same_cycle_uses": sum(a["same_cycle_used"] == b["same_cycle_used"] for a, b in paired),
        "one_cycle_at_the_whole_distinction": {
            "use_short_cycle": [sum(SHORT_CYCLE in r["whole_distinction_cycle_used"] for r in s) for s in (shortcuts, nulls)],
            "short_cycle_present": [sum(r["whole_distinction_cycle_present"] for r in s) for s in (shortcuts, nulls)],
            "use_any_departure": [sum(bool(r["whole_distinction_cycle_used"]) for r in s) for s in (shortcuts, nulls)],
            "two_orders_agree": sum(a["whole_distinction_cycle_used"] == b["whole_distinction_cycle_used"] for a, b in paired),
        },
    }


def posthoc_counts(shortcuts, all_shortcut_cores, nulls):
    samples = shortcuts, nulls
    expanded_samples = all_shortcut_cores, nulls
    return {
        "every_core_totals_shortcut_and_null": [len(sample) for sample in expanded_samples],
        "any_three_departures_shortcut_and_null": [sum(r["departure"] for r in sample) for sample in expanded_samples],
        "uses_any_short_cycle_shortcut_and_null": [sum(bool(r["cycles"]) for r in sample) for sample in expanded_samples],
        "held_pairs_of_omitted_knot_first_order_shortcut_and_null": [sum(r["omitted_knot"] for r in s) for s in samples],
        "held_pairs_of_omitted_knot_all_cores_shortcut_and_null": [
            sum(r["omitted_knot"] for r in sample) for sample in expanded_samples
        ],
        "none_of_five_first_order_shortcut_and_null": [sum(not r["recorded_used"] for r in s) for s in samples],
        "among_those_held_pairs_of_omitted_knot_shortcut_and_null": [
            sum(not r["recorded_used"] and r["omitted_knot"] for r in sample) for sample in samples
        ],
        "first_order_shortcut_cores_without_frozen_uses": {
            "count": sum(not r["recorded_used"] for r in shortcuts),
            "uses_any_cycle_of_four": sum(
                not r["recorded_used"] and any(length == 4 for length, _, _ in r["cycles"]) for r in shortcuts
            ),
            "uses_a_short_cycle_at_a_branching_distinction": sum(
                not r["recorded_used"] and any(branch for _, branch, _ in r["cycles"]) for r in shortcuts
            ),
            "uses_a_short_cycle_with_a_branch_incident_on_that_cycle": sum(
                not r["recorded_used"] and any(attached for _, _, attached in r["cycles"]) for r in shortcuts
            ),
            "uses_a_cycle_of_four_at_a_branching_distinction": sum(
                not r["recorded_used"] and any(length == 4 and branch for length, branch, _ in r["cycles"])
                for r in shortcuts
            ),
            "uses_a_cycle_of_four_with_a_branch_incident_on_that_cycle": sum(
                not r["recorded_used"] and (4, True, True) in r["cycles"] for r in shortcuts
            ),
            "cycle_lengths_used_among_those_cores": dict(sorted(Counter(
                length for r in shortcuts if not r["recorded_used"] for length in {c[0] for c in r["cycles"]}
            ).items())),
        },
    }


def run(pilot):
    self_check()
    census = json.loads(CENSUS.read_text())
    runs = {base_key(r): r for r in census["runs"] if r["law"].upper() == "NAE" and len(r["T"]) > 4}
    rows, null_rows = archived_records("rows"), archived_records("null")
    assert set(rows) | set(null_rows) <= set(runs)
    previous = min((k for k in runs if k[0] == "disc"), key=lambda k: (runs[k]["V"], -len(runs[k]["T"])))
    if pilot:
        def readings(k):
            return 2 * sum(len(r["bonds"]) for r in rows[k]) + len(null_rows[k])

        keys = [max((k for k in runs if k[0] == rule), key=readings) for rule in RULES]
    else:
        keys = sorted(runs)

    coverage, problems, leaked = Counter(), [], []
    counts = {rule: Counter() for rule in RULES}
    shortcuts, all_shortcut_cores, nulls, orders = (defaultdict(list) for _ in range(4))
    disc_bases, p1, p1_unseen, p1_seen = [], Counter(), Counter(), Counter()
    disc_crosstab, missing_sampled_nulls, four_cycle_counterexamples = Counter(), [], []
    for key in keys:
        rule = key[0]
        pattern = MeetingPattern(runs[key]["T"])
        steps = {z: steps_from(pattern.neighbors, z) for z in pattern.distinctions}
        counts[rule]["bases"] += 1
        pairs_at_two, pairs_at_three = [], []
        for a, b in combinations(pattern.distinctions, 2):
            if steps[a].get(b) == 2:
                pairs_at_two.append((a, b))
            if steps[a].get(b) == 3:
                pairs_at_three.append((a, b))
        counts[rule]["pairs_at_two"] += len(pairs_at_two)
        counts[rule]["pairs_at_three"] += len(pairs_at_three)
        assert len({(r["steps"], r["x"], r["y"]) for r in rows[key]}) == len(rows[key])
        shortcut_pairs = {(r["x"], r["y"]) for r in rows[key] if r["steps"] == 3}
        assert shortcut_pairs <= set(pairs_at_three)
        if rule == "disc":
            kinds = Counter(label for labels in pattern.labels.values() for label in labels)
            selvage = kinds["path"] + kinds["path of six or more"]
            dist_count = len(pattern.distinctions)
            disc_bases.append({
                "bias": key[1], "seed": key[2], "archived_shortcuts": len(shortcut_pairs),
                "distinctions": dist_count, "on_selvage": selvage,
                "cycle_under_six": kinds["cycle under six"], "cycle_of_six": kinds["cycle of six"],
                "cycle_over_six": kinds["cycle over six"],
                "euler_count": dist_count - len(pattern.pair_bits) + len(pattern.knots),
            })
            disc_crosstab[f"shortcut {bool(shortcut_pairs)}, short cycle {bool(kinds['cycle under six'])}"] += 1

        eligible = [pair for pair in pairs_at_three if pair not in shortcut_pairs]
        sampled = random.Random(1000 + key[2]).sample(eligible, min(30, len(eligible)))
        archived_null_pairs = [(r["x"], r["y"]) for r in null_rows[key]]
        archived_null_set = set(archived_null_pairs)
        assert archived_null_pairs == [pair for pair in sampled if pair in archived_null_set]
        coverage["drawn_null_pairs"] += len(sampled)
        missing_sampled_nulls.extend({"base": key, "pair": pair} for pair in sampled if pair not in archived_null_set)

        footprints = {}
        with Solver(name="lingeling") as solver:
            cases = Exclusions(pattern, solver)
            for row in rows[key] + null_rows[key]:
                is_null = "bond" in row
                sample = "null" if is_null else "shortcut"
                pair = row["x"], row["y"]
                if not is_null and row["steps"] != steps[pair[0]].get(pair[1]):
                    problems.append({"base": key, "pair": pair, "issue": "wrong number of steps"})
                coverage[sample + "_pairs"] += 1
                bonds = [row] if is_null else row["bonds"]
                if rule == "disc" and not is_null:
                    for panel in (p1, p1_seen if key == previous else p1_unseen):
                        panel["shortcut_pairs"] += 1
                        panel["bond_records"] += len(bonds)
                for bond_index, b in enumerate(bonds):
                    bond = tuple(b["bond"])
                    assert bond[:2] == pair and len(bond) == (5 if is_null else row["steps"] + 1)
                    if is_null:
                        assert all(min(steps[pair[0]].get(z, 99), steps[pair[1]].get(z, 99)) <= 2 for z in bond[2:])
                    coverage[sample + "_bond_records"] += 1
                    valid_bond, excluded = cases.projection(bond)
                    assert excluded, (key, bond)
                    values = excluded[0]
                    if not valid_bond or (not is_null and values != tuple(b["excluded"])):
                        problems.append({"base": key, "pair": pair, "bond": bond, "issue": "wrong bond or exclusion",
                                         "canonical_excluded": values})
                    coverage[sample + "_bond_records_passing_knot_test"] += valid_bond
                    fixed = cases.fixed(bond, values)
                    stored = [b] if is_null else b["cores"]
                    assert len(stored) == (1 if is_null else 2)
                    first_bond_uses = []
                    for order, archived in enumerate(stored):
                        core = cases.rebuild(fixed, reverse=bool(order))
                        minimal = cases.minimal(core, fixed)
                        ident = {"base": key, "sample": sample, "pair": pair, "bond": bond,
                                 "bond_index": bond_index, "order": order}
                        coverage[sample + "_cores_rebuilt"] += 1
                        coverage[sample + "_cores_minimal"] += minimal
                        if not minimal:
                            problems.append({**ident, "issue": "reconstructed core failed minimality"})
                        if not is_null:
                            archived_core = frozenset(pattern.knot_index[tuple(t)] for t in archived["knots"])
                            coverage["shortcut_cores_matching_stored_knots"] += core == archived_core
                            original_fixed = cases.fixed(bond, b["excluded"])
                            archived_minimal = cases.minimal(archived_core, original_fixed)
                            coverage["stored_shortcut_cores_minimal"] += archived_minimal
                            if core != archived_core or archived_minimal != archived["minimal"] or not archived_minimal:
                                problems.append({**ident, "issue": "stored core differs or failed minimality",
                                                 "rebuilt": sorted(pattern.knots[i] for i in core),
                                                 "archive_minimal": archived_minimal})
                        if core not in footprints:
                            footprints[core] = pattern.read_core(core)
                        reading = footprints[core]
                        matches = reading["recorded_used"] == set(archived["used"]) and reading["present"] == set(archived["present"])
                        coverage[sample + "_cores_matching_stored_labels"] += matches
                        if not matches:
                            problems.append({**ident, "issue": "stored labels differ",
                                             "rebuilt_used": sorted(reading["recorded_used"]),
                                             "rebuilt_present": sorted(reading["present"])})
                        if reading["recorded_used"] != reading["same_cycle_used"]:
                            leaked.append({**ident, "excluded": values, "core": sorted(pattern.knots[i] for i in core),
                                           "witnesses": reading["split_cycle_leaks"]})
                        if is_null:
                            nulls[rule].append(reading)
                            continue
                        all_shortcut_cores[rule].append(reading)
                        if not bond_index:
                            first_bond_uses.append(reading)
                            if not order:
                                shortcuts[rule].append(reading)
                                if rule == "free" and not reading["recorded_used"] and not any(
                                    length == 4 for length, _, _ in reading["cycles"]
                                ):
                                    four_cycle_counterexamples.append({
                                        **ident, "excluded": values, "core": sorted(pattern.knots[i] for i in core),
                                        "cycles_used": list(pattern.cycles_used(core)),
                                    })
                        if rule == "disc":
                            for panel in (p1, p1_seen if key == previous else p1_unseen):
                                panel["cores"] += 1
                                panel["uses_short_cycle"] += SHORT_CYCLE in reading["same_cycle_used"]
                    if first_bond_uses:
                        orders[rule].append(first_bond_uses)

    return {
        "pilot": pilot, "census_bases": len(keys), "coverage": dict(coverage),
        "pairs_at_two_by_rule": {rule: counts[rule]["pairs_at_two"] for rule in RULES},
        "P1_archived_disc_bonds": {"all": p1, "without_base_seen_before_freeze": p1_unseen,
                                   "base_seen_before_freeze": {"base": previous, **p1_seen}},
        "P2": {rule: p2_counts(shortcuts[rule], nulls[rule], orders[rule], counts[rule]["bases"],
                               counts[rule]["pairs_at_three"]) for rule in RULES},
        "posthoc": {
            "by_rule": {rule: posthoc_counts(shortcuts[rule], all_shortcut_cores[rule], nulls[rule]) for rule in RULES},
            "free_first_order_cores_using_no_frozen_departure_and_no_cycle_of_four": sorted(
                four_cycle_counterexamples, key=lambda r: (len(r["core"]), r["base"], r["pair"])
            )[:3],
            "disc_bases_shortcut_and_short_cycle_crosstab": dict(disc_crosstab),
            "disc_bases": disc_bases,
        },
        "archived_record_disagreements": problems,
        "short_cycle_uses_from_wrong_split_component": leaked,
        "drawn_null_pairs_without_archived_bond": missing_sampled_nulls,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true", help="check one base per rule and print a compact summary")
    args = parser.parse_args()
    start = perf_counter()
    result = run(args.pilot)
    if not args.pilot:
        (HERE / "core_readings.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"coverage": result["coverage"],
                      "archive_disagreements": len(result["archived_record_disagreements"]),
                      "wrong_split_component": len(result["short_cycle_uses_from_wrong_split_component"])}))
    peak_mib = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
    print(f"{perf_counter() - start:.2f} seconds, peak {peak_mib:.1f} MiB", file=sys.stderr)


if __name__ == "__main__":
    main()
