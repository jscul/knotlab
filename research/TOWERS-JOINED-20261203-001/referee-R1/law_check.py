"""Rebuild the written holdings and read exact single-deletion relations.

Every tower shares only its output with the upper stage. Forgetting the private
distinctions therefore factors into one exact local projection per tower. Each
projection records (output, A reading, B reading, C reading). Its output and C
reading suffice for questions about the upper stage. The whole local projection
also gives the tower's own top, restricted to output values the rest can extend.
Selected checks read the unfactored formula with actual tower distinctions.
"""

import argparse
from collections import Counter
from dataclasses import dataclass
from functools import cache
from itertools import combinations, product
import json
from pathlib import Path
from resource import RUSAGE_SELF, getrusage
from time import monotonic

from pysat.solvers import MapleChrono
from z3 import Bool, If, Implies, Not, Or, Solver, sat, unsat


HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
THREE_RAW = STUDY.parent / "HOLD-STRICT-20261203-001" / "out" / "upper.json"
SAME = ("00", "11")
FOUR = ("00", "01", "10", "11")
EIGHT = tuple("".join(word) for word in product("01", repeat=3))
ALLOWED_NAE = EIGHT[1:-1]
CHOICES = {"P6": ((0, 1), (1, 2), (2, 0)), "S6": ((0, 1), (0, 1), (0, 2))}


@dataclass(frozen=True)
class Knot:
    kind: str
    names: tuple[int, int, int]


def laws(pattern, depth):
    size = 3**depth
    words = list(product(range(3), repeat=depth))
    return tuple(
        Knot("law", (row, size + row, 2 * size + words.index(c_word)))
        for row, word in enumerate(words)
        for c_word in product(*(CHOICES[pattern][letter] for letter in word))
    )


def holding(mode):
    own_pairs = tuple(zip(range(9), range(9, 18)))
    fresh = mode == "fresh pairs"
    pairs = tuple(zip(range(27, 36), range(36, 45))) if fresh else own_pairs
    output = 45 if fresh else 27
    births = []
    if fresh:
        for law in laws("P6", 2):
            row, _, c = law.names
            births.append(Knot("fresh-pair input", (*pairs[row], c)))
        births.extend(Knot("fresh-pair anchor", (*pair, output)) for pair in pairs)
    births.extend(Knot("own-pair anchor", (*pair, output)) for pair in own_pairs)
    routes = (("first list", (0, 1, 4, 5, 6, 0), 0), ("second list", (0, 2, 3, 7, 8, 0), 1))
    for kind, order, first_member in routes:
        for step, (left, right) in enumerate(zip(order, order[1:])):
            member = (first_member + step) % 2
            births.append(Knot(kind, (pairs[left][member], pairs[right][member], output)))
    return tuple(births), output


def majority_reading(values, one_majority):
    while len(values) > 1:
        assert len(values) % 3 == 0
        values = [one_majority(*values[i:i + 3]) for i in range(0, len(values), 3)]
    return values[0]


def triple_reading(values, one_majority):
    side = len(values) // 3
    return tuple(majority_reading(values[i:i + side], one_majority)
                 for i in range(0, len(values), side))


def z3_word_set(solver, observed, active):
    allowed = []
    for bits in product("01", repeat=len(observed)):
        pins = [value if bit == "1" else Not(value) for bit, value in zip(bits, observed)]
        verdict = solver.check(*active, *pins)
        assert verdict == sat or verdict == unsat, solver.reason_unknown()
        if verdict == sat:
            allowed.append("".join(bits))
    return tuple(allowed)


