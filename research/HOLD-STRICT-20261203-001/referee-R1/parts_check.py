"""Recount the height-three parts, law deletions and full-input control."""

import argparse
import json
from collections import Counter
from itertools import combinations, product
from pathlib import Path
from time import perf_counter

from tower import PATTERN, Readings, groups, parts


HERE = Path(__file__).resolve().parent
HEIGHT = 3
LAWS_PER_CROSSING = 6 ** (HEIGHT - 1)
TARGETS = ((0, 3, 6), (2, 5, 6))
PIECES = ("A part", "B part", "C part", "anchors", "knot")
COMBINATIONS = ((0,), (1,), (2,), (2, 3), (0, 1), (0, 1, 2, 3), (0, 1, 2, 3, 4))


def split(outside, outputs, private):
    known = {knot for part in private for knot in part} | {outputs}
    return (*private, [knot for knot in outside if knot not in known], [outputs])


def gate_result(knots):
    from gate import check_gate

    start = perf_counter()
    gate = check_gate(knots)
    return gate.passed, {
        "distinctions": len({x for knot in knots for x in knot}),
        "seconds": round(perf_counter() - start, 3),
        "reason": gate.reason,
        "implied knots absent": len(gate.missing),
        "other bonds": len(gate.bonds),
        "tied pair witnesses": len(gate.ties),
        "first implied knot absent": next(iter(gate.missing), None),
        "first other bond": next(iter(gate.bonds), None),
    }


def lift(read, crossing):
    layer_two = read.layers[0][2]
    return tuple(layer_two[index] for index in crossing)


