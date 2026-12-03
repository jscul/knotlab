"""Exact outer-stage checks, using only the independent gate and reconstructions.

All knot labels in the output are zero based. Readout words are written in
the order of the listed distinctions or readings. A knot deletion that
allows an equal top word also certifies that the knot is not implied by
the remaining stage. In a faithful final stage, these certificates suffice
for all prefixes: any pair or triple restriction in a prefix persists in
the final stage, and an unlaid final knot cannot be implied by that prefix.
"""

import argparse
from itertools import combinations, product
import json
from pathlib import Path
from time import monotonic

from pysat.solvers import Minisat22

from gate_core import Holdings, embed_knots, gate, tower


HERE = Path(__file__).resolve().parent
ARCHIVE = HERE.parent / "out"
NAE_WORDS = ["001", "010", "011", "100", "101", "110"]
ALL_WORDS = ["".join(map(str, word)) for word in product(range(2), repeat=3)]
CASES = {
    f"h{height}_o{outer_height}_{choice}_{pattern}": (height, outer_height, choice, pattern)
    for height, outer_height, patterns in ((3, 1, ("P6", "S6")), (4, 2, ("P6",)))
    for pattern in patterns
    for choice in ("blocks", "across")
}


class Readout:
    """Check exact projections with selected knots present and no other restrictions."""

    def __init__(self, knots):
        self.knots = knots
        raw_count = max(max(knot) for knot in knots) + 1
        self.selectors = list(range(raw_count + 1, raw_count + 1 + len(knots)))
        self.next_variable = self.selectors[-1] + 1
        clauses = []
        for selector, knot in zip(self.selectors, knots):
            vars_ = [label + 1 for label in knot]
            clauses.append([-selector, *vars_])
            clauses.append([-selector, *(-label for label in vars_)])
        self.solver = Minisat22(bootstrap_with=clauses)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.solver.delete()

    def majority(self, a, b, c):
        value = self.next_variable
        self.next_variable += 1
        for left, right in combinations((a, b, c), 2):
            self.solver.add_clause([-left, -right, value])
            self.solver.add_clause([left, right, -value])
        return value

    def layers(self, start, depth):
        layers = [list(start)]
        for _ in range(depth):
            previous = layers[-1]
            if len(previous) % 3:
                raise ValueError("The readouts must have three children per block")
            layers.append([
                self.majority(*previous[i : i + 3])
                for i in range(0, len(previous), 3)
            ])
        return layers

    def activate(self, active):
        present = set(active)
        return [variable if i in present else -variable for i, variable in enumerate(self.selectors)]

    def allows(self, assumptions, readings, word):
        return self.solver.solve(assumptions=assumptions + [
            variable if bit == "1" else -variable
            for variable, bit in zip(readings, word, strict=True)
        ])

    def words(self, active, readings):
        assumptions = self.activate(active)
        return [word for word in ALL_WORDS if self.allows(assumptions, readings, word)]

    def necessary(self, active, test, readings):
        """Knot indices whose deletion restores 000 on the indicated readout."""
        assumptions = self.activate(active)
        assumptions.extend(-variable for variable in readings)
        restores = []
        for i in test:
            variable = self.selectors[i]
            assert assumptions[i] == variable
            assumptions[i] = -variable
            if self.solver.solve(assumptions=assumptions):
                model = self.solver.get_model()
                x, y, z = self.knots[i]
                assert (model[x] > 0) == (model[y] > 0) == (model[z] > 0)
                restores.append(i)
            assumptions[i] = variable
        return restores

    def opposite(self, active, left, right):
        assumptions = self.activate(active)
        return all(not self.solver.solve(assumptions=assumptions + [sign * left, sign * right])
                   for sign in (-1, 1))

    def prefix_witnesses(self, base_count):
        """One check per future knot whose distinctions are already held.

        For such a knot, it suffices to check the last prefix before it is
        laid. Earlier prefixes can only allow more states. Knots that bring
        a new distinction are outside every earlier prefix's support.
        """
        assumptions = self.activate(range(base_count))
        held = {label for knot in self.knots[:base_count] for label in knot}
        checked = 0
        for i in range(base_count, len(self.knots)):
            knot = self.knots[i]
            if all(label in held for label in knot):
                checked += 1
                if not self.solver.solve(assumptions=assumptions + [-label - 1 for label in knot]):
                    return {"checked": checked, "first premature knot": list(knot), "birth": i - base_count + 1}
            held.update(knot)
            assumptions[i] = self.selectors[i]
        return {"checked": checked, "first premature knot": None}