def local_catalog(pattern, mode):
    base = laws(pattern, 2)
    births, output = holding(mode)
    knots = (*base, *births)
    assert len({frozenset(knot.names) for knot in knots}) == len(knots)
    dists = [Bool(f"local_{i}") for i in range(output + 1)]
    enabled = [Bool(f"enabled_{i}") for i in range(len(knots))]
    solver = Solver()
    for flag, knot in zip(enabled, knots):
        a, b, c = (dists[i] for i in knot.names)
        solver.add(Implies(flag, Or(a != b, b != c)))
    tops = triple_reading(dists[:27], lambda a, b, c: If(a == b, a, c))

    def active(removed):
        return [Not(flag) if i in removed else flag for i, flag in enumerate(enabled)]

    def projection(removed):
        return z3_word_set(solver, (dists[output], *tops), active(removed))

    anchor_ids = {i for i, knot in enumerate(knots) if knot.kind.endswith("anchor")}
    no_anchors = active(anchor_ids)
    still_implied = [i for i in sorted(anchor_ids)
                     if z3_word_set(solver, tuple(dists[v] for v in knots[i].names), no_anchors) == ALLOWED_NAE]
    ties = []
    if pattern == "S6":
        full = active(set())
        for i, j in combinations(range(output + 1), 2):
            words = z3_word_set(solver, (dists[i], dists[j]), full)
            if words in (SAME, ("01", "10")):
                ties.append({"distinctions": [i, j], "words": words})
    return {
        "laws": len(base), "output": output, "knots": knots,
        "full": projection(set()),
        "single deletions": tuple(projection({i}) for i in range(len(knots))),
        "all tower laws removed": projection(set(range(len(base)))),
        "all holding births removed": projection(set(range(len(base), len(knots)))),
        "all anchors jointly removed": projection(anchor_ids),
        "anchors still implied after removing all anchors": still_implied,
        "tied pairs": ties,
    }


def interface(words):
    return tuple(sorted({word[0] + word[3] for word in words}))


def own_top(words, output_values):
    return tuple(sorted({word[1:] for word in words if word[0] in output_values}))


def bound(words):
    assert words
    return "000" not in words and "111" not in words


class Formula:
    def __init__(self, count):
        self.count = count
        self.clauses = []

    def nae(self, values):
        self.clauses.extend((values, tuple(-value for value in values)))

    def relation(self, values, words):
        for bits in product("01", repeat=len(values)):
            if "".join(bits) not in words:
                self.clauses.append(tuple(-value if bit == "1" else value
                                          for bit, value in zip(bits, values)))

    def majority(self, a, b, c):
        self.count += 1
        self.relation((a, b, c, self.count), tuple(
            bits + str(int(bits.count("1") >= 2)) for bits in EIGHT
        ))
        return self.count


def cnf_word_set(solver, observed):
    return tuple("".join(bits) for bits in product("01", repeat=len(observed))
                 if solver.solve(assumptions=[v if b == "1" else -v for v, b in zip(observed, bits)]))


@dataclass(frozen=True)
class Stage:
    label: str
    size: int
    lower: str
    upper: str
    mode: str = "own pairs"
    held: bool = False

    def upper_knots(self):
        upper_laws = (Knot("law", (0, 1, 2)),) if self.size == 3 else laws(self.upper, 1 if self.size == 9 else 2)
        extra = holding("own pairs")[0] if self.held else ()
        return (*upper_laws, *extra)


STAGES = (
    Stage("three P6^2 towers under one knot, own pairs", 3, "P6", "one knot"),
    Stage("three P6^2 towers under one knot, fresh pairs", 3, "P6", "one knot", "fresh pairs"),
    Stage("nine P6^2 towers under P6", 9, "P6", "P6"),
    Stage("nine P6^2 towers under S6", 9, "P6", "S6"),
    Stage("nine S6^2 towers under P6, algebraic only", 9, "S6", "P6"),
    Stage("27 P6^2 towers under P6^2, no upper holding", 27, "P6", "P6"),
    Stage("27 P6^2 towers under P6^2, written upper holding", 27, "P6", "P6", held=True),
)


def add_upper(formula, knots, names, removed):
    for i, knot in enumerate(knots):
        if i not in removed:
            formula.nae(tuple(names[v] for v in knot.names))


def record_readings(formula, readings, upper_output):
    top = triple_reading(readings, formula.majority)
    with MapleChrono(bootstrap_with=formula.clauses) as solver:
        return {"upper top words": cnf_word_set(solver, top),
                "upper output and upper C reading words": cnf_word_set(solver, (upper_output, top[2]))
                if upper_output else None}


