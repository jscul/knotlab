"""Physical omissions through a peeled list, a departing ten, and its next loss."""

import argparse
import json
import sys
from dataclasses import dataclass

from check import BASE, R, parity_support, seed_check


@dataclass(frozen=True)
class Ten:
    entrance: tuple
    first_output: tuple

    @property
    def names(self):
        return self.entrance[2:] + self.first_output


def plan(two_lists):
    add = BASE.birth_factory()
    rows, watches = [], {}

    def emit(role, pair):
        birth = add(role, pair)
        rows.append(birth)
        return birth.output

    def mark(role, pair, primary, secondary):
        receipt = emit(role, pair)
        watches[role] = (len(rows), (primary, secondary))
        return receipt

    for i, pair in enumerate(BASE.SHORT_OPEN, 1):
        q = emit(f"opening {i}", pair)
    a0 = emit("A0", q[:2])
    b = emit("B", q[2:4])
    a1 = emit("A1", a0[:2])
    a = emit("tip A", a1[:2])
    r1, r2 = a0[2:], a1[2:]
    distant = mark("G2", (r2[0], b[0]), (q[4], a[2]), (q[5], a[3]))
    x = emit("X", (r1[0], a[0]))
    y = emit("Y", (a[1], x[0]))
    source1 = emit("source 1", (x[1], y[0]))
    source2 = emit("source 2", (x[2], y[1]))

    def prepare_list(source, label):
        private = emit(f"{label} B", source[:2])
        d = emit(f"{label} D", source[2:4])
        c = emit(f"{label} C", source[4:])
        p = emit(f"{label} P", private[:2])
        s = emit(f"{label} S", private[2:4])
        t = emit(f"{label} T", p[:2])
        w = emit(f"{label} W", (private[4], p[2]))
        emit(f"{label} J", (t[0], w[0]))
        emit(f"{label} high", (s[0], p[3]))
        return (Ten(c, emit(f"{label} first ten", c[:2])), Ten(d, emit(f"{label} second ten", d[:2])))

    first = prepare_list(source1, "list 1")
    second = prepare_list(source2, "list 2") if two_lists else None
    h = mark("h", (r1[1], a[2]), (r1[2], y[2]), (r1[3], y[3]))
    detached = ()
    if second:
        inputs = first[0].entrance[2], first[1].first_output[0]
        peel = mark("peel", inputs, (first[0].entrance[3], second[0].first_output[1]),
                    (first[1].first_output[1], second[1].entrance[3]))
        detached = tuple(sorted((set(first[0].names + first[1].names) - set(inputs)) | set(peel)))
    hit, survivor = second if second else first
    f = mark("f", (a[3], hit.entrance[2]), (a[4], y[2]), (a[5], y[3]))
    second_output = emit("second double in the departing ten", survivor.entrance[2:4])
    g = mark("g", (survivor.first_output[0], second_output[0]),
             (survivor.entrance[4], survivor.first_output[1]), (survivor.entrance[5], survivor.first_output[2]))
    deadline = f + a[4:] + tuple(n for n in hit.names if n != hit.entrance[2])
    assert len(set(deadline)) == 17
    parts = {"all_tens_at_h": (first + second) if second else first,
             "detached_by_default": detached, "hit_by_f": hit, "released_by_f": survivor,
             "g_pair": survivor.entrance[4:], "g_sixteen": (survivor.first_output[1:], second_output[1:], g),
             "deadline_names": deadline, "older_receipts": distant + h, "first_pair": q[4:], "h_pair": r1[2:],
             "f_pair": a[4:]}
    return tuple(rows), watches, parts


def compact_trials(cuts, watches):
    return {
        role: {"slot": slot, "pairs": pairs,
               "before_after": [[BASE.read(cuts[slot - 1], pair), BASE.read(cuts[slot], pair)] for pair in pairs]}
        for role, (slot, pairs) in watches.items() if slot < len(cuts)
    }


def omission_summary(start, rows, watches, omit):
    cuts, receipts = BASE.turn(start, rows, (omit,))
    block = None if len(cuts) == len(rows) + 1 else {"slot": len(cuts), **receipts[-1]}
    out = {"first_block": block, "through_slot": len(cuts) - 1, "watches": compact_trials(cuts, watches)}
    return cuts, out


def same_factor(a, b, names):
    d, factor = BASE.FAN.local_factor(a, names)
    e, other = BASE.FAN.local_factor(b, names)
    return factor == e.copy_to(other, d)