def selected_readings(height, outer_height, choice):
    side = 3 ** (height - 1)
    size = 3 ** outer_height
    a = list(range(side))
    if choice == "across":
        a = [i for last in range(3) for i in range(last, side, 3)]
    x = a[:size]
    return [x, [side + i for i in x], a[size : 2 * size]]


def construct(case):
    height, outer_height, choice, pattern = case
    inner = tuple(tower(height))
    groups = selected_readings(height, outer_height, choice)
    indices = sum(groups, [])
    holder = Holdings(3 ** (height + 1))
    for index in indices:
        holder.hold(1, index)
    readout_laws = tuple(tower(outer_height, pattern))
    labels = [holder.outputs[1, index] for index in indices]
    outer = tuple(tuple(sorted(labels[x] for x in law)) for law in readout_laws)
    return inner, groups, labels, tuple(holder.births), readout_laws, outer


def gate_record(result):
    return {
        "kept": bool(result.ok),
        "reason": result.reason,
        "distinctions": result.witness,
        "missing word": result.missing_word,
    }


def check_birth_order(base, births):
    held = {label for knot in base for label in knot}
    for index, knot in enumerate(births, start=1):
        if held.isdisjoint(knot):
            return index
        held.update(knot)
    return None


def connected_order(base, remaining):
    """Use only births that share a distinction with the current stage."""
    held = {label for knot in base for label in knot}
    births = []
    while remaining:
        waiting = []
        for knot in remaining:
            if held.isdisjoint(knot):
                waiting.append(knot)
            else:
                births.append(knot)
                held.update(knot)
        if len(waiting) == len(remaining):
            raise ValueError(f"Cannot reach {len(waiting)} next-layer laws from the starting copy")
        remaining = waiting
    return tuple(births)


