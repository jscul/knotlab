"""Two immediately usable causes on one named seventy-four-name part."""

import argparse
import json
from dataclasses import replace
from fractions import Fraction
from itertools import product

from check import BASE, R, READER, Cut, literal_watch, lost_pairs, pair, score, two_live


def plan():
    add = BASE.birth_factory()
    rows = []

    def emit(role, inputs):
        birth = add(role, inputs)
        rows.append(birth)
        return birth.output

    for i, inputs in enumerate(BASE.SHORT_OPEN, 1):
        q = emit(f"opening {i}", inputs)
    a = emit("first Q double", q[:2])
    b = emit("other Q double", q[2:4])
    fours = []
    for i in range(1, 9):
        fours.append(a[2:])
        a = emit(f"advance to tip {i}", a[:2])
    d = emit("G", (a[0], b[0]))
    slot_g = len(rows)
    zs = [emit(f"birth of Z{i // 2 + 1}", (fours[i][0], fours[i+1][0])) for i in range(0, 8, 2)]
    z1, z2, z3, z4 = zs
    u = emit("first cross on Z1 and Z2", (z1[0], z2[0]))
    v = emit("second cross on Z1 and Z2", (z1[1], z2[1]))
    e = emit("e", (fours[5][1], z1[2]))
    before = tuple(r[1:] for r in fours) + (a[1:], b[1:], d, z1[2:], z2[2:], z3, z4, u, v)
    after = tuple(r[1:] for i, r in enumerate(fours) if i != 5) + (
        a[1:], b[1:], d, z1[3:], z2[2:], z3, z4, u, v, e)

    g = add("g", (fours[7][1], z3[0]))
    f = add("f", (z1[3], u[0]))
    trials = {"g": g, "f": f}
    assert set(g.pair).isdisjoint(f.pair)
    further = tuple(add(label, inputs) for label, inputs in (
        [(f"Z3 single {i}", (z3[i], v[i-1])) for i in range(1, 4)]
        + [(f"U single {i}", (u[i], z4[i-1])) for i in range(1, 4)]))
    info = {"q": q, "before": before, "after": after, "old_receipts": d + e, "b": b[1],
            "G": (slot_g, pair(q[4], a[1])), "e": (len(rows), pair(fours[5][2], b[1])),
            "trials": trials, "families": {"g": (fours[7][1:], z3), "f": (z1[3:], u)},
            "further": further,
            "further_watches": {"g": pair(z3[4], b[1]), "f": pair(u[4], b[1])}}
    assert (slot_g, len(rows)) == (16, 23)
    return tuple(rows), info


def prefix(seed, rows, info):
    feeds = {label: two_live.legal_tape(seed, rows, (label,) if label else ())
             for label in (None, "G", "e")}
    actual = feeds[None]
    assert BASE.FAN.mixed_factor(actual[5], (info["q"],), 0) == 30
    result = {"seed": two_live.seed_check(), "rows": [row.row for row in rows],
              "before_e": two_live.complete_part(actual[-2], info["before"], 72),
              "after_e": two_live.complete_part(actual[-1], info["after"], 74)}
    for label in ("G", "e"):
        slot, watched = info[label]
        result[f"actual_{label}"] = two_live.watch(actual, slot, watched, "refused")
        BASE.row_correspondence(actual[-1], feeds[label][-1], (rows[slot - 1],))
    result["e_with_G_omitted"] = two_live.watch(feeds["G"], *info["e"], "written")
    result["actual_global_offers_after_e"] = len(Cut.of(actual[-1]).offers)
    assert result["actual_global_offers_after_e"] == 2934
    return feeds, result


def evaluate(source, birth, watched, feeds, slots, scope, fresh_partner):
    actual = Cut.of(feeds[None])
    omissions = {label: (Cut.of(feeds[label]), parent) for label, parent in slots.items()}
    audit = score(actual, omissions, birth)
    after = {label: R.write(state, birth)[0] for label, state in feeds.items()}
    offered = {label or "actual": [literal_watch(feeds[label], watched), literal_watch(state, watched)]
               for label, state in after.items()}
    assert offered["actual"] == ["written", "refused"]
    assert offered[source] == ["written", "written"]
    assert audit["omissions"][source]["restored"]
    split_pair = set(scope) - set(birth.pair)
    assert len(split_pair) == 2 and set(watched) & split_pair
    former_part = next(p for p in READER.components(actual.state.live, actual.offers) if birth.pair[0] in p)
    survivors = set(former_part) - set(birth.pair) - split_pair
    assert set(audit["lost"]) == {pair(a, b) for a, b in product(split_pair, survivors)}
    fresh = pair(birth.output[0], fresh_partner)
    assert literal_watch(after[None], fresh) == "written"
    return after, {**audit, "named_watch": watched, "watch_before_after": offered, "fresh_offer": fresh,
                   "formerly_together": len(former_part), "detached_pair": sorted(split_pair)}