def projected_stage(stage, catalog):
    full = interface(catalog["full"])
    knots = stage.upper_knots()
    size = stage.size
    outputs = list(range(1, size + 1))
    readings = list(range(size + 1, 2 * size + 1))
    upper_output = 2 * size + 1 if stage.held else None
    names = [*outputs, upper_output] if stage.held else outputs

    def encode(changes, upper_removed):
        formula = Formula(upper_output or 2 * size)
        changed = dict(changes)
        for slot, (output, reading) in enumerate(zip(outputs, readings)):
            formula.relation((output, reading), changed.get(slot, full))
        add_upper(formula, knots, names, upper_removed)
        return formula

    @cache
    def evaluate(changes=(), upper_removed=()):
        return record_readings(encode(changes, upper_removed), readings, upper_output)

    formula = encode((), ())
    with MapleChrono(bootstrap_with=formula.clauses) as solver:
        pairs = [cnf_word_set(solver, pair) for pair in zip(outputs, readings)]
    return evaluate, pairs


def direct_stage(stage, catalog, lower_removed=(), upper_removed=()):
    """Keep every distinction and enforce every retained knot explicitly."""
    stride = catalog["output"] + 1
    upper_output = stage.size * stride + 1 if stage.held else None
    formula = Formula(upper_output or stage.size * stride)
    omit = set(lower_removed)
    outputs, readings = [], []
    for slot in range(stage.size):
        first = slot * stride + 1
        for i, knot in enumerate(catalog["knots"]):
            if (slot, i) not in omit:
                formula.nae(tuple(first + v for v in knot.names))
        outputs.append(first + catalog["output"])
        readings.append(majority_reading(list(range(first + 18, first + 27)), formula.majority))
    names = [*outputs, upper_output] if stage.held else outputs
    add_upper(formula, stage.upper_knots(), names, set(upper_removed))
    return record_readings(formula, readings, upper_output)


def read_deletion(readings):
    result = {"breaks upper top binding": not bound(readings["upper top words"])}
    equality = readings["upper output and upper C reading words"]
    if equality is not None:
        assert equality
        result["breaks upper output equality"] = bool(set(equality) - set(SAME))
    return result


def describe(knot):
    return [knot.kind, list(knot.names)]


def summarize_stage(stage, catalog, pilot):
    started = monotonic()
    evaluate, pairs = projected_stage(stage, catalog)
    baseline = evaluate()
    assert baseline["upper top words"]
    upper_knots = stage.upper_knots()
    upper_laws = sum(knot.kind == "law" for knot in upper_knots)
    upper_removed = tuple(range(upper_laws))
    without_laws = evaluate((), upper_removed)
    slots_by_result = {}
    own_baseline = []
    comparison_slots = sorted({0, stage.size - 1}) if pilot else range(stage.size)
    for slot in comparison_slots:
        output_values = {word[0] for word in pairs[slot]}
        assert output_values == {"0", "1"}
        own_baseline.append(own_top(catalog["full"], output_values))
        slot_result = {}
        for i, words in enumerate(catalog["single deletions"]):
            readings = evaluate(((slot, interface(words)),))
            row = read_deletion(readings)
            row["breaks own top binding"] = not bound(own_top(words, output_values))
            for question, answer in row.items():
                ids = slot_result.setdefault(question, [])
                if answer:
                    ids.append(i)
        identity = tuple((key, tuple(value)) for key, value in slot_result.items())
        slots_by_result.setdefault(identity, []).append(slot)

    upper_deletions = []
    for i, knot in enumerate(upper_knots):
        upper_deletions.append({"id": i, "kind and names": describe(knot),
                                **read_deletion(evaluate((), (i,)))})

    direct_choices = [((), ()), ((), upper_removed), (((0, 0),), ()), ((), (0,))]
    if not pilot:
        list_id = next(i for i, k in enumerate(catalog["knots"]) if k.kind == "first list")
        direct_choices.extend([(((stage.size - 1, list_id),), ()), (((0, catalog["laws"]),), ())])
    if stage.held:
        direct_choices.extend([(((9, 0), (14, 0)), ()), ((), (len(upper_knots) - 1,))])
        if not pilot:
            direct_choices.extend([(((9, 0),), ()), (((14, 0),), ()), (((18, 0),), ()), ((), (upper_laws,))])
    direct_controls = []
    for lower_removed, removed in direct_choices:
        changed = tuple((slot, interface(catalog["single deletions"][i])) for slot, i in lower_removed)
        projected = evaluate(changed, removed)
        actual = direct_stage(stage, catalog, lower_removed, removed)
        assert projected == actual, (stage.label, lower_removed, removed, projected, actual)
        direct_controls.append({"lower deletions (slot, local id)": lower_removed,
                                "upper deletions (id)": removed, **actual})

    slot_results = [{"slots": slots, **dict(identity)} for identity, slots in slots_by_result.items()]
    result = {
        "towers": stage.size, "tower pattern": stage.lower, "upper pattern": stage.upper,
        "tower law count": stage.size * catalog["laws"],
        "tower holding birth count": stage.size * (len(catalog["knots"]) - catalog["laws"]),
        "upper law count": upper_laws, "upper holding birth count": len(upper_knots) - upper_laws,
        "baseline": baseline, "without upper laws": without_laws,
        "output and C reading words, by slot": pairs,
        "own top words, by checked slot": own_baseline,
        "lower deletions grouped by identical slot results": slot_results,
        "upper deletions": upper_deletions,
        "unfactored controls agreeing with exact projections": direct_controls,
    }
    if stage.held:
        result["without upper holding"] = evaluate((), tuple(range(upper_laws, len(upper_knots))))
        if not pilot:
            result["two individually spare slots, read together"] = spare_interactions(stage, catalog, evaluate)
            no_laws = interface(catalog["all tower laws removed"])
            result["all tower laws beneath upper A and B jointly removed"] = evaluate(
                tuple((slot, no_laws) for slot in range(18))
            )
    result["seconds"] = round(monotonic() - started, 3)
    return result