def whole_menus(actual, watches, anchor):
    partitions = {}
    for role, (slot, pairs) in watches.items():
        parts = BASE.FAN.permission_parts(actual[slot])
        name = anchor if anchor in actual[slot].live else pairs[0][1]
        active = next(part for part in parts if name in part)
        partitions[role] = {"parts": sorted(map(len, parts)), "offers": sum(len(p)*(len(p)-1)//2 for p in parts),
                            "anchor": name, "active_with_anchor": sorted(active), "active_part_size": len(active)}
    return partitions


def verify_departures(actual, omitted, watches, parts, two_lists):
    calc = BASE.FAN.mixed_factor
    at = {role: slot for role, (slot, _) in watches.items()}
    fslot, gslot = at["f"], at["g"]
    ten = parts["released_by_f"]
    group = ten.entrance[2:], ten.first_output
    restored = omitted["f"][fslot]
    assert parity_support(restored, (ten.names,)) == ["0", "1"]
    for branch in (actual, omitted["h"], omitted["G2"]):
        assert calc(branch[fslot], group, 1) == 432
    assert calc(actual[at["G2"]], (parts["first_pair"],), 1) == 2
    assert calc(actual[at["h"]], (parts["h_pair"],), 1) == 2
    assert calc(actual[fslot], (parts["f_pair"],), 1) == 2
    assert calc(actual[gslot], (parts["g_pair"],), 1) == 2
    assert calc(actual[gslot], parts["g_sixteen"], 0) == 27900
    protected = parts["deadline_names"] + parts["older_receipts"]
    assert set(protected) <= actual[gslot].live

    z = watches["h"][1][0][1]
    x = ten.entrance[4]
    BASE.read(actual[fslot - 1], (x, z), "written")
    BASE.read(actual[fslot], (x, z), "refused")
    BASE.read(restored, (x, z), "written")
    menus = whole_menus(actual, watches, z)
    at_h = set(menus["h"]["active_with_anchor"])
    assert set(parts["older_receipts"]) <= at_h
    assert all(set(t.names) <= at_h for t in parts["all_tens_at_h"])
    result = {"whole_menus": menus, "f_released_ten": ten.names, "ten_odd_total_missing_words": 432,
              "ten_also_separate_after_f_when_G2_or_h_is_omitted": True,
              "ten_joint_parities_when_f_is_omitted": [0, 1], "g_separate_opposite_pair": parts["g_pair"],
              "g_sixteen_groups": parts["g_sixteen"], "g_sixteen_missing_words": 27900,
              "actual_names_kept_through_g": protected}
    if two_lists:
        peel = at["peel"]
        detached = parts["detached_by_default"]
        assert len(detached) == 24
        for branch in (omitted["h"], omitted["G2"]):
            assert same_factor(actual[peel], branch[peel], detached)
        assert menus["h"]["active_part_size"] == 70 and menus["peel"]["active_part_size"] == 50
        result["default_released_factor"] = {"names": detached, "same_full_factor_with_h_or_G2_omitted": True}
    return result


def fresh_controls(actual, rows, watches, omitted):
    result = {}
    for role, (slot, (pair, _)) in watches.items():
        left, right = pair
        receipt = rows[slot - 1].output
        expected = ["refused", "written"] if role == "peel" else ["written", "refused"]
        fresh = ((receipt[0], right), (left, receipt[0]))
        actual_results = [BASE.read(actual[slot], p, answer) for p, answer in zip(fresh, expected)]
        _, unmade = omitted[role][-1].attempt(R.step("trial using omitted receipt", receipt[:2], 8100))
        assert unmade["status"] == "unavailable" and unmade["unavailable_names"] == list(receipt[:2])
        assert set(receipt[:2]) <= actual[-1].live
        BASE.read(actual[-1], receipt[:2], "written")
        result[role] = {"substituting_fresh_for_each_member": list(zip(fresh, actual_results)),
                        "actual_internal_receipt_offer": receipt[:2], "same_receipt_trial_if_omitted": unmade}
    return result


def run(two_lists):
    rows, watches, parts = plan(two_lists)
    initial = R.POLICY.seed()
    actual, receipts = BASE.turn(initial, rows)
    assert len(actual) == len(rows) + 1, receipts[-1]
    assert BASE.FAN.mixed_factor(actual[5], (R.fresh(33),), 0) == 30
    results = compact_trials(actual, watches)
    assert all(row["before_after"] == [["written", "refused"]] * 2 for row in results.values())

    omissions, summaries = {}, {}
    for role, (slot, _) in watches.items():
        cuts, summaries[role] = omission_summary(initial, rows, watches, role)
        assert len(cuts) == len(actual), (role, summaries[role]["first_block"])
        BASE.row_correspondence(actual[-1], cuts[-1], (rows[slot - 1],))
        omissions[role] = cuts

    allowed_by = {"G2": {"G2", "h"}, "h": {"h", "f"}, "peel": {"peel"}, "f": {"f", "g"}, "g": {"g"}}
    for omission, info in summaries.items():
        for at, read in info["watches"].items():
            yes = "written" if at in allowed_by[omission] else "refused"
            assert read["before_after"] == [["written", yes]] * 2, (omission, at, read)

    _, failure = omission_summary(initial, rows, watches, "source 1")
    assert failure["first_block"]["status"] == "unavailable"
    return {"physical_seed": seed_check(), "actual_births": len(rows), "actual_rows": [r.row for r in rows],
            "actual_watches": results, "named_omission_histories": summaries,
            "separation_checks": verify_departures(actual, omissions, watches, parts, two_lists),
            "fresh_controls": fresh_controls(actual, rows, watches, omissions),
            "missing_preparation_input_control": failure}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true", help="one list of two tens, with no earlier peeling cross")
    args = parser.parse_args()
    sys.setrecursionlimit(max(sys.getrecursionlimit(), 6000))
    print(json.dumps(run(not args.pilot), indent=2))
