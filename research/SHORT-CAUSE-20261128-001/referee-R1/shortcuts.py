"""Rebuild the two- and three-step shortcuts from archived knot patterns.

Enumerate unordered distinction sets once. A complete allowed state can
witness a projected pattern. Every pattern still unwitnessed is decided by
satisfiability. Global complementation preserves the not-all-equal law, so
checking the patterns with the first bit zero decides the other half as well.

A base has a state by direct satisfiability. On sets of four, K2 holds
exactly when all four triples are free. A set of four can contribute to the
requested shortcut census only if it contains a pair three steps apart.
The checks of every pair and triple also decide faithfulness and the bonds
of three. The separate enumeration on the smallest base of each rule checks
patterns over assumptions without using the table of states.

Reconcile archive outputs only after classifying a base. One incidence
means one unordered pair and one bond in one base. The result retains each
shortcut pair and all its bonds, including those omitted by the original
free and open readings, and uses hashes for the larger pair populations.
"""

from argparse import ArgumentParser
from collections import defaultdict, deque
import gzip
from hashlib import sha256
from itertools import combinations, product
import json
from math import comb
from pathlib import Path
from random import Random
from resource import RUSAGE_SELF, getrusage
from time import perf_counter

import numpy as np
from knotlab.knots import check_knot
from knotlab.relations import Relation
from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
CENSUS = (HERE.parents[2] / "artifacts" / "GROW-COUNT-20261111-001A" /
          "GROW-COUNT-20261111-001A-E001_count_from_growth" / "census.json")
RULES = ("free", "open", "disc")
PATTERNS = {width: tuple(product((0, 1), repeat=width)) for width in range(2, 6)}
PHASE_STATES = 256


def identity(row):
    return row["rule"], row["bias"], row["seed"]


def read_json(path):
    return json.loads(path.read_text())


def read_rows(path):
    with gzip.open(path, "rt") as stream:
        for line in stream:
            yield json.loads(line)


def digest(obj):
    return sha256(json.dumps(obj, separators=(",", ":")).encode()).hexdigest()


def complement(pattern):
    return tuple(1 - value for value in pattern)


def verify_knot(width, excluded):
    names = tuple(str(i) for i in range(width))
    relation = Relation(names, frozenset(set(PATTERNS[width]) - set(excluded)))
    return check_knot(relation, names[:-1], names[-1]).is_knot


class Base:
    def __init__(self, row):
        self.key = identity(row)
        self.distinctions = sorted({x for knot in row["T"] for x in knot})
        self.indices = {x: i for i, x in enumerate(self.distinctions)}
        self.n = len(self.distinctions)
        self.knots = {tuple(sorted(self.indices[x] for x in knot)) for knot in row["T"]}
        assert len(self.knots) == len(row["T"]) and all(len(set(t)) == 3 for t in self.knots)
        self.clauses = []
        adjacent = [set() for _ in self.distinctions]
        for knot in sorted(self.knots):
            self.clauses.extend([[x + 1 for x in knot], [-x - 1 for x in knot]])
            for x, y in combinations(knot, 2):
                adjacent[x].add(y)
                adjacent[y].add(x)
        self.steps = np.full((self.n, self.n), -1, dtype=np.int16)
        for start in range(self.n):
            self.steps[start, start] = 0
            pending = deque([start])
            while pending:
                x = pending.popleft()
                for y in adjacent[x]:
                    if self.steps[start, y] < 0:
                        self.steps[start, y] = self.steps[start, x] + 1
                        pending.append(y)
        self.pairs = list(combinations(range(self.n), 2))
        self.by_steps = {d: [p for p in self.pairs if self.steps[p] == d] for d in (2, 3)}

    def labels(self, members):
        return tuple(self.distinctions[i] for i in members)