def spare_interactions(stage, catalog, evaluate):
    first, second = 9, 14
    law_ids = range(catalog["laws"])
    summaries = catalog["single deletions"]
    combinations_releasing = sum(
        not bound(evaluate(((first, interface(summaries[i])), (second, interface(summaries[j]))))["upper top words"])
        for i, j in product(law_ids, repeat=2)
    )
    no_laws = interface(catalog["all tower laws removed"])
    assert stage.held

    def output_word(a_true, b_true):
        return tuple(int(i in group) for group in (a_true, b_true, range(9)) for i in range(9))

    def verify_outputs(word):
        names = (*word, 1)
        assert all(len({names[i] for i in knot.names}) == 2 for knot in stage.upper_knots())

    free_outputs = [output_word({3, 4, 6, 7}, {1} | additions)
                    for additions in (set(), {0}, {5}, {0, 5})]
    for word in free_outputs:
        verify_outputs(word)

    outputs = output_word({3, 5, 6, 7}, {2, 4})
    verify_outputs(outputs)
    witness_rows = []
    for flips in ((), (first,), (second,), (first, second)):
        readings = tuple(value ^ (slot in flips) for slot, value in enumerate(outputs))
        for slot, (output, reading) in enumerate(zip(outputs, readings)):
            words = summaries[0] if slot in flips else catalog["full"]
            assert f"{output}{reading}" in interface(words)
        top = triple_reading(readings, lambda a, b, c: int(a + b + c >= 2))
        witness_rows.append({"slots whose first local law is removed": flips,
                             "C readings": "".join(map(str, readings)), "upper top": "".join(map(str, top))})
    return {
        "slots": [first, second],
        "choices of one law from each tower": len(law_ids)**2,
        "two-deletion choices releasing the upper top": combinations_releasing,
        "delete all laws of slot 9 only": evaluate(((first, no_laws),)),
        "delete all laws of slot 14 only": evaluate(((second, no_laws),)),
        "delete all laws of slots 9 and 14 together": evaluate(((first, no_laws), (second, no_laws))),
        "upper output": 1,
        "actual upper slot words differing freely at slots 9 and 14 alone": ["".join(map(str, w)) for w in free_outputs],
        "actual upper slot word for a joint deletion witness": "".join(map(str, outputs)),
        "joint deletion witness readings": witness_rows,
    }


def lower_count(stage_data, property_name, entries):
    return sum(len(row["slots"]) * sum(i in entries for i in row[property_name])
               for row in stage_data["lower deletions grouped by identical slot results"])


