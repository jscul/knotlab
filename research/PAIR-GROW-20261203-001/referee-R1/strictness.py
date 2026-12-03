"""Recount strictness from the recorded knot lists and written substitutions."""

import argparse
from collections import Counter, defaultdict
from itertools import combinations, product
import json
from pathlib import Path

import z3


HERE = Path(__file__).resolve().parent
STUDY = HERE.parent / "out"
PREDECESSOR = HERE.parent.parent / "CHECK-ABOVE-20261203-001" / "out"
TOP = (0, 1, 2)


def read_json(path):
    return json.loads(path.read_text())


def tripartite(rows, height):
    knots = [tuple(row) for row in rows]
    width = 3 ** height
    assert len(knots) == len(set(knots))
    assert all(tuple(d // width for d in knot) == TOP for knot in knots)
    return knots


def parent(knot):
    return tuple(d // 3 for d in knot)


def not_all_equal(values):
    return z3.And(z3.Or(*values), z3.Not(z3.And(*values)))


def allowed(solver, assumptions):
    status = solver.check(*assumptions)
    if status not in (z3.sat, z3.unsat):
        raise RuntimeError(solver.reason_unknown())
    return status == z3.sat


def read_majorities(bottom, height, level):
    values = bottom
    for _ in range(height - level):
        values = [sum(values[i : i + 3]) >= 2 for i in range(0, len(values), 3)]
    return values


class Readings:
    def __init__(self, knots, height):
        self.knots = knots
        self.height = height
        self.solver = z3.Solver()
        self.layers = {
            level: [z3.Bool(f"r{level}_{i}") for i in range(3 ** (level + 1))]
            for level in range(height + 1)
        }
        for level in range(height):
            lower = self.layers[level + 1]
            for i, reading in enumerate(self.layers[level]):
                threshold = z3.PbGe([(x, 1) for x in lower[3 * i : 3 * i + 3]], 2)
                self.solver.add(reading == threshold)

        self.guards = [z3.Bool(f"keep_{i}") for i in range(len(knots))]
        for keep, knot in zip(self.guards, knots):
            values = [self.layers[height][d] for d in knot]
            self.solver.add(z3.Implies(keep, not_all_equal(values)))

    def equal_state(self, level, crossing, active):
        # Global complementation preserves the knots and commutes with every reading.
        zeroes = [z3.Not(self.layers[level][d]) for d in crossing]
        assumptions = [self.guards[i] for i in active] + zeroes
        if not allowed(self.solver, assumptions):
            return False
        model = self.solver.model()
        bottom = [z3.is_true(model.eval(x, model_completion=True))
                  for x in self.layers[self.height]]
        readings = read_majorities(bottom, self.height, level)
        assert not any(readings[d] for d in crossing)
        assert all(0 < sum(bottom[d] for d in self.knots[i]) < 3 for i in active)
        return True

    def profile(self, crossings):
        active = list(range(len(self.knots)))
        top_bound = not self.equal_state(0, TOP, active)
        assert top_bound, "This recount expects a bound top before deletion."
        needed = {i for i in active if self.equal_state(0, TOP, active[:i] + active[i + 1 :])}
        binding = {str(level): sum(not self.equal_state(level, knot, active) for knot in layer)
                   for level, layer in crossings.items()}
        return {
            "knots": len(self.knots),
            "top bound": top_bound,
            "crossings bound": binding,
            "needed at the top": len(needed),
            "strict": len(needed) == len(self.knots) and all(
                binding[str(level)] == len(layer) for level, layer in crossings.items()
            ),
            "needed flags in list order": "".join("1" if i in needed else "0" for i in active),
        }


def shared_pair_units(knots):
    holders = defaultdict(set)
    for knot in knots:
        for pair in combinations(knot, 2):
            holders[pair].add(knot)
    remaining = set(knots)
    units = []
    while remaining:
        first = min(remaining)
        remaining.remove(first)
        unit = [first]
        for knot in unit:
            for pair in combinations(knot, 2):
                joined = remaining & holders[pair]
                unit.extend(sorted(joined))
                remaining.difference_update(joined)
        units.append(sorted(unit))
    return units


def binds_alone(children):
    assert children
    # A block reading zero can have a single one at any slot, or no ones.
    for ones in product(range(-1, 3), repeat=3):
        if all(0 < sum(d % 3 == s for d, s in zip(knot, ones)) < 3 for knot in children):
            return False
    return True


def parent_profile(knots, upper, flags):
    unit_sizes = {knot: len(unit) for unit in shared_pair_units(upper) for knot in unit}
    groups = defaultdict(list)
    for knot, flag in zip(knots, flags, strict=True):
        groups[parent(knot)].append((knot, flag))
    assert set(groups) == set(upper), "Every parent must have children in these lists."
    return [{"parent": knot, "unit size": unit_sizes[knot], "knots": len(children),
             "spare": sum(flag == "0" for _, flag in children),
             "binds alone": binds_alone([child for child, _ in children])}
            for knot, children in sorted(groups.items())]


def summarize_parents(rows):
    groups = defaultdict(Counter)
    for row in rows:
        label = f"unit {row['unit size']}, alone {row['binds alone']}"
        groups[label].update({"parents": 1, "knots": row["knots"], "spare": row["spare"]})
    return {"parents": len(rows),
            "parents with a spare knot": sum(row["spare"] > 0 for row in rows),
            "by unit size and alone": dict(sorted(groups.items()))}


def cohort_summary(layers):
    categories = {
        "single-crossing unit, binds alone": Counter(),
        "larger unit, binds alone": Counter(),
        "needs other parents' knots to bind": Counter(),
    }
    for layer in layers:
        for row in layer["parent rows"]:
            if not row["binds alone"]:
                category = "needs other parents' knots to bind"
            elif row["unit size"] == 1:
                category = "single-crossing unit, binds alone"
            else:
                category = "larger unit, binds alone"
            categories[category].update({"parents": 1, "knots": row["knots"], "spare": row["spare"]})
    return categories


def audit_thinned(file, record, row):
    upper = tripartite(record["layers"]["2"], 2)
    first = tripartite(record["layers"]["1"], 1)
    knots = tripartite(row["thinned list"], 3)
    profile = Readings(knots, 3).profile({1: first, 2: upper})
    parents = parent_profile(knots, upper, profile["needed flags in list order"])
    return {"file": file, "run": row["run"], "growth unit": record["argv"][3], **profile,
            "spare at the top": len(knots) - profile["needed at the top"],
            "parent rows": parents, **summarize_parents(parents)}


def extra_triples(knots, height):
    """Read all potentially missing words on held distinctions of a tripartite list."""
    width = 3 ** height
    bits = [z3.Bool(f"d{i}") for i in range(3 * width)]
    solver = z3.Solver()
    for knot in knots:
        solver.add(not_all_equal([bits[d] for d in knot]))
    assert allowed(solver, ())
    held = sorted({d for knot in knots for d in knot})
    groups = [[d for d in held if d // width == g] for g in TOP]
    written = set(knots)
    # Opposite constants cover pairs and all triples in at most two groups.
    # Group constants cover mixed words on triples with one distinction per group.
    return [knot for knot in product(*groups) if knot not in written
            and not allowed(solver, [z3.Not(bits[d]) for d in knot])]


def exact_unit_stops(tower, upper):
    """Check a fixed order on a strict substitution using the last birth in each unit."""
    active = []
    results = []
    upper_set = set(upper)
    for unit in shared_pair_units(upper):
        members = [i for i, knot in enumerate(tower.knots) if parent(knot) in unit]
        before = [knot for knot in unit if tower.equal_state(2, knot, active + members[:-1])]
        active.extend(members)
        after = [knot for knot in unit if tower.equal_state(2, knot, active)]
        assert before and not after
        unit_distinctions = {d for knot in unit for d in knot}
        other_distinctions = {d for knot in upper_set.difference(unit) for d in knot}
        results.append({"first crossing of unit": unit[0], "crossings": len(unit),
                        "births": len(members), "unbound before last birth": before,
                        "distinctions held only by this unit": sorted(unit_distinctions - other_distinctions)})
    assert len(active) == len(tower.knots)
    return results


def audit_substitution(source, first, upper):
    offsets = [tuple(d - 3 * g for g, d in enumerate(knot)) for knot in first]
    knots = sorted(tuple(3 * d + s for d, s in zip(knot, local))
                   for knot in upper for local in offsets)
    tripartite(knots, 3)
    tower = Readings(knots, 3)
    profile = tower.profile({1: first, 2: upper})
    parents = parent_profile(knots, upper, profile["needed flags in list order"])
    # An unlisted lower triple has an unlisted parent triple or unwritten offsets.
    # Use a constant lift of an upper state in the former case, and the same
    # offset pattern in every upper block of its group in the latter case.
    # Conversely, an extra triple in either layer would remain forced wherever
    # paired with a written triple of the other layer.
    upper_extra = extra_triples(upper, 2)
    first_extra = extra_triples(first, 1)
    gate = not upper_extra and not first_extra
    row = {"layer above from": source, "its knots": len(upper),
           "substitution knots": len(knots), **profile,
           "gate": gate, "first cover extra triples": first_extra, "upper layer extra triples": upper_extra,
           "parents by number of children spare": dict(sorted(Counter(r["spare"] for r in parents).items())),
           "parents with spare children": [r for r in parents if r["spare"]]}
    if profile["strict"] and gate:
        # Every subset passes the gate: a new implication would force a missing
        # knot of the full list, making that knot spare at the top.
        row["strict substitution unit stops"] = exact_unit_stops(tower, upper)
    return row


def compare_fields(checked, stored, fields):
    return {field: {"recounted": checked[field], "stored": stored[field]}
            for field in fields if checked[field] != stored[field]}


def main(pilot):
    records = [(path.name, read_json(path)) for path in sorted(STUDY.glob("h3_*.json"))]
    grown = [(file, record, row) for file, record in records
             for row in record["rows"] if row["finished"]]
    uppers = {}
    for file, record in records:
        first = tripartite(record["layers"]["1"], 1)
        upper = sorted(tripartite(record["layers"]["2"], 2))
        uppers.setdefault(tuple(upper), (file, first, upper))

    thinned = [audit_thinned(*case) for case in (grown[:1] if pilot else grown)]
    supplied = list(uppers.values())
    substitutions = [audit_substitution(*case) for case in (supplied[:1] if pilot else supplied)]
    by_run = {(file, row["run"]): row["thinned"] for file, _, row in grown}
    stored_parents = {(row["file"], row["run"]): row for row in read_json(STUDY / "spare.json")}
    stored_subs = {row["layer above from"]: row for row in read_json(STUDY / "subst.json")}
    differences = []
    for row in thinned:
        key = (row["file"], row["run"])
        parent_diff = compare_fields(row, stored_parents[key],
                                     ("knots", "spare at the top", "parents", "parents with a spare knot",
                                      "by unit size and alone"))
        published_fields = {**row, "knots needed at the top": row["needed at the top"]}
        strict_diff = compare_fields(published_fields, by_run[key],
                                     ("knots", "top bound", "knots needed at the top", "strict", "crossings bound"))
        if parent_diff or strict_diff:
            differences.append({"file": key[0], "run": key[1], "strictness": strict_diff, "parents": parent_diff})
    for row in substitutions:
        file = row["layer above from"]
        diff = compare_fields(row, stored_subs[file], ("its knots", "substitution knots", "strict",
                                                      "needed at the top", "gate"))
        if diff:
            differences.append({"file": file, "substitution": diff})

    names = ("plain P6 squared", "48-knot held-pair layer", "27-knot least layer")
    controls = [(name, supplied[0][1], tripartite(row["thinned list"], 2))
                for name, row in zip(names, read_json(PREDECESSOR / "k2_supplied.json")["rows"], strict=True)]
    controls = [audit_substitution(*case) for case in (controls[:1] if pilot else controls)]
    pair = [row for row in thinned if row["growth unit"] == "pair"]
    return {
        "method": "Encode three-input majority as a Boolean threshold and query top equality with each knot removed. "
                  "Check each witness directly and each local parent reading by enumeration. "
                  "For substitution gates, check all unlisted triples in the two constituent layers.",
        "flag order": "Thinned rows follow the stored list. Substitutions use lexicographic knot order.",
        "unit size for spare categories": "Count crossings joined by shared pairs in the layer above in both arms.",
        "thinned": thinned,
        "spare categories across pair-grown lists": cohort_summary(pair),
        "spare categories across pair- and single-crossing-grown lists": cohort_summary(thinned),
        "written substitutions": substitutions,
        "predecessor substitution controls": controls,
        "differences from stored summaries": differences,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true", help="Check the first case of each kind without saving.")
    args = parser.parse_args()
    result = main(args.pilot)
    if not args.pilot:
        (HERE / "strictness.json").write_text(json.dumps(result, indent=2) + "\n")
    for key in ("thinned", "written substitutions", "predecessor substitution controls"):
        print(key, [(row["needed at the top"], row["knots"]) for row in result[key]])
    print("Differences", result["differences from stored summaries"])
