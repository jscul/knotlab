"""Repeat the prepared two-leaf exterior section beyond a first leaf loss."""

import argparse
import json

from outer import BASE, R, legal, literal_watch, old_parities, pair, plan, replace_receipt_spends


def plan_nested():
    template, names = plan(2)
    exterior = replace_receipt_spends(template, names["exterior_inputs"])
    first_g = next(i for i, row in enumerate(exterior, 1) if row.role == "g1")
    rows = list(exterior[:first_g])
    _, double, cross, _ = rows[-4:]
    assert (double.role, cross.role) == ("leaf 1 double", "leaf 1 first cross")
    b, z = double.output, cross.output
    next_name = max(n for row in rows for n in row.row) + 1

    def pay(role, inputs):
        nonlocal next_name
        birth = R.step(role, inputs, next_name)
        next_name += 6
        rows.append(birth)
        return birth.output

    x = pay("nested X", (z[1], b[1]))
    pay("nested Y", (z[2], b[2]))
    v = pay("nested V", z[3:5])
    renaming = dict(zip(names["A"], v, strict=True))

    def copy_section(start, stop):
        i = next(i for i, row in enumerate(template) if row.role == start)
        j = next(j for j, row in enumerate(template, 1) if row.role == stop)
        for row in template[i:j]:
            new = pay(f"nested {row.role}", tuple(renaming[a] for a in row.pair))
            renaming.update(zip(row.output, new, strict=True))

    copy_section("outer double", "f")
    pay("nested exterior bridge", (z[5], x[0]))
    copy_section("leaf 1 double", "g1")
    watches = {"g1": names["g_watches"]["g1"], "nested f": pair(renaming[names["leaves"][0][0]],
                                                              renaming[names["leaves"][1][0]]),
               "nested g1": tuple(sorted(renaming[n] for n in names["g_watches"]["g1"]))}
    return tuple(rows), v, watches


def run(pilot):
    seed = R.POLICY.seed()
    rows, v, watches = plan_nested()
    slots = {row.role: i for i, row in enumerate(rows, 1)}
    first_nested = "nested f"
    if pilot:
        rows = rows[:slots[first_nested]]
    actual, receipts = legal(seed, rows)
    assert BASE.FAN.mixed_factor(actual[slots["nested V"]], (v,), 0) == 30
    omissions = ("f", "g1") if pilot else ("f", "g1", first_nested)
    variants = {omission: BASE.turn(seed, rows, (omission,)) for omission in omissions}
    results = {}
    expected = {"g1": {"f"}, first_nested: {"g1"}, "nested g1": {first_nested}}
    for target, watch in watches.items():
        slot = slots[target]
        if slot > len(rows):
            continue
        verdict = [literal_watch(cut, watch) for cut in actual[slot-1:slot+1]]
        assert verdict == ["written", "refused"]
        checked = {}
        for label, (cuts, attempts) in variants.items():
            if slots[label] >= slot:
                continue
            assert len(cuts) > slot, (label, target, attempts[-1])
            BASE.row_correspondence(actual[slot], cuts[slot], (rows[slots[label]-1],))
            checked[label] = [literal_watch(cut, watch) for cut in cuts[slot-1:slot+1]]
        predicted = {label: ["written", "written" if label in expected[target] else "refused"] for label in checked}
        assert checked == predicted, (target, checked)
        results[target] = {"slot": slot, "watch": watch, "actual": verdict, "omissions": checked}
    entrance = slots["nested V"]
    return {"new_V": v, "new_V_birth": entrance, "rows": {row.role: row.row for row in rows},
            "all_births_pass_K1_K2_K3": all(r["whole_K1_K2_K3"] == [True, True, True] for r in receipts),
            "new_V_entrance_parities": {"actual": old_parities(actual[entrance], ((v, 0),)),
                                       **{label: old_parities(cuts[entrance], ((v, 0),))
                                          for label, (cuts, _) in variants.items()}},
            "comparisons": results}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.pilot), indent=2))
