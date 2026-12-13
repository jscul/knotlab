"""Test a later loss wholly outside the marked names at its source."""

import argparse
import json
from itertools import product

from check import BASE, R, Cut, literal_watch, lost_pairs, pair, two_live


def plan():
    add = BASE.birth_factory()
    rows = []

    def emit(role, inputs):
        birth = add(role, inputs)
        rows.append(birth)
        return birth.output

    for i, inputs in enumerate(BASE.SHORT_OPEN, 1):
        q = emit(f"opening {i}", inputs)
    b = emit("opening double on Q", q[:2])
    c = emit("cross Q and B", (q[2], b[0]))
    w = emit("e", (q[3], b[1]))
    slot_e = len(rows)
    u = emit("double F", b[2:4])
    y = emit("f", (b[4], u[0]))
    slot_f = len(rows)

    a1 = emit("first C double", c[:2])
    a2 = emit("second C double", c[2:4])
    a3 = emit("third C double", c[4:])
    emit("first C cross", (a1[0], a2[0]))
    emit("pin C", (a1[1], a3[0]))
    slot_pin = len(rows)

    t = emit("double W", w[:2])
    z = emit("first W cross", (w[2], t[0]))
    r = emit("g", (w[3], z[0]))
    assert (slot_e, slot_f, slot_pin, len(rows)) == (8, 10, 15, 18)
    return tuple(rows), {"Q": q, "C": c, "W": w, "Y": y, "fresh_g": r,
                         "F": b[2:], "restored_F_name": b[1], "last_original_F": b[5], "U5": u[1:],
                         "e": (slot_e, pair(q[4], c[0])), "f": (slot_f, pair(u[1], c[0])),
                         "pin C": (slot_pin, pair(w[0], a2[1])), "g": (len(rows), pair(w[4], t[1])),
                         "outside_initial_groups": (q[3:], b[1:], c),
                         "outside_after_e_groups": (b[2:], w, c)}


def parity_rows(state, groups):
    d, root = R.missing_diagram(state)
    assert set().union(*map(set, groups)) <= state.live
    return [''.join(map(str, bits)) for bits in product((0, 1), repeat=len(groups))
            if d.all((root, *(d.parity(names, bit) for names, bit in zip(groups, bits, strict=True))))]


def watched_with_pins(state, watched, pins=(), parities=()):
    d, root = R.missing_diagram(state)
    for n, value in pins:
        root = d.fix(root, n, value)
    for names, bit in parities:
        root = d.both(root, d.parity(names, bit))
    fixed = {(a, b): d.fix(d.fix(root, watched[0], a), watched[1], b) for a, b in product((0, 1), repeat=2)}
    return [tag for tag, x, y in (("00/11", (0, 0), (1, 1)), ("01/10", (0, 1), (1, 0)))
            if d.both(fixed[x], fixed[y])]


def descendant_names(names, births):
    live = set(names)
    for birth in births:
        assert set(birth.pair) <= live
        live.difference_update(birth.pair)
        live.update(birth.output)
    return tuple(sorted(live))


def compare_link(actual, actual_lost, omitted, slot, watched, receipts):
    if len(omitted) <= slot:
        assert receipts[-1]["status"] in ("unavailable", "refused")
        return {"last_completed_slot": len(omitted) - 1, "blocked": receipts[-1]}
    before, after = (Cut.of(state) for state in omitted[slot-1:slot+1])
    watched_verdict = [literal_watch(c.state, watched) for c in (before, after)]
    assert actual[slot].roster[-1] == after.state.roster[-1]
    avail = {p for p in actual_lost[slot] if set(p) <= after.state.live}
    return {"watched_before_after": watched_verdict, "restored": sorted(avail & before.offers & after.offers),
            "watch_pairs_unavailable": sorted(actual_lost[slot] - avail)}