def test_trial(label, birth, feeds, slots, info):
    source = {"g": "G", "f": "e"}[label]
    other_source = {"G": "e", "e": "G"}[source]
    scope = info["families"][label][0]
    watched = pair(next(x for x in scope if x not in birth.pair), info["b"])
    after, result = evaluate(source, birth, watched, feeds, slots, scope, info["b"])
    assert result["watch_before_after"][other_source] == ["written", "refused"], result
    assert not result["omissions"][other_source]["restored"], result
    assert set(info["old_receipts"]) <= after[None].live
    return after, result


def test_orders(feeds, slots, info):
    orders = {}
    final = {}
    for order in (("g", "f"), ("f", "g")):
        cuts = feeds
        recorded = []
        for label in order:
            cuts, audit = test_trial(label, info["trials"][label], cuts, slots, info)
            recorded.append(audit)
        orders[" then ".join(order)] = recorded
        final[order] = cuts
    first, second = final.values()
    equivalences = {label or "actual": READER.REPLAY.compare_whole(first[label], second[label])
                    for label in feeds}
    return orders, equivalences, first[None]


def all_family_payments(feeds, slots, info):
    found = {}
    for label, (a, b) in info["families"].items():
        rows = []
        for inputs in product(a, b):
            trial = replace(info["trials"][label], pair=inputs)
            _, report = test_trial(label, trial, feeds, slots, info)
            rows.append({"payment": report["payment"], "watch": report["named_watch"],
                         "lost_meetings": len(report["lost"]), "restored_meetings": {
                             source: len(audit["restored"]) for source, audit in report["omissions"].items()}})
        assert len(rows) == 18 and all(row["lost_meetings"] == 140 for row in rows)
        found[label] = rows
    names = len(feeds[None].live)
    all_offers = len(Cut.of(feeds[None]).offers)
    return {"named_then_possible": found, "probability_of_each_family": {
            "given_service_of_active_part": str(Fraction(18, 2701)),
            "uniform_first_global": str(Fraction(18, 2701) * Fraction(74, names)),
            "uniform_pair_global": str(Fraction(18, all_offers))}}


def further_uses(seed, rows, info):
    tape = rows + tuple(info["trials"].values()) + info["further"]
    actual = two_live.legal_tape(seed, tape)
    all_results = {"rows": [birth.row for birth in info["further"]], "watches": {}}
    for label, slot in (("g", len(tape) - 3), ("f", len(tape))):
        watched = info["further_watches"][label]
        target = tape[slot - 1]
        before, after = (Cut.of(state) for state in actual[slot-1:slot+1])
        assert watched in lost_pairs(before, after)
        audits = {"actual": two_live.watch(actual, slot, watched, "refused")}
        # Compare the other chosen payment as well, on the same physical names.
        for omission in ("g", "f"):
            alternative = two_live.legal_tape(seed, tape[:slot], (omission,))
            BASE.row_correspondence(actual[slot], alternative[-1], (info["trials"][omission],))
            audits[omission] = [literal_watch(state, watched) for state in alternative[-2:]]
            assert audits[omission] == ["written", "written" if label == omission else "refused"]
        assert set(info["old_receipts"]) <= actual[slot].live
        all_results["watches"][label] = {"target": target.row, "watch": watched,
                                         "actual_lost_meetings": len(lost_pairs(before, after)),
                                         "before_after": audits}
    return all_results


def unavailable_suppliers(seed, rows, info):
    audit = {}
    for target, supplier in (("g", "birth of Z3"), ("f", "first cross on Z1 and Z2")):
        birth = info["trials"][target]
        _, receipts = BASE.turn(seed, rows + (birth,), (supplier,))
        assert receipts[-1]["role"] == target and receipts[-1]["status"] == "unavailable"
        audit[target] = {"omitted_supplier": supplier, **receipts[-1]}
    return audit


def run(pilot):
    seed = R.POLICY.seed()
    rows, info = plan()
    feeds, result = prefix(seed, rows, info)
    cuts = {label: tape[-1] for label, tape in feeds.items()}
    slots = {label: rows[info[label][0] - 1] for label in ("G", "e")}
    result["trial_rows"] = {label: birth.row for label, birth in info["trials"].items()}
    if pilot:
        _, result["pilot"] = test_trial("g", info["trials"]["g"], cuts, slots, info)
        return result
    first_second, equivalence, final = test_orders(cuts, slots, info)
    result["orders"] = first_second
    result["literal_order_equivalence"] = equivalence
    result["actual_parts_after_both"] = sorted(map(len, READER.components(final.live, Cut.of(final).offers)))
    result["two_families"] = all_family_payments(cuts, slots, info)
    result["unavailable_supplier_controls"] = unavailable_suppliers(seed, rows, info)
    result["further_actual_uses"] = further_uses(seed, rows, info)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.pilot), indent=2))