def check_outer(case):
    height, outer_height, choice, pattern = case
    inner, groups, labels, gadget_knots, readout_laws, outer = construct(case)
    all_knots = inner + gadget_knots + outer
    inner_ids = range(len(inner))
    gadget_ids = range(len(inner), len(inner) + len(gadget_knots))
    outer_ids = range(gadget_ids.stop, len(all_knots))
    outside_ids = range(gadget_ids.start, outer_ids.stop)
    full_ids = range(len(all_knots))
    layer_indices = sum(groups, [])
    result = {"groups": groups, "counts of tower, gadget, outer laws": [len(inner), len(gadget_knots), len(outer)]}

    started = monotonic()
    final_gate = gate(all_knots)
    result["whole stage gate"] = gate_record(final_gate)
    result["seconds for whole stage gate"] = round(monotonic() - started, 3)
    started = monotonic()
    outside_only_gate = gate(gadget_knots + outer)
    result["outside-only stage gate"] = gate_record(outside_only_gate)
    result["seconds for outside-only gate"] = round(monotonic() - started, 3)

    with Readout(all_knots) as readout:
        layers = readout.layers(range(1, 3 ** (height + 1) + 1), height)
        raw_layer = [layers[1][i] for i in layer_indices]
        raw_top = readout.layers(raw_layer, outer_height)[-1]
        held_top = readout.layers([label + 1 for label in labels], outer_height)[-1]
        inner_top = layers[-1]
        result["tower top words"] = readout.words(full_ids, inner_top)
        result["tower top words without outside knots"] = readout.words(inner_ids, inner_top)
        result["tower laws necessary at tower top"] = len(readout.necessary(full_ids, inner_ids, inner_top))
        result["outside knots necessary at tower top"] = len(readout.necessary(full_ids, outside_ids, inner_top))
        result["held-input outer top"] = {
            "all": readout.words(full_ids, held_top),
            "no outer laws": readout.words(range(gadget_ids.stop), held_top),
            "outer laws only": readout.words(outer_ids, held_top),
            "tower laws necessary": len(readout.necessary(full_ids, inner_ids, held_top)),
            "gadget knots necessary": len(readout.necessary(full_ids, gadget_ids, held_top)),
            "outer laws necessary": len(readout.necessary(full_ids, outer_ids, held_top)),
        }
        result["tower-reading outer top"] = {
            "all": readout.words(full_ids, raw_top),
            "no outer laws": readout.words(range(gadget_ids.stop), raw_top),
            "no outside knots": readout.words(inner_ids, raw_top),
            "no tower laws": readout.words(outside_ids, raw_top),
            "outer laws only": readout.words(outer_ids, raw_top),
            "tower laws necessary": len(readout.necessary(full_ids, inner_ids, raw_top)),
            "gadget knots necessary": len(readout.necessary(full_ids, gadget_ids, raw_top)),
            "outer laws necessary": len(readout.necessary(full_ids, outer_ids, raw_top)),
            "gadget knots necessary without tower": len(readout.necessary(outside_ids, gadget_ids, raw_top)),
            "outer laws necessary without tower": len(readout.necessary(outside_ids, outer_ids, raw_top)),
        }
        result["gadget knots alone force the two top readings to be opposites"] = all(
            readout.opposite(gadget_ids, left, right) for left, right in zip(raw_top, held_top)
        )
        side = 3 ** (height - 1)
        held = set(layer_indices)
        hidden = []
        for law in readout_laws:
            a, b, other_a = (layer_indices[i] for i in law)
            other_b = other_a + side
            assert a + side == b and other_b not in held
            readings = [layers[1][i] for i in (a, b, other_b)]
            hidden.append({
                "outer law on readings": [a, b, other_a],
                "joint readings": [a, b, other_b],
                "joint words": readout.words(full_ids, readings),
                "only tower": readout.words(inner_ids, readings),
                "only outside knots": readout.words(outside_ids, readings),
            })
        result["hidden joint projections"] = hidden
        a, b, other_a = hidden[0]["outer law on readings"]
        tower_control = [layers[1][i] for i in (a, b, other_a)]
        outside_control = [3 * a + 1, 3 * b + 1, 3 * a + 2, 3 * b + 2]
        result["shared states refused by the other part"] = {
            "tower state": {
                "layer-one readings": [a, b, other_a], "word": "000",
                "allowed by tower alone": readout.allows(readout.activate(inner_ids), tower_control, "000"),
                "allowed together": readout.allows(readout.activate(full_ids), tower_control, "000"),
            },
            "outside state": {
                "distinctions": [variable - 1 for variable in outside_control], "word": "0011",
                "allowed by outside knots alone": readout.allows(readout.activate(outside_ids), outside_control, "0011"),
                "allowed together": readout.allows(readout.activate(full_ids), outside_control, "0011"),
            },
        }
        spares = []
        for i, knot in enumerate(all_knots):
            if readout.necessary(full_ids, [i], [label + 1 for label in knot]) == []:
                spares.append(list(knot))
        result["knots implied by the other knots"] = spares
        premature = readout.prefix_witnesses(len(inner)) if final_gate.ok else None
        result["prefix witness checks"] = premature
        if premature is not None:
            result["gate prefixes verified"] = (
                len(outside_ids) if premature["first premature knot"] is None else None
            )
    result["first birth without shared distinction"] = check_birth_order(inner, gadget_knots + outer)
    interleaved = gadget_knots[:3] + outer[:1] + gadget_knots[3:] + outer[1:]
    interleaved_shared = check_birth_order(inner, interleaved)
    result["first outer birth after only one gadget"] = {
        "first birth without shared distinction": interleaved_shared,
        "gate prefixes verified": len(interleaved) if final_gate.ok and not spares and interleaved_shared is None else None,
    }
    result["archive comparison"] = archive_comparison(case, result)
    if case == CASES["h3_o1_blocks_P6"]:
        old = json.loads((ARCHIVE / "outer_checks.json").read_text())
        raw = result["tower-reading outer top"]
        reproduced = {
            "tower laws needed for the outer binding (of 216)": raw["tower laws necessary"],
            "outer top bound with every tower law removed": raw["no tower laws"] == NAE_WORDS,
        }
        result["outer_checks.json tower comparison"] = {
            key: [old[key], value] for key, value in reproduced.items() if old[key] != value
        }
    return result