def run(pilot):
    seed = R.POLICY.seed()
    rows, named = plan()
    slot_e, e_watch = named["e"]
    slot_f, f_watch = named["f"]
    slot_pin, pin_watch = named["pin C"]
    slot_g, g_watch = named["g"]
    taken = rows[:slot_f] if pilot else rows
    actual, receipts = BASE.turn(seed, taken)
    assert len(actual) == len(taken) + 1
    no_e = two_live.legal_tape(seed, rows[:slot_f], ("e",))
    no_f = two_live.legal_tape(seed, taken, ("f",))
    BASE.row_correspondence(actual[slot_f], no_e[slot_f], (rows[slot_e - 1],))
    assert BASE.FAN.mixed_factor(actual[5], (named["Q"],), 0) == 30
    assert BASE.FAN.mixed_factor(actual[6], (named["Q"][2:], tuple(rows[5].output)), 1)
    assert BASE.FAN.mixed_factor(actual[slot_e - 1], named["outside_initial_groups"], 0)
    assert BASE.FAN.mixed_factor(actual[slot_e], named["outside_after_e_groups"], 0)
    external = named["W"] + named["C"]
    marked = (named["last_original_F"],) + named["U5"] + named["Y"]
    assert parity_rows(actual[slot_f], (marked, external)) == ["11"]
    assert parity_rows(no_f[slot_f], (external,)) == ["0", "1"]
    assert BASE.FAN.mixed_factor(actual[slot_f], (named["W"], named["C"]), 1)
    local, missing = BASE.FAN.local_factor(actual[slot_f], marked)
    assert missing == local.all((local.parity(marked, 1), local.weight(named["U5"], (1, 2, 3, 4)),
                                 local.weight(named["Y"], (1, 2, 3, 4, 5))))
    e_pins = ((named["restored_F_name"], 0), (named["last_original_F"], 1))
    fixed_flip = watched_with_pins(no_e[slot_f], f_watch, e_pins)
    assert fixed_flip
    result = {"seed": two_live.seed_check(), "rows": [row.row for row in taken], "physical_receipts": receipts,
              "e_loss": two_live.watch(actual, slot_e, e_watch, "refused"),
              "f_loss": two_live.watch(actual, slot_f, f_watch, "refused"),
              "f_with_e_omitted": two_live.watch(no_e, slot_f, f_watch, "written"),
              "f_after_e_omission_at_pinned_names": {"pins": e_pins, "flip_orientations": fixed_flip},
              "after_f_parities_marked_and_external": ["11"], "external_parity_f_omitted": [0, 1]}
    if pilot:
        return result

    c_out = descendant_names(named["C"], rows[slot_f:slot_pin])
    w_out = descendant_names(named["W"], rows[slot_pin:slot_g])
    assert all(set(row.pair).isdisjoint(marked) for row in rows[slot_f:])
    assert set(marked) <= actual[-1].live
    after_pin = {}
    for label, cuts in (("actual", actual), ("f omitted", no_f)):
        support = parity_rows(cuts[slot_pin], (c_out, named["W"]))
        # Five C-only births toggle the total five times. The first bit below is the old C parity.
        original = sorted(f"{1-int(bits[0])}{bits[1]}" for bits in support)
        after_pin[label] = {"current_C_and_W": support, "original_C_and_W": original}
    assert after_pin["actual"]["original_C_and_W"] == ["10"]
    assert after_pin["f omitted"]["original_C_and_W"] == ["10", "11"]
    assert BASE.FAN.mixed_factor(actual[slot_pin], (named["W"],), 0) == 30
    # The W-only continuation has three births, so even final descendant parity requires an odd entrance.
    odd_W_flip = watched_with_pins(no_f[slot_g], g_watch, parities=((w_out, 0),))
    assert odd_W_flip
    result["after_C_pin"] = {"current_C_descendants": c_out, **after_pin}
    result["f_omitted_g_watch_at_odd_W_entrance"] = {"current_W_descendants": w_out,
                                                    "flip_orientations": odd_W_flip}
    result["g_loss"] = two_live.watch(actual, slot_g, g_watch, "refused")
    result["g_with_f_omitted"] = two_live.watch(no_f, slot_g, g_watch, "written")

    all_cuts = [Cut.of(state) for state in actual]
    losses = {slot: lost_pairs(all_cuts[slot-1], all_cuts[slot]) for slot in range(1, len(actual))}
    result["loss_count_by_slot"] = {rows[slot-1].role: len(lost) for slot, lost in losses.items()}
    result["earlier_omissions"] = {"f": {}, "pin C": {}, "g": {}}
    for i, earlier in enumerate(rows[:-1]):
        suffix, attempts = BASE.turn(actual[i], rows[i:], (earlier.role,))
        others = actual[:i] + suffix
        for target, slot, watched in (("f", slot_f, f_watch), ("pin C", slot_pin, pin_watch), ("g", slot_g, g_watch)):
            if i + 1 >= slot:
                continue
            if len(others) > slot:
                BASE.row_correspondence(actual[slot], others[slot], (earlier,))
            comparison = compare_link(actual, losses, others, slot, watched, attempts)
            result["earlier_omissions"][target][earlier.role] = {
                "slot": i + 1, "actual_earlier_loss_count": len(losses[i+1]), **comparison}

    assert result["earlier_omissions"]["g"]["e"]["blocked"]["role"] == "double W"
    assert result["earlier_omissions"]["g"]["e"]["blocked"]["status"] == "unavailable"
    actual_pin = [literal_watch(actual[slot], pin_watch) for slot in (slot_pin-1, slot_pin)]
    assert actual_pin == ["written", "refused"]
    assert result["earlier_omissions"]["g"]["pin C"]["watched_before_after"] == ["written", "written"]
    fresh_positive = pair(named["fresh_g"][0], g_watch[1])
    assert literal_watch(actual[-1], fresh_positive) == "written"
    result["C_pin_named_watch"] = {"pair": pin_watch, "before_after": actual_pin}
    result["fresh_g_offer"] = fresh_positive
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.pilot), indent=2))
