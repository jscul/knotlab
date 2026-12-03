"""Independently reconstruct four held-reading censuses and compare their fields."""

import argparse
from collections import Counter
from itertools import combinations, product
import json
from pathlib import Path
from resource import RUSAGE_SELF, getrusage
from time import perf_counter

from pysat.solvers import Solver

from gate_core import Holdings, PATTERNS, embed_knots, first_refusal, gate, nae_clauses, tower


HERE = Path(__file__).resolve().parent
TRIPLES = tuple(combinations(range(6), 3))


class ReadingQuery:
    """Project the allowed states through independently encoded majority readings."""

    def __init__(self, n, knots):
        self.knots = tuple(knots)
        self.layers = [tuple(range(1, n + 1))]
        clauses = []
        next_variable = 1 + max(n, max((1 + v for knot in self.knots for v in knot), default=0))
        while len(self.layers[-1]) > 3:
            inputs = self.layers[-1]
            outputs = tuple(range(next_variable, next_variable + len(inputs) // 3))
            for i, output in enumerate(outputs):
                children = inputs[3 * i:3 * i + 3]
                for word in product((False, True), repeat=3):
                    escape = tuple(-v if bit else v for bit, v in zip(word, children))
                    clauses.append((*escape, output if sum(word) >= 2 else -output))
            self.layers.append(outputs)
            next_variable += len(outputs)
        self.top = self.layers[-1]
        self.switches = tuple(range(next_variable, next_variable + len(self.knots)))
        clauses.extend((-switch, *clause) for switch, knot in zip(self.switches, self.knots)
                       for clause in nae_clauses((knot,)))
        self.solver = Solver(name="lingeling", bootstrap_with=clauses)

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.solver.delete()

    def active(self, *, omit=(), first=None):
        omitted = set(omit)
        return [v for i, v in enumerate(self.switches[:first]) if i not in omitted]

    def words(self, variables, *, first=None):
        active = self.active(first=first)
        present = set()
        # All laws and majority readings commute with global complementation.
        for tail in product((0, 1), repeat=len(variables) - 1):
            word = (0, *tail)
            clause = [v if bit else -v for v, bit in zip(variables, word)]
            if self.solver.solve(assumptions=active + clause):
                present.update((word, tuple(1 - bit for bit in word)))
        return present

    def permits_equal(self, variables, *, omit=(), first=None):
        return self.solver.solve(assumptions=self.active(omit=omit, first=first) + [-v for v in variables])

    def needed(self, variables, indices):
        if self.permits_equal(variables):
            raise AssertionError("necessity requires the full stage to bind the three readings")
        return tuple(i for i in indices if self.permits_equal(variables, omit=(i,)))


def hold(n, requests):
    held = Holdings(n)
    for layer, index in requests:
        held.hold(layer, index)
    return held


def first_layer(n, indices):
    return hold(n, ((1, i) for i in indices))


def knot_on(held, indices):
    return tuple(sorted(held.outputs[1, i] for i in indices))


def one_held_order(base, candidates):
    names = {v for knot in base for v in knot}
    order = []
    while candidates:
        remaining = []
        for knot in candidates:
            if names.intersection(knot):
                order.append(knot)
                names.update(knot)
            else:
                remaining.append(knot)
        if len(remaining) == len(candidates):
            raise AssertionError("no remaining law shares a held distinction")
        candidates = remaining
    return tuple(order)


def order_is_eligible(base, births):
    names = {v for knot in base for v in knot}
    seen = set(base)
    for knot in births:
        if knot in seen or not names.intersection(knot):
            return False
        names.update(knot)
        seen.add(knot)
    return True


def next_growth(height, pattern, outside):
    law = PATTERNS[pattern][0]
    copy = embed_knots(tower(height, pattern), height, law)
    start = copy + embed_knots(outside, height, law)
    known = set(copy)
    later = one_held_order(start, [knot for knot in tower(height + 1, pattern) if knot not in known])
    result = gate(start + later)
    detail = {"new tower laws": len(later), "terminal kept": result.ok}
    if result.ok:
        detail["first refused birth"] = first_refusal(start, later)[0]
    return result.ok, detail


def gate_witness(result):
    return {"reason": result.reason, "distinctions": result.witness, "missing word": result.missing_word}


def which(pattern, height):
    base = tower(height, pattern)
    n = 3 ** (height + 1)
    readings = {}
    evidence = {"single refusals": {}}
    for layer in range(1, height + 1):
        width = 3 ** (height - layer)
        for index in range(3 * width):
            group = "ABC"[index // width]
            births = hold(n, [(layer, index)]).births
            refusal, result = first_refusal(base, births)
            name = f"layer {layer}, reading {index} ({group})"
            row = {"births": len(births), "first refused birth (registered)": refusal}
            if result is not None:
                row.update({"refused because": result.reason,
                            "first refused birth (signed gate)": first_refusal(base, births, signed=True)[0]})
                evidence["single refusals"][name] = gate_witness(result)
            readings[name] = row
    ab = hold(n, ((layer, i) for layer in range(1, height + 1) for i in range(2 * 3 ** (height - layer))))
    refusal, result = first_refusal(base, ab.births)
    summary = {"births": len(ab.births), "held distinctions": len(ab.outputs) - n, "first refused birth": refusal}
    if result is not None:
        evidence["all A/B refusal"] = gate_witness(result)
    if refusal is None and height <= 2:
        ok, growth = next_growth(height, pattern, ab.births)
        summary["next layer grown (whole stage through the gate)"] = ok
        evidence["next layer ordered growth"] = growth
    return {"pattern": pattern, "h": height, "readings": readings, "all A and B readings": summary}, evidence


def lower_label(triple):
    base = tower(1)
    with_outside = base + (triple,)
    if not gate(with_outside).ok:
        return "refused"
    if not gate(tower(2) + embed_knots((triple,), 1)).ok:
        return "cannot be held with the next layer"
    with ReadingQuery(9, with_outside) as read:
        if len(read.needed(read.top, range(len(base)))) != len(base):
            return "takes a law's place"
    return "harmless"


def above(triple, label):
    base = tower(2)
    held = first_layer(27, triple)
    added = tuple(held.births) + (knot_on(held, triple),)
    second_order = added[:6] + added[-1:] + added[6:-1]
    if not order_is_eligible(base, added) or not order_is_eligible(base, second_order):
        raise AssertionError("the proposed orders must share a held distinction at every birth")
    row = {
        "readings (layer 1)": list(triple),
        "groups": "".join("AB"[i // 3] for i in triple),
        "prediction from the h = 1 census": label,
        "first refused birth, gadgets first": first_refusal(base, added)[0],
        "first refused birth, knot before the third gadget": first_refusal(base, second_order)[0],
    }
    stage = base + added
    evidence = {}
    with ReadingQuery(27, stage) as read:
        layer = read.layers[1]
        tested = tuple(layer[i] for i in triple)
        row.update({
            "words of the triple": len(read.words(tested)),
            "words of the nine readings": len(read.words(layer)),
            "tower alone": len(read.words(layer, first=len(base))),
            "top words": len(read.words(read.top)),
            "tower laws needed at the top": len(read.needed(read.top, range(len(base)))),
        })
        if row["first refused birth, gadgets first"] is None:
            needed = read.needed(tested, range(len(base), len(stage)))
            spare = len(added) - len(needed)
            row["outside knots whose removal leaves the triple bound"] = spare
            row["every outside knot needed for the binding"] = spare == 0
            row["next layer grown"], evidence["next layer ordered growth"] = next_growth(2, "P6", added)
    return row, evidence


def allheld(triples, labels):
    base = tower(2)
    held = first_layer(27, range(6))
    stage = base + tuple(held.births)
    rows, evidence = [], {}
    for triple in triples:
        verdict = gate(stage + (knot_on(held, triple),))
        rows.append({"readings": list(triple), "kept with all six held": verdict.ok,
                     "why": verdict.reason, "h = 1 census": labels[triple]})
        if not verdict.ok:
            evidence[str(triple)] = gate_witness(verdict)
    tally = Counter(str((r["h = 1 census"], r["kept with all six held"], r["why"])) for r in rows)
    return {"all six held, through the gate": gate(stage).ok, "tally": dict(tally), "rows": rows}, evidence


def swaps(triples, crossings):
    s6, p6 = tower(2, "S6"), tower(2)
    s6_rows, cross_rows, evidence = {}, [], {"S6 refusals": {}, "crossings": {}}
    for triple in triples:
        held = first_layer(27, triple)
        births = (*held.births, knot_on(held, triple))
        refusal, result = first_refusal(s6, births)
        s6_rows[str(triple)] = refusal
        if result is not None:
            evidence["S6 refusals"][str(triple)] = gate_witness(result)
    for triple in crossings:
        held = first_layer(27, triple)
        births = (*held.births, knot_on(held, triple))
        refusal, result = first_refusal(p6, births)
        with ReadingQuery(27, p6 + births) as read:
            selected = tuple(read.layers[1][i] for i in triple)
            before, after = read.words(selected, first=len(p6) + len(births) - 1), read.words(selected)
            cross_rows.append({
                "crossing (layer-1 readings)": list(triple),
                "registered gate: first refused birth": refusal,
                "signed gate: first refused birth": first_refusal(p6, births, signed=True)[0],
                "words of the crossing readings with the knot": len(after),
                "knot needed for that binding": (0, 0, 0) in before,
            })
            evidence["crossings"][str(triple)] = {
                "registered refusal": gate_witness(result) if result else None,
                "projection unchanged by knot": before == after,
                "last knot already implied by the rest": not read.permits_equal(
                    tuple(v + 1 for v in births[-1]), first=len(p6) + len(births) - 1),
            }
    return {
        "S6 h=2: first refused birth per triple of A/B readings (None = all pass)": s6_rows,
        "S6 h=2: triples that pass": sum(v is None for v in s6_rows.values()),
        "signed gate, whole crossings at P6^2": cross_rows,
    }, evidence


def compare(actual, reference):
    """Count compared scalar fields and report unexpected values or keys."""
    mismatches = []

    def walk(left, right, path):
        if isinstance(left, dict) and isinstance(right, dict):
            for key in sorted(left.keys() | right.keys()):
                if key not in left or key not in right:
                    mismatches.append({"path": [*path, key], "unexpected field": "actual" if key in left else "reference"})
            return sum(walk(left[key], right[key], [*path, key]) for key in sorted(left.keys() & right.keys()))
        if isinstance(left, list) and isinstance(right, list):
            if len(left) != len(right):
                mismatches.append({"path": path, "actual length": len(left), "reference length": len(right)})
            return sum(walk(a, b, [*path, i]) for i, (a, b) in enumerate(zip(left, right)))
        if left != right or type(left) is not type(right):
            mismatches.append({"path": path, "actual": left, "reference": right})
        return 1

    fields = walk(actual, reference, [])
    return {"scalar fields compared": fields, "mismatches": mismatches}


def compare_lower_archive(labels):
    archive = HERE.parents[1] / "TOWER-AMONG-20261203-001" / "out" / "census_h1.jsonl"
    reference = {}
    for line in archive.read_text().splitlines()[1:]:
        row = json.loads(line)
        triple = tuple(row["chord"])
        if triple not in labels:
            continue
        if not row["kept by the gate beside P6^h"]:
            label = "refused"
        elif not row["grown stage faithful"]:
            label = "cannot be held with the next layer"
        elif row["start"]["tower laws needed at the top"] < 6:
            label = "takes a law's place"
        else:
            label = "harmless"
        reference[str(triple)] = label
    return compare({str(triple): label for triple, label in labels.items()}, reference)


def check_small_gate():
    """Use direct truth tables on every set of laws over five distinctions."""
    possible = tuple(combinations(range(5), 3))
    assignments = tuple(product((0, 1), repeat=5))
    reasons = Counter()
    signed_kept = 0
    for selected in product((False, True), repeat=len(possible)):
        stage = {knot for knot, include in zip(possible, selected) if include}
        names = sorted({v for knot in stage for v in knot})
        states = [x for x in assignments if all(len({x[v] for v in knot}) == 2 for knot in stage)]

        def projection(variables):
            return {tuple(state[v] for v in variables) for state in states}

        if not states:
            reason, signed = "no allowed state", False
        elif any(len(projection(pair)) != 4 for pair in combinations(names, 2)):
            reason, signed = "tied pair", False
        else:
            signed, reason = True, None
            for triple in combinations(names, 3):
                if triple in stage:
                    continue
                observed = projection(triple)
                if len(observed) == 6 and (0, 0, 0) not in observed:
                    reason = "implied not-all-equal relation unheld"
                    break
                if len(observed) != 8:
                    reason = "bond of another shape"
        actual = gate(stage)
        if actual.reason != reason or actual.ok != (reason is None) or gate(stage, signed=True).ok != signed:
            raise AssertionError((sorted(stage), reason, signed, actual))
        reasons[reason or "kept"] += 1
        signed_kept += signed
    return {"law subsets": sum(reasons.values()), "registered outcomes": dict(reasons), "signed kept": signed_kept}


def main(pilot):
    start = perf_counter()
    triples = TRIPLES if not pilot else (TRIPLES[0], TRIPLES[1])
    crossings = PATTERNS["P6"] if not pilot else PATTERNS["P6"][:1]
    configurations = [(pattern, height) for pattern in PATTERNS for height in (1, 2, 3) if not pilot or height == 3]
    labels = {triple: lower_label(triple) for triple in triples}
    calculated, evidence, times = {}, {}, {}

    t = perf_counter()
    small_control = check_small_gate()
    times["truth-table control"] = perf_counter() - t

    t = perf_counter()
    results = [which(pattern, height) for pattern, height in configurations]
    calculated["which"] = [row for row, _ in results]
    evidence["which"] = {f"{pattern}^{height}": d for (pattern, height), (_, d) in zip(configurations, results)}
    times["which"] = perf_counter() - t

    t = perf_counter()
    results = [above(triple, labels[triple]) for triple in triples]
    calculated["above_h2"] = [row for row, _ in results]
    evidence["above_h2"] = {str(triple): d for triple, (_, d) in zip(triples, results)}
    times["above_h2"] = perf_counter() - t

    for name, operation in (("allheld_h2", lambda: allheld(triples, labels)), ("swaps", lambda: swaps(triples, crossings))):
        t = perf_counter()
        calculated[name], evidence[name] = operation()
        times[name] = perf_counter() - t

    if pilot:
        print(json.dumps({"seconds": times, "height configurations": configurations,
                          "triples per census": len(triples), "crossings": len(crossings),
                          "peak KiB": getrusage(RUSAGE_SELF).ru_maxrss}, indent=2))
        return 0

    comparisons = {}
    for name, actual in calculated.items():
        reference = json.loads((HERE.parent / "out" / f"{name}.json").read_text())
        if name == "which":
            for row in reference:
                # This metadata measures the producer, so it cannot match a replay.
                row.pop("seconds")
        comparisons[name] = compare(actual, reference)
    comparisons["predictions vs predecessor height-one archive"] = compare_lower_archive(labels)
    growth = {
        f"{panel}, {key}": details["next layer ordered growth"]
        for panel in ("which", "above_h2") for key, details in evidence[panel].items()
        if "next layer ordered growth" in details
    }
    refused_growth = [case for case, result in growth.items() if result.get("first refused birth") is not None]
    summary = {
        "individual readings": sum(len(row["readings"]) for row in calculated["which"]),
        "individual A/B readings kept": sum(
            r["first refused birth (registered)"] is None
            for row in calculated["which"] for key, r in row["readings"].items() if not key.endswith("(C)")
        ),
        "individual C readings refused by the registered gate at birth one and kept by the signed gate": sum(
            r["first refused birth (registered)"] == 1 and r.get("first refused birth (signed gate)") is None
            for row in calculated["which"] for key, r in row["readings"].items() if key.endswith("(C)")
        ),
        "three-held P6^2 triples": len(calculated["above_h2"]),
        "all-held P6^2 triples kept": sum(row["kept with all six held"] for row in calculated["allheld_h2"]["rows"]),
        "three-held S6^2 triples kept": calculated["swaps"]["S6 h=2: triples that pass"],
        "whole crossings": len(crossings),
        "ordered next-layer growth cases": len(growth),
        "ordered next-layer growth refusals": refused_growth,
    }
    report = {"summary": summary, "archive comparisons": comparisons, "reconstructed rows": calculated,
              "additional checks and witnesses": evidence, "truth-table control": small_control,
              "runtime": {"seconds by census": times, "elapsed seconds": perf_counter() - start,
                          "peak KiB": getrusage(RUSAGE_SELF).ru_maxrss}}
    (HERE / "census_counts.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"summary": summary, "archive comparisons": comparisons, "runtime": report["runtime"]}, indent=2))
    return int(bool(refused_growth) or any(comparison["mismatches"] for comparison in comparisons.values()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true", help="time the same checks on selected rows")
    raise SystemExit(main(parser.parse_args().pilot))
