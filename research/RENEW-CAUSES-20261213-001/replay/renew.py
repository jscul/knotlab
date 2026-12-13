"""Restore a complete forty-name preparation and test the two new links."""

import argparse
import json
from collections import Counter
from fractions import Fraction
from itertools import count

from check import BASE, R, READER, Cut, fixture, literal_watch, lost_pairs, pair, two_live


def extend(rows, names):
    starts = count(99, 6)
    added = []

    def birth(label, inputs):
        step = R.step(label, inputs, next(starts))
        added.append(step)
        return step.output

    z1, z2 = (row.output for row in rows[-3:-1])
    q1 = birth("shorten Z1 once", (z1[1], z2[0]))
    birth("shorten Z1 twice", (z1[2], z2[1]))
    q = birth("release Q", z1[3:5])
    slot_q = len(rows) + len(added)
    tip = birth("new first Q double", q[:2])
    b = birth("new other Q double", q[2:4])
    fours = []
    for i in range(1, 5):
        fours.append(tip[2:])
        tip = birth(f"advance to new tip {i}", tip[:2])
    d = birth("G'", (tip[0], b[0]))
    watch_g = pair(q[4], tip[1])
    g_slot = len(rows) + len(added)
    r1, r2, r3, r4 = fours
    z1 = birth("first new adjacent cross", (r1[0], r2[0]))
    z2 = birth("second new adjacent cross", (r3[0], r4[0]))
    e = birth("e'", (r4[1], z1[0]))
    watch_e = pair(r4[3], b[1])
    e_slot = len(rows) + len(added)
    assert len(added) == 13
    before = tuple(r[1:] for r in fours) + (tip[1:], b[1:], d, z1, z2)
    after = tuple(r[1:] for r in fours[:3]) + (tip[1:], b[1:], d, z1[1:], z2, e)
    return tuple(added), {"q": q, "q_slot": slot_q, "left_z1": rows[-3].output[-1],
                          "first_shortening_receipt": q1,
                          "before_e_parts": before, "after_e_parts": after,
                          "new_D": d, "new_E": e, "new_pair": q[4:], "split_pair_at_e": r4[2:],
                          "original_receipts": names["old_receipt"] + names["new_receipt"],
                          "G'": (g_slot, watch_g), "e'": (e_slot, watch_e)}


def released_words(state, q):
    assert set(q) <= state.live
    d, word = R.missing_diagram(state)
    local, projected = R.FIRST.project(d, word, q)
    sizes = [w for w in range(7) if local.both(projected, local.weight(q, (w,)))]
    assert projected == local.weight(q, sizes)
    return {"missing_projection_weights": sizes, "missing_projection_size": local.count(projected, q),
            "permission_part_sizes": sorted(map(len, BASE.FAN.permission_parts(state)))}


def target_comparison(original_cuts, lost, other_cuts, receipts, slot, watched):
    before = other_cuts[slot - 1] if len(other_cuts) >= slot else None
    after = other_cuts[slot] if len(other_cuts) > slot else None
    if after is None:
        assert receipts[-1]["status"] in ("refused", "unavailable")
        return {"last_completed_slot": len(other_cuts) - 1, "blocked": receipts[-1]}
    read = [literal_watch(cut, watched) for cut in (before, after)]
    before, after = Cut.of(before), Cut.of(after)
    present = {p for p in lost if set(p) <= after.state.live}
    restored = present & before.offers & after.offers
    return {"named_watch_before_after": read, "restored_actual_lost_meetings": sorted(restored),
            "absent_watch_names": sorted(set(watched) - after.state.live),
            "retained_target_inputs": original_cuts[slot].roster[-1][:2]}


def price_path(cuts, rows, first_slot):
    records = []
    first_product = pairs_product = Fraction(1)
    for slot in range(first_slot, len(rows) + 1):
        p = pair(*rows[slot - 1].pair)
        old = cuts[slot - 1]
        assert p in old.offers
        degrees = Counter(n for q in old.offers for n in q)
        first = (Fraction(1, degrees[p[0]]) + Fraction(1, degrees[p[1]])) / len(degrees)
        pairs = Fraction(1, len(old.offers))
        first_product *= first
        pairs_product *= pairs
        part = next(v for v in READER.components(old.state.live, old.offers) if p[0] in v)
        assert p[1] in part
        records.append({"slot": slot, "input_names": p, "eligible_names": len(degrees),
                        "global_offers": len(old.offers), "selected_part_names": len(part),
                        "uniform_first": str(first), "uniform_pair": str(pairs)})
    return {"births": records, "uniform_first_product": str(first_product),
            "uniform_pair_product": str(pairs_product)}


