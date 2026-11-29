"""Check all witnessing bond choices on the specified archived four-step pairs.

The pair list is fixed by the archive. Complete allowed states witness freedom
and satisfiability decides every remaining projection pattern. The core check
covers every excluded pattern up to simultaneous reversal of its values.
"""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from contextlib import ExitStack
from gzip import open as gzip_open
from itertools import combinations, permutations
import json
from pathlib import Path
from time import perf_counter

import numpy as np
from pysat.solvers import Solver

from core_audit import PRE_READ_FREE, ExactReader, Pattern, avoidance, check
from shortcut_replay import MeetingPattern, Projector, SOLVER, projected_rows


HERE = Path(__file__).resolve().parent
KEPT = "kept ruler"
FREE = "free growth"
SHORT_OR_ODD = "fewer than six or odd"
ODD_ABOVE_SIX = "odd above six"


def pairs_in(row, kind):
    reading = row[f"{kind} read"]
    return reading["by steps"]["4"]["shortcuts"] if reading else []


def candidates_for_pair(projector, pair, suffixes, masks, input_triples, counts):
    x, y = pair
    for width in (3, 4, 5):
        extra = suffixes[width]
        eligible = ((extra != x) & (extra != y)).all(axis=1)
        counts[f"candidate sets of size {width}"] += int(eligible.sum())
        if width >= 4:
            members = (x, y, *extra.T)
            for triple in combinations(members, 3):
                eligible &= ~input_triples[triple]
        selected = np.flatnonzero(eligible)
        counts[f"sets of size {width} screened by witnesses and satisfiability"] += len(selected)
        yield from projector.constrained_suffixes(x, y, extra[selected], masks[width], selected)