class Projections:
    def __init__(self, base, solver):
        self.base = base
        self.solver = solver
        self.calls = 0
        self.phase_calls = 0
        rng = Random(9419)
        states = []
        for _ in range(PHASE_STATES):
            phases = [-i - 1 if rng.getrandbits(1) else i + 1 for i in range(base.n)]
            solver.set_phases(phases)
            self.phase_calls += 1
            if not solver.solve():
                raise ValueError(f"The base has no allowed state: {base.key}")
            state = tuple(int(literal > 0) for literal in solver.get_model())
            assert len(state) == base.n
            assert all(len({state[i] for i in knot}) == 2 for knot in base.knots)
            states.extend((state, complement(state)))
        self.unique_states = len(set(states))
        packed = np.packbits(np.asarray(states, dtype=np.uint8).T, axis=1)
        ones = np.ascontiguousarray(packed).view(np.uint64)
        self.signed = np.stack((~ones, ones), axis=1)
        self.left, self.right = np.asarray(base.pairs).T
        self.starts = self.left.searchsorted(np.arange(base.n + 1))
        self.pair_states = np.stack([
            self.signed[self.left, x] & self.signed[self.right, y]
            for x, y in PATTERNS[2]
        ], axis=1)

    def extends(self, members, pattern):
        self.calls += 1
        return self.solver.solve(assumptions=[i + 1 if bit else -i - 1
                                              for i, bit in zip(members, pattern)])

    def pair_exclusions(self):
        cannot = defaultdict(list)
        for row, p in np.argwhere(~self.pair_states[:, :2].any(axis=-1)):
            pair = self.base.pairs[row]
            pattern = PATTERNS[2][p]
            if not self.extends(pair, pattern):
                cannot[pair].extend((pattern, complement(pattern)))
        return set(cannot)

    def exclusions(self, pair_index, suffixes, suffix_states, width):
        left = self.pair_states[pair_index, :2]
        witnessed = (left[None, :, None, :] & suffix_states[:, None, :, :]).any(axis=-1)
        missing = ~witnessed.reshape(len(suffixes), 1 << (width - 1))
        prefix = self.base.pairs[pair_index]
        cannot = defaultdict(list)
        for row, p in np.argwhere(missing):
            members = prefix + tuple(map(int, suffixes[row]))
            pattern = PATTERNS[width][p]
            if not self.extends(members, pattern):
                cannot[members].extend((pattern, complement(pattern)))
        return cannot

    def triples(self):
        result = {}
        for i, (_, b) in enumerate(self.base.pairs):
            suffixes = np.arange(b + 1, self.base.n)[:, None]
            if len(suffixes):
                result.update(self.exclusions(i, suffixes, self.signed[b + 1:], 3))
        return result

    def fours(self, constrained_triples):
        base = self.base
        constrained = np.zeros((base.n, base.n, base.n), dtype=bool)
        for triple in constrained_triples:
            constrained[triple] = True
        apart = base.steps == 3
        checked = 0
        result = {}
        for i, (a, b) in enumerate(base.pairs):
            start = self.starts[b + 1]
            c, d = self.left[start:], self.right[start:]
            relevant = (apart[a, b] | apart[a, c] | apart[a, d] | apart[b, c] | apart[b, d] | apart[c, d])
            k2 = ~(constrained[a, b, c] | constrained[a, b, d] | constrained[a, c, d] | constrained[b, c, d])
            selected = (relevant & k2).nonzero()[0] + start
            if len(selected):
                suffixes = np.stack((self.left[selected], self.right[selected]), axis=1)
                checked += len(selected)
                result.update(self.exclusions(i, suffixes, self.pair_states[selected], 4))
        return checked, result


def plain_smallest(base):
    """Rebuild the shortcut pair sets with direct SAT and no witness table."""
    calls = 0
    with Solver(name="maplechrono", bootstrap_with=base.clauses) as solver:
        def constrained(members):
            nonlocal calls
            for bits in PATTERNS[len(members)][:1 << (len(members) - 1)]:
                calls += 1
                if not solver.solve(assumptions=[i + 1 if bit else -i - 1 for i, bit in zip(members, bits)]):
                    return True
            return False

        tied_pairs = {p for p in base.pairs if constrained(p)}
        constrained_triples = {t for t in combinations(range(base.n), 3) if constrained(t)}
        result = defaultdict(set)
        for triple in constrained_triples:
            pairs = list(combinations(triple, 2))
            if tied_pairs.isdisjoint(pairs):
                for pair in pairs:
                    d = int(base.steps[pair])
                    if d in (2, 3):
                        result[d].add(pair)
        # Each set of four is examined at most once, even when it holds two
        # or more three-step pairs. A previous witness settles those pairs.
        target = set(base.by_steps[3])
        for members in combinations(range(base.n), 4):
            undecided = target.intersection(combinations(members, 2)) - result[3]
            if (undecided and constrained_triples.isdisjoint(combinations(members, 3))
                    and constrained(members)):
                result[3].update(undecided)
    return result, calls


def incidences(base, tied_pairs, triples, fours):
    result = defaultdict(list)
    for members, excluded in (*triples.items(), *fours.items()):
        if len(members) == 3 and not tied_pairs.isdisjoint(combinations(members, 2)):
            continue
        assert verify_knot(len(members), excluded), (base.key, base.labels(members), excluded)
        for pair in combinations(members, 2):
            steps = int(base.steps[pair])
            if steps in (2, 3) and len(members) <= steps + 1:
                extras = tuple(x for x in members if x not in pair)
                ordered = pair + extras
                order = tuple(members.index(x) for x in ordered)
                patterns = sorted(tuple(pattern[i] for i in order) for pattern in excluded)
                result[steps, base.labels(pair)].append((base.labels(ordered), patterns))
    for bonds in result.values():
        bonds.sort(key=lambda item: (len(item[0]), item[0]))
    return result