def run(pilot):
    seed, rows, names, _, _, _ = fixture()
    more, new = extend(rows, names)
    all_rows = rows + more
    q, q_slot = new["q"], new["q_slot"]
    if pilot:
        all_rows = all_rows[:q_slot]
    actual, receipts = BASE.turn(seed, all_rows)
    without_e = two_live.legal_tape(seed, all_rows, ("e",))
    assert len(actual) == len(all_rows) + 1
    BASE.row_correspondence(actual[q_slot], without_e[q_slot], (rows[-1],))
    freed = released_words(actual[q_slot], q)
    other = released_words(without_e[q_slot], q)
    assert BASE.FAN.mixed_factor(actual[q_slot], (q,), 0) == 30
    assert freed["missing_projection_weights"] == [2, 4]
    assert other["missing_projection_weights"] == [1, 2, 3, 4, 5]
    outside_pair = pair(q[0], new["left_z1"])
    direct = [literal_watch(cuts[q_slot], outside_pair) for cuts in (actual, without_e)]
    assert direct == ["refused", "written"]
    result = {"retained_rows": [row.row for row in all_rows], "physical_receipts": receipts,
              "released_Q": {"slot": q_slot, "names": q, "actual": freed, "e_omitted": other,
                             "fresh_Q_with_old_Z1_survivor": [outside_pair, direct]}}
    if pilot:
        return result

    actual_cuts = [Cut.of(state) for state in actual]
    losses = {slot: lost_pairs(actual_cuts[slot - 1], actual_cuts[slot]) for slot in range(1, len(actual))}
    for label in ("G'", "e'"):
        slot, watched = new[label]
        assert watched in losses[slot]
        result[label] = {"actual_watch": two_live.watch(actual, slot, watched, "refused"),
                         "actual_lost_meetings": sorted(losses[slot]), "earlier_omissions": {}}

    for i, earlier in enumerate(all_rows[:-1]):
        suffix, suffix_receipts = BASE.turn(actual[i], all_rows[i:], (earlier.role,))
        alternate = actual[:i] + suffix
        for label in ("G'", "e'"):
            slot, watched = new[label]
            if i + 1 >= slot:
                continue
            if len(alternate) > slot:
                BASE.row_correspondence(actual[slot], alternate[slot], (earlier,))
            answer = target_comparison(actual, losses[slot], alternate, suffix_receipts, slot, watched)
            result[label]["earlier_omissions"][earlier.role] = {
                "slot": i + 1, "actual_earlier_loss_count": len(losses[i + 1]), **answer}

    old_e = result["G'"]["earlier_omissions"]["e"]
    next_g = result["e'"]["earlier_omissions"]["G'"]
    assert old_e["named_watch_before_after"] == next_g["named_watch_before_after"] == ["written", "written"]
    result["before_e_prime"] = two_live.complete_part(actual[-2], new["before_e_parts"], 40)
    result["after_e_prime"] = two_live.complete_part(actual[-1], new["after_e_parts"], 42)
    assert result["before_e_prime"]["missing_words"] == two_live.complete_part(
        actual[len(rows)-1], names["before_parts"], 40)["missing_words"]
    assert result["after_e_prime"]["missing_words"] == two_live.complete_part(
        actual[len(rows)], names["after_parts"], 42)["missing_words"]
    assert BASE.FAN.mixed_factor(actual[new["G'"][0]], (new["new_pair"],), 1) == 2
    assert BASE.FAN.mixed_factor(actual[-1], (new["split_pair_at_e"],), 1) == 2
    assert set(new["original_receipts"]) <= actual[-1].live
    old_active, old_split = new["e'"][1]
    controls = {pair(new["new_D"][0], new["new_E"][0]): "written",
                pair(new["new_E"][0], old_active): "written",
                pair(new["new_E"][0], old_split): "refused"}
    assert all(literal_watch(actual[-1], p) == answer for p, answer in controls.items())
    result["fresh_trials_after_e_prime"] = list(controls.items())
    result["named_path_weights_through_e"] = price_path(actual_cuts[:len(rows) + 1], rows, 1)
    result["named_path_weights_after_e"] = price_path(actual_cuts, all_rows, len(rows) + 1)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.pilot), indent=2))
