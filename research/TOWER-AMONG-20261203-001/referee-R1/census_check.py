"""Rebuild each recorded single-knot census and compare its rows by knot.

The stage comes from the paired A/B word and the permitted C words in the
study's definition. The added knot and its copy are generated before the
recorded verdict is read. The independent gate reads partial assignments.
The majority reader pins the projected word or omits one law at a time.
One baseline deletion witness per law suffices when it also satisfies the
addition, and all unresolved deletions use the full majority reader.
"""

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import cache
from itertools import combinations, permutations, product
import json
from math import comb
from pathlib import Path
from time import perf_counter

from reader import Readings, TowerGate, digits, embed, gate, neighborhoods, top_laws, tower


HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out"
FILES = (
    ("census_h1", "P6", 1, "three", 0),
    ("census_h2", "P6", 2, "three", 0),
    ("census_pair_h1", "P6", 1, "pair", 0),
    ("census_pair_h2", "P6", 2, "pair", 0),
    ("census_s6_h1", "S6", 1, "three", 0),
    ("census_s6_h2", "S6", 2, "three", 0),
    ("census_s6pair_h1", "S6", 1, "pair", 0),
    *((f"census_s6_h1_copy{copy}", "S6", 1, "three", copy) for copy in range(6)),
)


@dataclass
class Baseline:
    deletion_witnesses: dict
    below: set
    top: set
    crossings: tuple


@cache
def baseline(height, pattern):
    leaves, _ = tower(height, pattern)
    with Readings(height, leaves, pattern) as readings:
        witnesses = readings.deletion_witnesses()
        below = readings.below_words()
        top = readings.top_words()
        crossings = readings.crossings()
    assert len(witnesses) == len(leaves)
    assert len(top) == 6 and all(bound == total for _, bound, total in crossings)
    return Baseline(witnesses, below, top, crossings)


def can_extend(state, knot):
    bits = [state[x] for x in knot if x < len(state)]
    return len(bits) < len(knot) or min(bits) != max(bits)


def compare(expected, observed, context, mismatches):
    if expected != observed:
        mismatches.append({"context": context, "recorded": expected, "rebuilt": observed})


def compare_fields(row, independently_found, context, mismatches):
    # Normalise tuple-valued results to the JSON representation before comparison.
    results = json.loads(json.dumps(independently_found))
    for key, value in results.items():
        compare(row.get(key), value, (*context, key), mismatches)


def read_core(readings, height, pattern, outside, spare):
    active = list(readings.active)
    omitted = []
    # Once omission of a law frees the top, further removals cannot restore
    # the bound. A single pass over the initially spare laws suffices.
    for i in spare:
        trial = [j for j in active if j != i]
        if readings.top_bound(trial):
            active = trial
            omitted.append(readings.knots[i])
    assert omitted and readings.active[-1] in active
    return {
        "tower laws": len(active) - 1,
        "neighbours": 1,
        "every knot needed": len(readings.needed(active)) == len(active),
        "crossings bound": readings.crossings(active),
        "through the gate": TowerGate(height, pattern, omit=omitted).add(outside).kept,
        "neighbours kept": [outside],
    }


def read_stage(height, pattern, outside):
    laws, _ = tower(height, pattern)
    reference = baseline(height, pattern)
    with Readings(height, laws + (outside,), pattern) as readings:
        unresolved = [i for i, law in enumerate(laws) if not can_extend(reference.deletion_witnesses[law], outside)]
        still_needed = set(readings.needed(candidates=unresolved))
        spare = [i for i in unresolved if laws[i] not in still_needed]
        top = readings.top_words()
        below = readings.below_words(candidates=reference.below)
        record = {
            "top bound": not any(len(set(word)) == 1 for word in top),
            "top words": len(top),
            "tower laws needed at the top": len(laws) - len(spare),
            "neighbours needed at the top": 0,  # The intact tower binds the top.
            "crossings bound": reference.crossings,  # Every crossing is already bound by the intact tower.
            "words below the top": len(below),
            "words below the top, tower alone": len(reference.below),
            "neighbours restrict the readings below the top": below != reference.below,
            # Each unlisted native triple was free in the base. A pair knot
            # always has an extension. The passing gate leaves the outside
            # law's own relation exactly NAE in either case.
            "neighbours restrict the tower": outside[-1] < readings.n,
            "tower restricts the neighbours": False,
        }
        if spare:
            record["tower laws not needed"] = [laws[i] for i in spare]
            record["thinned, neighbours dropped first"] = {
                "tower laws": len(laws),
                "neighbours": 0,
                "every knot needed": True,
                "crossings bound": reference.crossings,
                "through the gate": True,
                "neighbours kept": [],
            }
            record["thinned, tower laws dropped first"] = read_core(readings, height, pattern, outside, spare)
        implied_by_others = readings.implied(candidates=spare)
    return record, implied_by_others