def archive_comparison(case, result):
    path = ARCHIVE / archive_name(case)
    old = json.loads(path.read_text())
    _, gadgets, outer = result["counts of tower, gadget, outer laws"]
    held = result["held-input outer top"]
    raw = result["tower-reading outer top"]
    reproduced = {
        "groups (layer-1 readings)": result["groups"],
        "gadget knots": gadgets,
        "outer laws": outer,
        "whole stage through the gate": result["whole stage gate"]["kept"],
        "outer top words (sign of held distinctions)": len(held["all"]),
        "outer top words without the outer laws": len(held["no outer laws"]),
        "outer top bound": held["all"] == NAE_WORDS,
        "outer laws needed at the outer top": held["outer laws necessary"],
        "gadget knots needed at the outer top": held["gadget knots necessary"],
        "every outside knot needed (strict kind)": (
            held["all"] == NAE_WORDS
            and held["outer laws necessary"] == outer and held["gadget knots necessary"] == gadgets
        ),
        "outer top read from the tower readings: words": len(raw["all"]),
        "outer top read from the tower readings: words without any outside knot": len(raw["no outside knots"]),
        "read from the tower readings: outer laws needed": raw["outer laws necessary"],
        "read from the tower readings: gadget knots needed": raw["gadget knots necessary"],
        "read from the tower readings: every outside knot needed (strict kind)": (
            raw["all"] == NAE_WORDS
            and raw["outer laws necessary"] == outer and raw["gadget knots necessary"] == gadgets
        ),
        "tower top words": len(result["tower top words"]),
        "tower laws needed at the top": result["tower laws necessary at tower top"],
    }
    if result.get("gate prefixes verified") == gadgets + outer:
        reproduced["first refused prefix"] = None
    return {
        "archive": path.name,
        "fields checked": len(reproduced),
        "differences": {key: [old.get(key), value] for key, value in reproduced.items() if old.get(key) != value},
    }


def check_extension(case):
    height, _, _, _ = case
    inner, _, _, gadget_knots, _, outer = construct(case)
    next_inner = tuple(tower(height + 1))
    mapped_inner = tuple(embed_knots(inner, height))
    mapped_outside = tuple(embed_knots(gadget_knots + outer, height))
    mapped_laws = set(mapped_inner)
    assert mapped_laws <= set(next_inner)
    base = mapped_inner + mapped_outside
    births = connected_order(base, [knot for knot in next_inner if knot not in mapped_laws])
    all_knots = base + births
    started = monotonic()
    result = gate(all_knots)
    record = {
        "height": height + 1,
        "whole stage gate": gate_record(result),
        "seconds for whole stage gate": round(monotonic() - started, 3),
        "new tower laws": len(births),
        "first birth without shared distinction": check_birth_order(base, births),
        "first five births": births[:5],
    }
    archived = json.loads((ARCHIVE / archive_name(case)).read_text())
    archived_result = archived.get("next layer of the tower through the gate")
    record["archive gate verdict"] = archived_result
    if archived_result is not None:
        record["matches archive"] = archived_result == result.ok
    if result.ok:
        with Readout(all_knots) as readout:
            prefix_result = readout.prefix_witnesses(len(base))
        record["prefix witness checks"] = prefix_result
        record["gate prefixes verified"] = (
            len(births) if prefix_result["first premature knot"] is None else None
        )
    return record


def archive_name(case):
    height, outer_height, choice, pattern = case
    suffix = "_S6" if pattern == "S6" else ""
    return f"outer_h{height}_o{outer_height}_{choice}{suffix}.json"


def check_missing(case):
    height, _, _, _ = case
    inner, groups, _, gadgets, readout_laws, outer = construct(case)
    all_knots = inner + gadgets + outer
    n = 3 ** (height + 1)
    indices = sum(groups, [])
    partner = 3 ** (height - 1)
    rows = {}
    for law in readout_laws:
        a, b, other_a = (indices[i] for i in law)
        target = other_a + partner
        if target in rows:
            rows[target]["outer laws reading this partner"].append([a, b, other_a])
            continue
        holder = Holdings(n)
        for i in indices:
            holder.hold(1, i)
        births = tuple(holder.hold(1, target))
        assert len(births) == 3
        results = [gate_record(gate(all_knots + births[:i])) for i in range(1, 4)]
        first = next((i for i, result in enumerate(results, 1) if not result["kept"]), None)
        rows[target] = {
            "outer laws reading this partner": [[a, b, other_a]],
            "first refused birth": first,
            "prefix gates": results,
        }
    return rows