def reconcile(base, found, archived, nulls, projection):
    actual = set(found)
    stored = {(row["steps"], (row["x"], row["y"])): row["bonds"] for row in archived}
    assert len(stored) == len(archived), base.key
    bad_bonds, bad_patterns = [], []
    for k in sorted(actual & stored.keys()):
        expected = found[k] if base.key[0] == "disc" and k[0] == 3 else found[k][:1]
        stored_bonds = [tuple(row["bond"]) for row in stored[k]]
        matching = [members for members, _ in expected] == stored_bonds
        if not matching:
            bad_bonds.append(k)
            continue
        for (members, excluded), row in zip(expected, stored[k]):
            if tuple(row["excluded"]) != excluded[0]:
                bad_patterns.append((k, members))

    bad_nulls = []
    for row in nulls:
        pair = row["x"], row["y"]
        a, b = (base.indices[x] for x in pair)
        members = tuple(base.indices[x] for x in row["bond"])
        reasons = []
        if base.steps[a, b] != 3 or (3, pair) in actual:
            reasons.append("pair is outside the three-step non-shortcuts")
        if len(set(members)) != 5 or not {a, b} <= set(members):
            reasons.append("bond has wrong size or does not hold the pair")
        else:
            if any(all(not 0 <= base.steps[x, y] <= 2 for y in (a, b)) for x in members):
                reasons.append("bond has a distinction outside the stated two-step search")
            excluded = []
            for pattern in PATTERNS[5][:16]:
                if not projection.extends(members, pattern):
                    excluded.extend((pattern, complement(pattern)))
            if not verify_knot(5, excluded):
                reasons.append("stored bond fails K1–K3")
        if reasons:
            bad_nulls.append((pair, reasons))
    return {
        "shortcut_pairs_only_here": sorted(actual - stored.keys()),
        "shortcut_pairs_only_in_archive": sorted(stored.keys() - actual),
        "archive_bond_differences": bad_bonds,
        "archive_first_excluded_pattern_differences": bad_patterns,
        "archive_bond_incidences": sum(map(len, stored.values())),
        "stored_non_shortcut_pairs_checked_with_their_bonds": len(nulls),
        "stored_non_shortcut_differences": bad_nulls,
    }