def removal_options(height, knot, pattern="P6"):
    side = 3**height
    a, b, c = knot
    if a >= side or b != a + side or c < 2 * side:
        return ()
    c_word = c - 2 * side
    block = c_word // 3
    options = set(neighborhoods(height, pattern)[a])
    if c_word in options:
        return ()
    choices = [2 * side + q for q in range(3 * block, 3 * block + 3) if q in options]
    if len(choices) != 2:
        return ()
    return tuple((a, b, q) for q in choices)


def s6_removals(height, knot):
    choices = removal_options(height, knot, "S6")
    if choices:
        return choices
    side = 3**height
    a, b, c = knot
    if not (a < 2 * side <= b < c < 3 * side and b % 3 == 1 and c == b + 1):
        return ()
    p = a % side
    options = neighborhoods(height, "S6")[p]
    # The local C block has a 0 member and exactly one of members 1 and 2
    # in the A/B word's allowed C set. With the 0 member present, NAE with
    # both nonzero members forces a second C value opposed to equal A/B.
    return tuple((p, side + p, q) for q in (b, c) if q - 2 * side in options)


def check_removals(height, knot, original_choices):
    laws, _ = tower(height)
    opts = []
    for choice in original_choices:
        core = tuple(law for law in laws if law != choice) + (knot,)
        gate_result = TowerGate(height, omit=(choice,)).add(knot)
        with Readings(height, core) as readings:
            top = readings.top_words()
            needed = len(readings.needed())
            crossing = readings.crossings()
        opts.append({"removed": choice, "kept by gate": gate_result.kept, "knots": len(core),
                     "need at top": needed, "top words": len(top), "crossings bound": crossing,
                     "strict": (len(top) == 6 and needed == len(core)
                                and all(bound == count for _, bound, count in crossing))})
    return opts


def p6_formula(height, knot):
    side = 3**height
    a, b, c = knot
    if c >= 3 * side:
        return "refused beside the tower" if a >= 2 * side else "harmless"
    if a >= 2 * side:
        return "refused beside the tower"
    if b >= 2 * side:
        # The independent test uses the forced C sets, or equivalently the
        # per-letter common choice count. The lone common word must be the
        # word of the A/B member for the start to pass.
        q, r = b - 2 * side, c - 2 * side
        opposite = all(x != y for x, y in zip(digits(q, height), digits(r, height)))
        options = neighborhoods(height)[a % side]
        if opposite and q in options and r in options:
            return "refused by the grown stage"
        return "refused beside the tower"
    if c < 2 * side and a < side <= c and (a + side in (b, c) or b + side == c):
        return "refused beside the tower"
    if removal_options(height, knot):
        return "takes a law's place"
    return "harmless"


def p6_formula_counts(height, family):
    size = 3**height
    if family == "pair":
        refused = comb(size, 2)
        return {"CCo": refused}, {"refused beside the tower": refused, "harmless": comb(3 * size, 2) - refused}
    opposite_sets = size * 2**(height - 1)
    paired_with_two_cs = size * comb(size, 2) - opposite_sets
    matched_ab_and_third = size * (size - 1)
    groups = {"CCC": comb(size, 3), "ACC": paired_with_two_cs, "BCC": paired_with_two_cs,
              "AAB": matched_ab_and_third, "ABB": matched_ab_and_third}
    refused = sum(groups.values())
    return groups, {"refused beside the tower": refused, "takes a law's place": opposite_sets,
                    "refused by the grown stage": 2 * opposite_sets,
                    "harmless": comb(3 * size, 3) - 6**height - refused - 3 * opposite_sets}


@cache
def relabelings(pattern):
    laws, n = tower(1, pattern)
    law_set = set(laws)
    by_degree = defaultdict(list)
    for x in range(n):
        by_degree[sum(x in lab for lab in laws)].append(x)
    classes = tuple(by_degree.values())
    automorphisms = []
    for images in product(*(permutations(xs) for xs in classes)):
        mapping = dict(zip((x for xs in classes for x in xs), (y for ys in images for y in ys)))
        if {tuple(sorted(mapping[x] for x in law)) for law in laws} == law_set:
            automorphisms.append(mapping)
    return automorphisms


def orbit(knot, automorphisms):
    return min(tuple(sorted(mapping[x] for x in knot)) for mapping in automorphisms)