def check_inside_all_a():
    height = 3
    inner = tuple(tower(height))
    n = 3 ** (height + 1)
    holder = Holdings(n)
    for i in range(2 * 3 ** (height - 1)):
        holder.hold(1, i)
    outer = tuple(tuple(holder.outputs[1, i] for i in knot) for knot in tower(1))
    gadgets = tuple(holder.births)
    all_knots = inner + gadgets + outer
    result = gate(all_knots)
    with Readout(all_knots) as readout:
        prefix_result = readout.prefix_witnesses(len(inner)) if result.ok else None
    return {
        "full gate": gate_record(result),
        "prefix witness checks": prefix_result,
        "gate prefixes verified": len(gadgets + outer) if prefix_result and prefix_result["first premature knot"] is None else None,
        "first birth without shared distinction": check_birth_order(inner, gadgets + outer),
    }


def check_holding_order():
    case = CASES["h3_o1_blocks_P6"]
    height, _, _, _ = case
    inner, groups, _, gadgets, readout_laws, outer = construct(case)
    indices = sum(groups, [])
    side = 3 ** (height - 1)
    missing_target = indices[readout_laws[0][2]] + side
    holder = Holdings(3 ** (height + 1))
    for i in indices:
        holder.hold(1, i)
    dependencies = tuple(holder.hold(1, missing_target))
    before = inner + gadgets + dependencies
    hold_first = gate_record(gate(before))
    next_knot = gate_record(gate(before + outer[:1]))

    nonexposing_holder = Holdings(3 ** (height + 1))
    for i in indices:
        nonexposing_holder.hold(1, i)
    nonexposing = [i + side for i in range(side) if i not in indices]
    extra = tuple(knot for i in nonexposing for knot in nonexposing_holder.hold(1, i))
    all_knots = inner + gadgets + outer + extra
    final_gate = gate(all_knots)
    with Readout(all_knots) as readout:
        prefix_result = readout.prefix_witnesses(len(all_knots) - len(extra)) if final_gate.ok else None
    return {
        "hold exposing reading first": missing_target,
        "gate after holding it before outer births": hold_first,
        "first outer-law gate when already held": next_knot,
        "hold nonexposing B readings after outer births": nonexposing,
        "nonexposing terminal gate": gate_record(final_gate),
        "nonexposing prefix witness checks": prefix_result,
        "nonexposing prefixes verified": len(extra) if prefix_result and prefix_result["first premature knot"] is None else None,
    }


def check_controls(case):
    missing = check_missing(case)
    record = {"missing partners": missing}
    if case != CASES["h3_o1_blocks_P6"]:
        return record
    record["other choice: outer P6 wholly in A, all A/B held"] = check_inside_all_a()
    record["other holdings and order"] = check_holding_order()
    old = json.loads((ARCHIVE / "outer_checks.json").read_text())
    differences = []
    for expected in old["holding the missing reading after the outer layer"]:
        target = expected["missing B reading"]
        actual = missing[target]
        if expected["outer law (readings)"] not in actual["outer laws reading this partner"]:
            differences.append([target, "outer law on readings"])
        if actual["first refused birth"] != expected["first refused birth holding it"]:
            differences.append([target, "birth number"])
        refused = actual["first refused birth"]
        why = actual["prefix gates"][refused - 1]["reason"] if refused is not None else None
        if why != expected["why"]:
            differences.append([target, "refusal reason"])
    path = "outer P6 inside group A, all A and B readings held: first refused birth"
    if old[path] is not None or not record["other choice: outer P6 wholly in A, all A/B held"]["gate prefixes verified"]:
        differences.append(path)
    record["archive: outer_checks.json"] = {"differences": differences}
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("section", choices=("outside", "extension", "controls"))
    parser.add_argument("cases", nargs="*", metavar="CASE", help="one or more of " + ", ".join(CASES))
    parser.add_argument("--output", type=Path, help="Merge each completed record into this JSON file")
    args = parser.parse_args()
    unknown = set(args.cases) - CASES.keys()
    if unknown:
        parser.error("unknown cases " + ", ".join(sorted(unknown)))
    sections = {"outside": check_outer, "extension": check_extension, "controls": check_controls}
    output = {}
    if args.output and args.output.exists():
        output = json.loads(args.output.read_text())
    output.setdefault(args.section, {})
    for name in args.cases or CASES:
        started = monotonic()
        record = sections[args.section](CASES[name])
        record["seconds"] = round(monotonic() - started, 3)
        output[args.section][name] = record
        if args.output:
            args.output.write_text(json.dumps(output, indent=2) + "\n")
            print(f"{args.section} {name}: {record['seconds']}s", flush=True)
        else:
            print(json.dumps(record, indent=2), flush=True)


if __name__ == "__main__":
    main()