def spare_by_crossing(indices):
    return dict(sorted(Counter(str(i // LAWS_PER_CROSSING) for i in indices).items()))


def inspect_parts_row(base, outside, check_gate):
    knots = base + outside
    all_laws = range(len(knots))
    original = range(len(base))
    outside_laws = range(len(base), len(knots))
    row = {"outside knots": len(outside)}
    gate = None
    if check_gate:
        row["gate"], gate = gate_result(knots)
        if not row["gate"]:
            row["why"] = ("implied not-all-equal relation unheld" if gate["implied knots absent"]
                          else gate["reason"])
    with Readings(knots, groups(HEIGHT)) as read:
        top = read.layers[0][-1]
        assert read.sat(all_laws) and read.bound(all_laws, top)
        needed = read.needed(all_laws, original, top)
        spare = sorted(set(original) - set(needed))
        row["tower laws needed"] = len(needed)
        row["spare by crossing (first letter)"] = spare_by_crossing(spare)
        for crossing in TARGETS:
            name = "(" + ",".join(map(str, crossing)) + ")"
            row[f"crossing {name} bound by outside knots alone"] = read.bound(outside_laws, lift(read, crossing))
    return row, gate


def birth_order(base, outside):
    """Require a held distinction and refute premature implication just before birth.

    After a passing terminal gate, allowed words witness all prefix projections
    except possibly the equal word on a future knot. A witness immediately
    before that knot is born also works at every earlier prefix that holds it.
    """
    knots = base + outside
    held = {x for knot in base for x in knot}
    checks = []
    omitted_shared_distinction = []
    premature = []
    with Readings(knots) as read:
        for i, knot in enumerate(outside, len(base)):
            distinctions = set(knot)
            if held.isdisjoint(distinctions):
                omitted_shared_distinction.append(i - len(base) + 1)
            if distinctions <= held:
                checks.append(i)
                if read.bound(range(i), tuple(x + 1 for x in knot)):
                    premature.append(i - len(base) + 1)
            held.update(distinctions)
    return {"prefixes": len(outside), "sat queries before a knot on held distinctions": len(checks),
            "births sharing no held distinction": omitted_shared_distinction,
            "births already implied": premature}


def private_inputs(base, outside, outputs, private, anchors):
    members = tuple(group[:9] for group in groups(HEIGHT))
    count = []
    for part, block, output in zip(private, members, outputs):
        with Readings(part) as read:
            def extends(word):
                first_majorities = [sum(word[i:i + 3]) >= 2 for i in range(0, 9, 3)]
                output_value = sum(first_majorities) >= 2
                pins = [x + 1 if bit else -x - 1 for x, bit in zip(block, word)]
                pins.append(output + 1 if output_value else -output - 1)
                return read.sat(range(len(part)), pins)

            count.append(sum(map(extends, product((0, 1), repeat=9))))
    with Readings(base, groups(HEIGHT)) as read:
        output_literals = dict(zip(outputs, lift(read, TARGETS[0])))
        public_entailed = sum(read.bound(range(len(base)), tuple(output_literals.get(x, x + 1) for x in knot))
                              for knot in [*anchors, outputs])
    with Readings(base + outside) as read:
        pins = [x + 1 if bit == "1" else -x - 1 for x, bit in zip(members[0], "110011000")]
        diagnostic_extends = [read.sat(range(n), pins) for n in (len(base), len(base) + len(outside))]
    original_ids = {x for knot in base for x in knot}
    fresh_ids = [{x for knot in part for x in knot} - original_ids for part in private]
    allowed_inputs_independent = all(p.isdisjoint(q) for p, q in combinations(fresh_ids, 2))
    return {
        "nine-bit inputs with the correct reading, by private part": count,
        "coupling knots entailed by original laws with calculated readings": public_entailed,
        "private parts share no fresh distinction": allowed_inputs_independent,
        "110011000 admitted before and after births": diagnostic_extends,
    }


def inspect_lost_row(base, outside, outputs, private, anchors, gate):
    knots = base + outside
    original = range(len(base))
    all_laws = range(len(knots))
    outside_laws = range(len(base), len(knots))
    joining = knots.index(outputs)
    anchor_indices = {knots.index(anchor) for anchor in anchors}
    assert len(anchor_indices) == len(anchors) == 18
    result = {"outside knots": len(outside)}
    if gate is not None:
        result["gate"] = gate
    with Readings(knots, groups(HEIGHT)) as read:
        top, crossing = read.layers[0][-1], lift(read, TARGETS[0])
        bound_without_anchors = [i for i in outside_laws if i not in anchor_indices]
        outside_without_join = [i for i in outside_laws if i != joining]
        outside_private_only = [i for i in bound_without_anchors if i != joining]
        original_without_join = [i for i in all_laws if i != joining]
        needed = read.needed(all_laws, original, top)
        spare = sorted(set(original) - set(needed))
        result["tower laws needed at the top"] = len(needed)
        result["spare laws by the crossing of layer 2 they lie beneath (first letter)"] = spare_by_crossing(spare)
        result["spare laws by first and second letter"] = dict(sorted(Counter(
            str((i // LAWS_PER_CROSSING, (i // 6) % 6)) for i in spare).items()))
        for label, active in (("everything", all_laws), ("every tower law removed", outside_laws),
                              ("tower only", original), ("every tower law and the knot removed", outside_without_join)):
            result[f"crossing bound, {label}"] = read.bound(active, crossing)
        result["anchor knots (A[p], B[p], o_C)"] = len(anchors)
        other_crossing = lift(read, TARGETS[1])
        anchor_by_pair = {knots[i][:2]: i for i in anchor_indices}
        freed = [i for i in spare if not read.bound(
            [j for j in all_laws if j not in (i, joining, anchor_by_pair[knots[i][:2]])], top)]
        c_holding_still_after_each = sum(read.equivalent([j for j in all_laws if j != i], crossing[2], outputs[2] + 1)
                                        for i in original)
        exact = {
            "outputs equal their readings": [read.equivalent(all_laws, r, o + 1) for r, o in zip(crossing, outputs)],
            "crossing words": read.words(all_laws, crossing),
            "top words": read.words(all_laws, top),
            "joining knot implied by the rest": read.bound(original_without_join, tuple(o + 1 for o in outputs)),
            "joining knot implied by outside knots alone": read.bound(outside_without_join, tuple(o + 1 for o in outputs)),
            "top bound with all individually spare laws removed together":
                read.bound([i for i in all_laws if i not in set(spare)], top),
            "spare tower laws that free the top when their own anchor and the joining knot also go": len(freed),
            "other co-deletion indices": sorted(set(spare) - set(freed)),
            "single tower-law deletions preserving the C holding": c_holding_still_after_each,
            "crossings bound without tower or anchors, joining knot retained":
                [read.bound(bound_without_anchors, x) for x in (crossing, other_crossing)],
            "crossings bound without tower, anchors or joining knot":
                [read.bound(outside_private_only, x) for x in (crossing, other_crossing)],
            "spare tower-law indices": spare,
        }
    exact["input extension checks"] = private_inputs(base, outside, outputs, private, anchors)
    exact["birth order"] = birth_order(base, outside)
    return result, exact


def compare(expected, actual, prefix=()):
    differences = []
    for key, value in expected.items():
        if key not in actual:
            differences.append({"field": [*prefix, key], "reported": value, "checked": "not run"})
        elif isinstance(value, dict) and isinstance(actual[key], dict):
            differences.extend(compare(value, actual[key], (*prefix, key)))
            for extra in actual[key].keys() - value.keys():
                differences.append({"field": [*prefix, key, extra], "reported": "absent", "checked": actual[key][extra]})
        elif actual[key] != value:
            differences.append({"field": [*prefix, key], "reported": value, "checked": actual[key]})
    return differences


def recount(check_gate):
    base, outside, outputs, private = parts(HEIGHT)
    pieces = split(outside, outputs, private)
    part_rows, part_gates = {}, {}
    for combination in COMBINATIONS:
        name = " + ".join(PIECES[i] for i in combination)
        chosen_knots = [knot for i in combination for knot in pieces[i]]
        part_rows[name], part_gates[name] = inspect_parts_row(base, chosen_knots, check_gate)
        print(name, part_rows[name], flush=True)
    lost_rows, details = {}, {}
    full_part_name = " + ".join(PIECES)
    compact_gate = part_rows[full_part_name].get("gate")
    for all_inputs in (False, True):
        base, outside, outputs, private = parts(HEIGHT, all_inputs=all_inputs)
        anchors = split(outside, outputs, private)[3]
        if all_inputs and check_gate:
            gate, gate_details = gate_result(base + outside)
        else:
            gate, gate_details = compact_gate, part_gates[full_part_name]
        label = f"{len(outside)} births"
        lost_rows[label], details[label] = inspect_lost_row(base, outside, outputs, private, anchors, gate)
        details[label]["terminal gate"] = gate_details
        print(label, lost_rows[label], flush=True)

    reported_parts = json.loads((HERE.parent / "out" / "parts.json").read_text())
    reported_lost = json.loads((HERE.parent / "out" / "lost.json").read_text())
    return {"parts": part_rows, "parts gate details": part_gates,
            "lost": lost_rows, "construction controls": details,
            "differences from parts.json": compare(reported_parts, part_rows),
            "differences from lost.json": compare(reported_lost, lost_rows),
            "lost.py all mode absent from lost.json": "508 births" not in reported_lost,
            "law order at the first letter": PATTERN}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--smoke", action="store_true")
    mode.add_argument("--readings-only", action="store_true")
    options = parser.parse_args()
    if options.smoke:
        base, _, _, private = parts(HEIGHT)
        row, gate = inspect_parts_row(base, private[0], True)
        assert row["gate"] and row["tower laws needed"] == len(base)
        print(json.dumps({"row": row, "gate details": gate}, indent=2))
        return
    data = recount(check_gate=not options.readings_only)
    if options.readings_only:
        print(json.dumps(data, indent=2))
    else:
        (HERE / "parts_counts.json").write_text(json.dumps(data, indent=2) + "\n")


if __name__ == "__main__":
    main()