def group_preserving(automorphisms):
    groups = {frozenset(range(first, first + 3)) for first in range(0, 9, 3)}
    return [mapping for mapping in automorphisms
            if {frozenset(mapping[x] for x in group) for group in groups} == groups]


def audit_file(spec, limit):
    name, pattern, height, family, copy = spec
    tick = perf_counter()
    laws, n = tower(height, pattern)
    up, n_up = tower(height + 1, pattern)
    law_set = set(laws)
    assert set(embed(height, law, pattern, copy) for law in laws) <= set(up)
    if family == "three":
        knots = [knot for knot in combinations(range(n), 3) if knot not in law_set]
    else:
        knots = [(*pair, n_up) for pair in combinations(range(n), 2)]

    with (OUT / f"{name}.jsonl").open() as file:
        meta = json.loads(next(file))["meta"]
        raw = [json.loads(line) for line in file]
    rows = {tuple(row["chord"]): row for row in raw}
    mismatches = []
    compare(meta["chords"], len(knots), ("header total",), mismatches)
    compare(set(knots) == set(rows) and len(rows) == len(raw), True, ("unique complete population",), mismatches)
    compare(meta["h"], height, ("header height",), mismatches)
    compare(meta.get("pattern", "P6"), pattern, ("header pattern",), mismatches)
    compare("pair" if meta.get("kind") == "pair" else "three", family, ("header family",), mismatches)
    compare(meta.get("copy", 0), copy, ("header copy",), mismatches)
    automorphisms = relabelings(pattern) if height == 1 and family == "three" else None
    if automorphisms:
        compare(meta.get("symmetries of P6"), len(automorphisms), ("group of law relabelings",), mismatches)
        compare(meta.get("classes"), len({orbit(knot, automorphisms) for knot in knots}), ("orbits",), mismatches)

    initial_gate = TowerGate(height, pattern)
    grown_gate = TowerGate(height + 1, pattern)
    tallies, first_reasons, grown_reasons = Counter(), Counter(), Counter()
    group_refusals, formula_refusals = Counter(), Counter()
    changed, spare_counts, grown_spare_counts = Counter(), Counter(), Counter()
    s6_formula_spares = Counter()
    special = defaultdict(list)
    for knot in knots[:limit]:
        row = rows.get(knot, {})
        group_nos = [x // (n // 3) for x in knot]
        compare(row.get("groups"), group_nos, (knot, "groups"), mismatches)
        if automorphisms:
            compare(row.get("class"), list(orbit(knot, automorphisms)), (knot, "orbit"), mismatches)
        start = initial_gate.add(knot)
        compare(row.get("kept by the gate beside P6^h"), start.kept, (knot, "initial gate"), mismatches)
        if not start.kept:
            outcome = "refused beside the tower"
            first_reasons[start.reason] += 1
            group_refusals["".join("ABCo"[min(g, 3)] for g in group_nos)] += 1
        else:
            readings, _ = read_stage(height, pattern, knot)
            compare_fields(row.get("start", {}), readings, (knot, "start"), mismatches)
            changed["initial top"] += readings["top words"] != len(baseline(height, pattern).top)
            changed["initial below top"] += readings["neighbours restrict the readings below the top"]
            changed["start readings with outside knot"] += 1
            spares = readings.get("tower laws not needed", [])
            spare_counts[len(spares)] += 1
            if pattern == "S6":
                predicted_spares = set(s6_removals(height, knot))
                s6_formula_spares[len(predicted_spares)] += 1
                compare(predicted_spares, set(spares), (knot, "S6 spare formula"), mismatches)
            embedded = embed(height, knot, pattern, copy)
            grown = grown_gate.add(embedded)
            compare(row.get("grown stage faithful"), grown.kept, (knot, "grown gate"), mismatches)
            if not grown.kept:
                outcome = "refused by the grown stage"
                compare(row.get("grown stage refused because"), grown.reason, (knot, "grown reason"), mismatches)
                grown_reasons[grown.reason] += 1
                special[outcome].append({"outside knot": knot, "embedded knot": embedded, "missing word": grown.witness})
            else:
                end, implied = read_stage(height + 1, pattern, embedded)
                compare_fields(row.get("end", {}), end, (knot, "grown"), mismatches)
                compare(row.get("tower laws implied by the rest"), len(implied), (knot, "implied tower laws"), mismatches)
                changed["grown top"] += end["top words"] != len(baseline(height + 1, pattern).top)
                changed["grown below top"] += end["neighbours restrict the readings below the top"]
                changed["grown readings with outside knot"] += 1
                changed["grown with implied tower laws"] += bool(implied)
                grown_spares = end.get("tower laws not needed", [])
                grown_spare_counts[len(grown_spares)] += 1
                if pattern == "S6":
                    grown_prediction = {embed(height, law, pattern, copy) for law in predicted_spares}
                    compare(grown_prediction, set(grown_spares), (knot, "S6 grown spare formula"), mismatches)
                if spares or grown_spares:
                    outcome = "takes a law's place"
                    special[outcome].append({"outside knot": knot, "initial spare laws": spares,
                                             "grown spare laws": grown_spares})
                else:
                    outcome = "harmless"
        if pattern == "P6":
            prediction = p6_formula(height, knot)
            compare(prediction, outcome, (knot, "formula"), mismatches)
            if prediction == "refused beside the tower":
                formula_refusals["".join("ABCo"[min(g, 3)] for g in group_nos)] += 1
        tallies[outcome] += 1

    checked = len(knots[:limit])
    summary = {"pattern": pattern, "height": height, "family": family, "copy": top_laws(pattern)[copy],
               "checked": checked, "full population": len(knots), "outcomes": tallies,
               "initial refusal reasons": first_reasons, "grown refusal reasons": grown_reasons,
               "refused by group": group_refusals, "refused by group from formula": formula_refusals,
               "baseline words below top": len(baseline(height, pattern).below), "projection checks": changed,
               "initial spare counts": spare_counts, "grown spare counts": grown_spare_counts,
               "special cases": special, "mismatches": mismatches, "seconds": round(perf_counter() - tick, 3)}
    if pattern == "P6" and checked == len(knots):
        expected_groups, expected_outcomes = p6_formula_counts(height, family)
        compare(expected_groups, group_refusals, ("closed formula, groups",), mismatches)
        compare(expected_outcomes, tallies, ("closed formula, outcomes",), mismatches)
        summary["closed formula"] = {"refused by group": expected_groups, "outcomes": expected_outcomes}
    if pattern == "S6":
        summary["S6 spare counts from formula"] = s6_formula_spares
    if automorphisms:
        grouped = group_preserving(automorphisms)
        summary["relabelings"] = {"all": len(automorphisms), "whole groups mapped to whole groups": len(grouped),
                                   "all orbits": len({orbit(knot, automorphisms) for knot in knots}),
                                   "group-preserving orbits": len({orbit(knot, grouped) for knot in knots})}
    return summary


def compare_gates():
    compared = 0
    for pattern in ("P6", "S6"):
        for height in (1, 2):
            laws, n = tower(height, pattern)
            gate_reader = TowerGate(height, pattern)
            knots = [knot for knot in combinations(range(n), 3) if knot not in gate_reader.laws]
            knots.extend((*pair, n) for pair in combinations(range(n), 2))
            for knot in knots[::(1 if height == 1 else 89)]:
                assert gate(laws + (knot,)) == gate_reader.add(knot), (pattern, height, knot)
                compared += 1
    return compared


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, help="Time a prefix of each census without saving results.")
    args = parser.parse_args()
    tick = perf_counter()
    result = {"gate comparison cases": compare_gates(), "censuses": {}}
    for spec in FILES:
        summary = audit_file(spec, args.limit)
        result["censuses"][spec[0]] = summary
        print(spec[0], summary["checked"], dict(summary["outcomes"]), "mismatches", len(summary["mismatches"]),
              "seconds", summary["seconds"], flush=True)
        if summary["mismatches"]:
            print(summary["mismatches"][:2], flush=True)

    names = result["censuses"]["census_h2"]["special cases"]["takes a law's place"]
    removals = []
    for row in names:
        knot = row["outside knot"]
        choices = removal_options(2, knot)
        assert set(choices) == set(row["initial spare laws"])
        embedded = embed(2, knot)
        grown_choices = tuple(embed(2, law) for law in choices)
        assert set(grown_choices) == set(row["grown spare laws"])
        removals.append({"outside knot": knot, "height 2": check_removals(2, knot, choices),
                         "height 3": check_removals(3, embedded, grown_choices)})
    result["deletion checks"] = removals
    result["seconds"] = round(perf_counter() - tick, 3)
    if args.limit is None:
        assert len(removals) == 18
        (HERE / "census_counts.json").write_text(json.dumps(result, indent=2, default=sorted) + "\n")
    failures = sum(len(r["mismatches"]) for r in result["censuses"].values())
    for record in removals:
        for height in ("height 2", "height 3"):
            failures += sum(not option["strict"] or not option["kept by gate"] for option in record[height])
    print("deletion cases", len(removals), "failures", failures, "total seconds", result["seconds"], flush=True)
    raise SystemExit(bool(failures))


if __name__ == "__main__":
    main()