def audit_base(row, kind, pairs):
    started = perf_counter()
    identity = {"kind": kind, "closing bias": row["bias"], "seed": row["seed"],
                "free endpoint read before freeze": kind == FREE and (row["bias"], row["seed"]) in PRE_READ_FREE}
    knots = row[kind]["T"]
    pattern = Pattern(knots)
    base = MeetingPattern(knots)
    suffixes = {width: np.asarray(list(combinations(range(base.n), width - 2)), dtype=np.int16)
                for width in (3, 4, 5)}
    input_triples = np.zeros((base.n,) * 3, dtype=bool)
    for knot in base.knots:
        for order in permutations(knot):
            input_triples[order] = True
    marked = {SHORT_OR_ODD: {x for x, count in pattern.closed.items() if count < 6 or count % 2}}
    if kind == KEPT:
        marked[ODD_ABOVE_SIX] = {x for x, count in pattern.closed.items() if count > 6 and count % 2}

    counts = Counter()
    witnesses = []
    exclusions_by_bond = {}
    occurrence_count_by_bond = Counter()
    alternate_count_by_bond = Counter()
    with ExitStack() as stack:
        solver = stack.enter_context(Solver(name=SOLVER, bootstrap_with=base.clauses))
        projector = Projector(base, solver)
        exact = ExactReader(pattern, stack)
        masks = {width: projector.witnessed(extra, width - 2) for width, extra in suffixes.items()}
        for reading in pairs:
            pair = reading["x"], reading["y"]
            xy = base.indices(pair)
            check(int(base.distance[xy]) == 4, "four-step pair", (identity, pair))
            counts["candidate sets of size 2"] += 1
            check(len(projected_rows(solver, xy)) == 4, "free pair", (identity, pair))
            bonds = []
            for candidate in candidates_for_pair(projector, xy, suffixes, masks, input_triples, counts):
                named = base.labels(candidate)
                key = tuple(sorted(named))
                if key not in exclusions_by_bond:
                    is_bond, excluded = exact.projection(key)
                    check(bool(excluded), "screened exclusion", (identity, key))
                    exclusions_by_bond[key] = excluded if is_bond else []
                if exclusions_by_bond[key]:
                    bonds.append(named)
                    occurrence_count_by_bond[key] += 1
            recorded = tuple(reading["bond"])
            check(bool(bonds) and bonds[0] == recorded, "recorded first witnessing bond", (identity, pair))
            for alternate in bonds[1:]:
                alternate_count_by_bond[tuple(sorted(alternate))] += 1
            witnesses.append({"pair": pair, "bonds in ascending size and then lexicographic order": bonds})
            counts["shortcut pairs"] += 1
            counts["shortcut pairs with alternate bonds"] += len(bonds) > 1
            for bond in bonds:
                counts[f"pair and bond occurrences of size {len(bond)}"] += 1
        counts["screening solver calls"] = projector.calls
        counts["canonical checks on constrained sets"] = len(exclusions_by_bond)
        counts["distinct bonds in the base"] = len(occurrence_count_by_bond)
        counts["distinct bonds used as an alternate"] = len(alternate_count_by_bond)
        counts["alternate pair and bond occurrences"] = sum(alternate_count_by_bond.values())
        counts["all pair and bond occurrences"] = sum(occurrence_count_by_bond.values())
        features = {feature: Counter() for feature in marked}
        failures = defaultdict(list)
        for key in sorted(occurrence_count_by_bond):
            excluded = exclusions_by_bond[key]
            check(all(tuple(not value for value in assignment) in excluded for assignment in excluded),
                  "excluded patterns are paired by simultaneous reversal", (identity, key))
            for feature, distinctions in marked.items():
                tally = features[feature]
                tally["excluded patterns on distinct bonds"] += len(excluded)
                avoids = False
                for assignment in excluded:
                    if assignment[0]:
                        continue
                    tally["excluded pattern classes on distinct bonds checked"] += 1
                    avoiding_core, choices = avoidance(exact, key, distinctions, exact.pins(key, assignment))
                    tally["maximal-choice satisfiability calls"] += choices
                    if avoiding_core is not None:
                        tally["excluded pattern classes with an avoiding core"] += 1
                        avoids = True
                        failures[feature].append({"bond": key, "excluded": assignment, "core": avoiding_core,
                                                  "closed distinctions used": pattern.cycle_uses(avoiding_core),
                                                  "pair and bond occurrences": occurrence_count_by_bond[key],
                                                  "alternate pair and bond occurrences": alternate_count_by_bond[key]})
                tally["distinct bonds with an avoiding core"] += avoids
                if avoids:
                    tally["alternate pair and bond occurrences with an avoiding core"] += alternate_count_by_bond[key]

    for tally in features.values():
        tally.setdefault("excluded pattern classes with an avoiding core", 0)
        tally.setdefault("alternate pair and bond occurrences with an avoiding core", 0)
    seconds = perf_counter() - started
    print(f"{kind}, closing bias {row['bias']}, seed {row['seed']}: {len(pairs)} pairs, "
          f"{counts['all pair and bond occurrences']} pair and bond occurrences, {seconds:.2f} seconds", flush=True)
    return dict(identity, distinctions=base.n, counts=dict(counts),
                avoidance={feature: dict(tally) for feature, tally in features.items()},
                counterexamples=dict(failures), pair_and_bond_occurrences=witnesses)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true", help="time one kept and three free pairs without writing a file")
    args = parser.parse_args()
    with gzip_open(HERE.parent / "results.json.gz", "rt") as source:
        archive = json.load(source)
    kept_rows = [row for row in archive if pairs_in(row, KEPT)]
    free_rows = [row for row in archive if pairs_in(row, FREE)]
    worst_free = max(free_rows, key=lambda row: len(pairs_in(row, FREE)))
    if args.smoke:
        most_kept = max(kept_rows, key=lambda row: len(pairs_in(row, KEPT)))
        audit_base(most_kept, KEPT, pairs_in(most_kept, KEPT)[:1])
        audit_base(worst_free, FREE, pairs_in(worst_free, FREE)[:3])
        return

    kept = [audit_base(row, KEPT, pairs_in(row, KEPT)) for row in kept_rows]
    free = [audit_base(row, FREE, pairs_in(row, FREE)) for row in free_rows]
    pre_read = [result for result in free if result["free endpoint read before freeze"]]
    other_free = [result for result in free if not result["free endpoint read before freeze"]]
    check(len(pre_read) == len(PRE_READ_FREE), "free endpoint pre-read roster", PRE_READ_FREE)
    most_shortcuts = max(free, key=lambda result: result["counts"]["shortcut pairs"])
    groups = {
        "all": kept + free,
        "all after free pre-read exclusion": kept + other_free,
        KEPT: kept,
        FREE: free,
        "free growth read before freeze": pre_read,
        "free growth outside pre-read bases": other_free,
        "free endpoint with the most shortcuts": [most_shortcuts],
    }
    summary = {}
    for name, group in groups.items():
        counts = Counter()
        avoidance_counts = defaultdict(Counter)
        for result in group:
            counts.update(result["counts"])
            for feature, tally in result["avoidance"].items():
                avoidance_counts[feature].update(tally)
        summary[name] = {"endpoint bases": len(group), "counts": dict(counts),
                         "avoidance": {feature: dict(tally) for feature, tally in avoidance_counts.items()}}
        print(f"{name}: {len(group)} endpoints, {counts['shortcut pairs']} pairs, "
              f"{counts['all pair and bond occurrences']} pair and bond occurrences", flush=True)
    output = {
        "scope": "Every four-step shortcut pair in the archived endpoint lists",
        "short bonds": "All distinction sets of up to five containing the fixed pair, checked by K1–K3",
        "weighting": "Pair and bond occurrences count a bond once per pair and endpoint. Avoidance counts each bond once per endpoint, then one representative per complementary excluded pattern class.",
        "not enumerated": "Candidate proposals, pairs absent from the archived shortcut lists, and bonds above size five",
        "free endpoints read before freeze (closing bias and seed)": sorted(PRE_READ_FREE),
        "free endpoint with the most shortcuts (closing bias and seed)": [most_shortcuts["closing bias"], most_shortcuts["seed"]],
        "summary": summary,
        "endpoints": kept + free,
    }
    (HERE / "alternate_bonds.json").write_text(json.dumps(output, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