def by_slot(stage_data, property_name, entries):
    return {slot: sum(i in entries for i in row[property_name])
            for row in stage_data["lower deletions grouped by identical slot results"] for slot in row["slots"]}


def count_text(size, total):
    return f"{size} of {total}"


def raw_joined(stage_data, catalog):
    upper_need = "breaks upper top binding"
    output_need = "breaks upper output equality"
    laws = range(catalog["laws"])
    holdings = range(catalog["laws"], len(catalog["knots"]))
    upper_law_rows = [row for row in stage_data["upper deletions"] if row["kind and names"][0] == "law"]
    own_need = by_slot(stage_data, "breaks own top binding", laws)
    raw_own = [own_need[slot] for slot in range(3)]
    raw = {
        "towers": stage_data["towers"], "tower pattern": stage_data["tower pattern"],
        "upper pattern": stage_data["upper pattern"], "tower laws": stage_data["tower law count"],
        "holding births": stage_data["tower holding birth count"], "upper laws": stage_data["upper law count"],
        "upper holding births": stage_data["upper holding birth count"],
        "outputs equal the C tops": all(words == SAME for words in stage_data["output and C reading words, by slot"]),
        "upper top bound": bound(stage_data["baseline"]["upper top words"]),
        "upper top bound without the upper laws": bound(stage_data["without upper laws"]["upper top words"]),
        "tower laws needed at the upper top": count_text(lower_count(stage_data, upper_need, laws),
                                                        stage_data["tower law count"]),
        "upper laws needed at the upper top": count_text(sum(row[upper_need] for row in upper_law_rows),
                                                        stage_data["upper law count"]),
        "holding births needed at the upper top": count_text(lower_count(stage_data, upper_need, holdings),
                                                            stage_data["tower holding birth count"]),
        "each tower: laws needed at its own top (min, max)": [min(raw_own), max(raw_own)],
    }
    if stage_data["upper holding birth count"]:
        raw.update({
            "O equals the upper C top (from the tower readings)":
                stage_data["baseline"]["upper output and upper C reading words"] == SAME,
            "tower laws whose removal breaks O = upper C top":
                count_text(lower_count(stage_data, output_need, laws), stage_data["tower law count"]),
            "upper laws whose removal breaks O = upper C top":
                count_text(sum(row[output_need] for row in upper_law_rows), stage_data["upper law count"]),
            "upper top bound without the upper holding": bound(stage_data["without upper holding"]["upper top words"]),
        })
    return raw


def raw_three(stage_data, catalog):
    upper_need = "breaks upper top binding"
    laws = range(catalog["laws"])
    holdings = range(catalog["laws"], len(catalog["knots"]))
    spare_notation = {"fresh-pair input": "fresh rows", "own-pair anchor": "touches an output",
                      "fresh-pair anchor": "touches an output", "first list": "touches an output",
                      "second list": "touches an output"}
    spared = Counter()
    for row in stage_data["lower deletions grouped by identical slot results"]:
        for i in holdings:
            if i not in row[upper_need]:
                spared[spare_notation[catalog["knots"][i].kind]] += len(row["slots"])
    assert stage_data["upper deletions"][0][upper_need]
    outside = stage_data["tower holding birth count"] + 1
    own = by_slot(stage_data, "breaks own top binding", laws)
    return {
        "outside knots": outside,
        "outputs equal the C top readings": [w == SAME for w in stage_data["output and C reading words, by slot"]],
        "three C top readings bound": bound(stage_data["baseline"]["upper top words"]),
        "three C top readings bound without the upper knot": bound(stage_data["without upper laws"]["upper top words"]),
        "tower laws needed for the knot one layer up (of 108)": lower_count(stage_data, upper_need, laws),
        "outside knots needed for the knot one layer up": count_text(lower_count(stage_data, upper_need, holdings) + 1,
                                                                   outside),
        "outside knots not needed, by kind": dict(spared),
        "each tower: laws needed at its own top": [own[slot] for slot in range(stage_data["towers"])],
        "each tower top bound": [bound(words) for words in stage_data["own top words, by checked slot"]],
    }