def classify(base, archived, archived_base, nulls, plain):
    start = perf_counter()
    with Solver(name="maplesat", bootstrap_with=base.clauses) as solver:
        p = Projections(base, solver)
        tied_pairs = p.pair_exclusions()
        triple_exclusions = p.triples()
        four_candidates, four_exclusions = p.fours(triple_exclusions)
        found = incidences(base, tied_pairs, triple_exclusions, four_exclusions)
        reconciliation = reconcile(base, found, archived, nulls, p)
    extras = triple_exclusions.keys() - base.knots
    missing = base.knots - triple_exclusions.keys()
    changes = [t for t in base.knots & triple_exclusions.keys()
               if set(triple_exclusions[t]) != {(0, 0, 0), (1, 1, 1)}]
    plain_result = None
    if plain:
        plain_start = perf_counter()
        direct, calls = plain_smallest(base)
        direct_rows = {(d, base.labels(pair)) for d in (2, 3) for pair in direct[d]}
        plain_result = {"only_plain": sorted(direct_rows - found.keys()),
                        "only_witness_accelerated": sorted(found.keys() - direct_rows),
                        "calls": calls, "seconds": round(perf_counter() - plain_start, 3)}
        print(f"{base.key}, direct check: {plain_result}", flush=True)
    pair_counts = {d: len(base.by_steps[d]) for d in (2, 3)}
    shortcut_counts = {d: sum(steps == d for steps, _ in found) for d in (2, 3)}
    observed_counts = {"distinctions": base.n, "knots": len(base.knots)}
    expected_counts = {k: archived_base[k] for k in observed_counts}
    for d in (2, 3):
        observed_counts[f"pairs at {d}"] = pair_counts[d]
        observed_counts[f"shortcuts at {d}"] = shortcut_counts[d]
        expected_counts[f"pairs at {d}"] = archived_base["counts"].get(f"pairs at {d}", 0)
        expected_counts[f"shortcuts at {d}"] = archived_base["counts"].get(f"shortcuts at {d}", 0)
    reconciliation["archive_base_count_differences"] = {
        k: [value, expected_counts[k]] for k, value in observed_counts.items() if value != expected_counts[k]
    }
    print(f"{base.key}, {base.n} distinctions: {shortcut_counts}, {four_candidates} four-sets, "
          f"{p.calls} SAT queries, {perf_counter() - start:.2f} s", flush=True)
    return {
        "base": base.key, "distinctions": base.n, "knots": len(base.knots),
        "faithful": not (tied_pairs or extras or missing or changes),
        "nonfree_pairs": sorted(base.labels(pair) for pair in tied_pairs),
        "non_knot_constrained_triples": sorted(base.labels(t) for t in extras),
        "unconstrained_knots": sorted(base.labels(t) for t in missing),
        "knot_projections_excluding_additional_patterns": sorted(base.labels(t) for t in changes),
        "all_pairs_checked_for_freedom": len(base.pairs),
        "all_triples_checked_for_freedom": comb(base.n, 3),
        "pairs_at_steps": pair_counts,
        "pair_sha256_at_steps": {d: digest([base.labels(pair) for pair in base.by_steps[d]]) for d in (2, 3)},
        "shortcut_counts_at_steps": shortcut_counts,
        "four_sets_with_a_three_step_pair_and_free_triples": four_candidates,
        "unique_bonds_of_four_through_three_step_pairs": len(four_exclusions),
        "bond_incidences_at_steps": {d: sum(len(bonds) for (steps, _), bonds in found.items() if steps == d)
                                     for d in (2, 3)},
        "shortcut_rows": [(d, pair, found[d, pair]) for d, pair in sorted(found)],
        "plain_enumeration_on_the_smallest_base": plain_result,
        "witness_states": p.unique_states, "phase_calls": p.phase_calls, "pattern_sat_queries": p.calls,
        "reconciliation": reconciliation, "seconds": round(perf_counter() - start, 3),
    }


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true", help="time a smallest base of each rule without saving")
    args = parser.parse_args()
    start = perf_counter()
    runs = [r for r in read_json(CENSUS)["runs"] if r["law"].casefold() == "nae"]
    base_rows = read_json(STUDY / "bases.json")
    archived_bases = {identity(row): row for row in base_rows}
    archived = defaultdict(list)
    nulls = defaultdict(list)
    for row in read_rows(STUDY / "rows.jsonl.gz"):
        archived[identity(row)].append(row)
    for row in read_rows(STUDY / "null.jsonl.gz"):
        nulls[identity(row)].append(row)

    excluded = [Base(row) for row in runs if len(row["T"]) <= 4]
    bases = [Base(row) for row in runs if len(row["T"]) > 4]
    assert len({b.key for b in bases + excluded}) == len(runs)
    assert all(not any(b.by_steps.values()) for b in excluded)
    assert len(archived_bases) == len(base_rows)
    assert (archived.keys() | nulls.keys()) <= archived_bases.keys() == {b.key for b in bases}
    minimum_sizes = {rule: min(b.n for b in bases if b.key[0] == rule) for rule in RULES}
    smallest = {b.key for b in bases if b.n == minimum_sizes[b.key[0]]}
    if args.pilot:
        # Time three sizes with the direct check, plus the largest size with
        # the witness table. The complete execution repeats these cases.
        smallest = {min(key for key in smallest if key[0] == rule) for rule in RULES}
        largest = max(bases, key=lambda b: (b.n, b.key)).key
        bases = [b for b in bases if b.key in smallest | {largest}]
    results = [classify(b, archived[b.key], archived_bases[b.key], nulls[b.key], plain=b.key in smallest) for b in bases]
    totals = {}
    for rule in RULES:
        rows = [r for r in results if r["base"][0] == rule]
        totals[rule] = {"bases": len(rows), "faithful_bases": sum(r["faithful"] for r in rows),
                        "pairs_at_steps": {d: sum(r["pairs_at_steps"][d] for r in rows) for d in (2, 3)},
                        "shortcuts_at_steps": {d: sum(r["shortcut_counts_at_steps"][d] for r in rows) for d in (2, 3)},
                        "bond_incidences_at_steps": {d: sum(r["bond_incidences_at_steps"][d] for r in rows) for d in (2, 3)},
                        "stored_non_shortcut_checks": sum(r["reconciliation"]["stored_non_shortcut_pairs_checked_with_their_bonds"]
                                                          for r in rows)}
    duration = round(perf_counter() - start, 3)
    peak = round(getrusage(RUSAGE_SELF).ru_maxrss / 1024, 1)
    print(f"{len(bases)} bases, {duration} s, peak {peak} MiB: {totals}", flush=True)
    if not args.pilot:
        archive_paths = (CENSUS, STUDY / "bases.json", STUDY / "rows.jsonl.gz", STUDY / "null.jsonl.gz")
        output = {"source_sha256": {path.name: sha256(path.read_bytes()).hexdigest() for path in archive_paths},
                  "excluded_bases_with_no_two_or_three_step_pairs": len(excluded),
                  "totals": totals, "seconds": duration, "peak_MiB": peak, "bases": results}
        (HERE / "shortcuts.json").write_text(json.dumps(output, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