def compare(saved, observed, separate):
    assert set(saved) == set(observed) | set(separate), (set(saved) ^ (set(observed) | set(separate)))
    assert not (set(observed) & set(separate))
    return {"fields compared": observed, "fields outside this check": sorted(separate),
            "differences": {key: [saved[key], value] for key, value in observed.items() if saved[key] != value}}


def compare_saved(stages, catalogs):
    comparisons = {}
    three = json.loads(THREE_RAW.read_text())
    for stage, old_label in zip(STAGES[:2], ("old rows", "fresh rows")):
        observed = raw_three(stages[stage.label], catalogs[stage.lower, stage.mode])
        comparisons[f"{THREE_RAW.name}, {old_label}"] = compare(three[old_label], observed,
                                                                 {"first refused outside birth"})
    for stage, filename in zip((*STAGES[2:5], STAGES[-1]),
                               ("nine_P6_P6.json", "nine_P6_S6.json", "nine_S6_P6.json", "t27_P6_P6.json")):
        saved = json.loads((STUDY / "out" / filename).read_text())
        separate = {"seconds", "whole stage through the gate"}
        if stage.size == 9:
            separate.add("upper C top: first gadget knot kept")
            separate.add("why" if stage.lower == "S6" else "first refused outside birth (every prefix read)")
        comparisons[filename] = compare(saved, raw_joined(stages[stage.label], catalogs[stage.lower, stage.mode]),
                                        separate)
    observed = {"its tied pairs": [row["distinctions"] for row in catalogs["S6", "own pairs"]["tied pairs"]]}
    for stage, tag in zip(STAGES[-2:], ("without it", "with the upper holding")):
        data = stages[stage.label]
        needed = by_slot(data, "breaks upper top binding", range(36))
        spare = {str(slot): 36 - count for slot, count in needed.items() if count != 36}
        observed[f"spare tower laws at the upper top, {tag}"] = sum(spare.values())
        observed[f"spare by tower (upper slot), {tag}"] = spare
    saved = json.loads((STUDY / "out" / "spare27.json").read_text())
    comparisons["spare27.json"] = compare(saved, observed,
                                          {"one S6^2 tower with the 19 births: gate", "first refused birth"})
    return comparisons


def run(pilot):
    started = monotonic()
    catalogs = {}
    for key in dict.fromkeys((stage.lower, stage.mode) for stage in STAGES):
        before = monotonic()
        catalogs[key] = local_catalog(*key)
        catalogs[key]["seconds"] = round(monotonic() - before, 3)
    stages = {stage.label: summarize_stage(stage, catalogs[stage.lower, stage.mode], pilot) for stage in STAGES}
    timing = {"local seconds": {" ".join(key): row["seconds"] for key, row in catalogs.items()},
              "stage seconds": {label: row["seconds"] for label, row in stages.items()},
              "wall seconds": round(monotonic() - started, 3),
              "peak resident KiB": getrusage(RUSAGE_SELF).ru_maxrss}
    if pilot:
        return timing
    comparisons = compare_saved(stages, catalogs)
    for entry in catalogs.values():
        entry["knots"] = [describe(knot) for knot in entry["knots"]]
    return {
        "indexing": "Zero-based slots and distinction identities. A, B, C are consecutive groups. "
                    "The order of each catalog's knots defines local removal ids. Upper names are tower slots, "
                    "with the separate upper output numbered 27 when it exists.",
        "word order": "Local catalog words read (output, A, B, C). Equality words read (output, C). "
                      "Top words read (A, B, C).",
        "command": "ulimit -v 2300000\nOMP_NUM_THREADS=1 .venv/bin/python -B "
                   "research/TOWERS-JOINED-20261203-001/referee-R1/law_check.py",
        "local catalogs": {f"{key[0]}^2, {key[1]}": row for key, row in catalogs.items()},
        "stages": stages,
        "saved comparisons": comparisons,
        "timing": timing,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true", help="time two lower slots per stage before the full replay")
    args = parser.parse_args()
    result = run(args.pilot)
    if args.pilot:
        print(json.dumps(result, indent=2))
    else:
        (HERE / "law_counts.json").write_text(json.dumps(result, indent=2) + "\n")
        print(json.dumps({"timing": result["timing"], "field differences": {
            source: row["differences"] for source, row in result["saved comparisons"].items()
        }}, indent=2))
