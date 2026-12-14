"""Renew losses through prepared tens, with the preparatory six still attached."""

import argparse
import json
from importlib.util import module_from_spec, spec_from_file_location
from math import comb
from pathlib import Path


SPEC = spec_from_file_location("small_returns_exact_checks", Path(__file__).with_name("check.py"))
CHECK = module_from_spec(SPEC)
SPEC.loader.exec_module(CHECK)
BASE, R, READER, Cut = CHECK.BASE, CHECK.R, CHECK.READER, CHECK.Cut
MissingQuery = CHECK.MissingQuery
legal, literal_watch, lost_pairs, pair = CHECK.legal, CHECK.literal_watch, CHECK.lost_pairs, CHECK.pair
entrance_parities, prepared_ten = CHECK.entrance_parities, CHECK.prepared_ten
matched_plan, slot_of = CHECK.matched_plan, CHECK.slot_of


H0 = "earlier loss"


def plan(cycles):
    original, names = matched_plan(1)
    rows = list(original[:slot_of(original, H0)])

    def pay(role, inputs):
        row = R.step(role, inputs, 9+6*len(rows))
        rows.append(row)
        return row.output

    r, u = names["remainder"], names["first_double"]
    watches = {H0: names["earlier_watch"]}
    entrances = {H0: names}
    setup = {}
    for i in range(1, cycles+2):
        g, h = f"g{i}", f"H{i}"
        z = pay(f"first cross {i}", (r[0], u[0]))
        pay(g, (r[1], z[0]))
        watches[g] = pair(r[2], u[1])
        if i > cycles:
            break
        x = pay(f"X{i}", (z[1], u[1]))
        a = pay(f"A{i}", (z[3], z[4]))
        next_u = pay(f"prepare ten {i}", a[:2])
        receipt = pay(h, (z[2], u[2]))
        next_r = a[2:]
        watches[h] = pair(next_r[0], x[0])
        entrances[h] = {"remainder": next_r, "first_double": next_u}
        setup[h] = {"A": a, "X": x, "z": z[5], "source_receipt": receipt,
                    "free_pair": r[2:], "previous_loss": g}
        r, u = next_r, next_u
    return tuple(rows), watches, entrances, setup


def insert_control(rows, setup, use_receipt):
    slot = slot_of(rows, "H1")
    names = setup["H1"]
    mate = names["source_receipt"][0] if use_receipt else names["X"][0]
    row = R.step("exterior payment", (names["z"], mate), 7900)
    return rows[:slot] + (row,) + rows[slot:]


def part_containing(cut, names):
    components = READER.components(cut.state.live, cut.offers)
    return next(set(part) for part in components if set(names) <= set(part))


def support(state, names, shift=0):
    d, missing = R.missing_diagram(state)
    assert set(names) <= state.live
    return [b for b in (0, 1) if d.both(missing, d.parity(names, b ^ shift))]


def verify_raw(rows, cuts, omitted):
    prior = []
    for i, birth in enumerate(rows, 1):
        if birth.role in omitted:
            continue
        query = MissingQuery(prior)
        if i == len(cuts):
            assert set(birth.pair) - query.live or not query.offered(birth.pair)
            break
        assert set(birth.pair) <= query.live and query.offered(birth.pair), (omitted, birth)
        prior.append(birth)
    return len(prior)


def named_trial(rows, slot, watched, cuts, receipts, omitted):
    if len(cuts) <= slot:
        return {"blocked_at": len(cuts), "blocked_payment": receipts[-1]}
    keep = [row for row in rows[:slot] if row.role not in omitted]
    assert cuts[slot].roster == (tuple(range(1, 9)), *(row.row for row in keep))
    literal = [literal_watch(state, watched) for state in cuts[slot-1:slot+1]]
    raw = [MissingQuery(kept).offered(watched) for kept in (keep[:-1], keep)]
    assert literal == ["written" if status else "refused" for status in raw]
    return {"watch_before_after": literal}


def inspect(seed, rows, watches, entrances, setup, mode):
    actual, receipts = legal(seed, rows)
    slots = {row.role: i for i, row in enumerate(rows, 1)}
    all_cuts = [Cut.of(state) for state in actual]
    named_sources = tuple(label for label in watches if label in slots)
    comparison_sets = [(s,) for s in named_sources[:-1]]
    if mode == "external cross":
        comparison_sets.append(("g1", "H1"))
    tapes = {omit: BASE.turn(seed, rows, omit) for omit in comparison_sets}
    cross_checked = {"actual": verify_raw(rows, actual, ())}
    for omitted, (cuts, _) in tapes.items():
        cross_checked[" + ".join(omitted)] = verify_raw(rows, cuts, omitted)

    first_ten = entrances[H0]
    assert prepared_ten(actual[slots[H0]], first_ten) == 432
    h0_omit, _ = tapes[(H0,)]
    assert entrance_parities(h0_omit[slots[H0]], first_ten) == [0, 1]
    result = {"physical_rows": {row.role: row.row for row in rows}, "raw_SAT_legal_payment_counts": cross_checked,
              "all_actual_births_pass_K1_K2_K3": all(r["whole_K1_K2_K3"] == [True, True, True] for r in receipts),
              "losses": {}, "intermediates": {}, "acting_part_sizes": {}, "survivor_losses_by_payment": {}}

    omitted_menus = {labels: {} for labels in comparison_sets}

    def observed(labels, slot, watch, actual_losses):
        cuts, registered = tapes[labels]
        answer = named_trial(rows, slot, watch, cuts, registered, labels)
        if "watch_before_after" in answer:
            menus = omitted_menus[labels]
            for j in (slot-1, slot):
                if j not in menus:
                    menus[j] = Cut.of(cuts[j]).offers
            answer["restored_actual_pairs"] = len(actual_losses & menus[slot-1] & menus[slot])
        return answer

    for label in named_sources:
        slot, watch = slots[label], watches[label]
        response = named_trial(rows, slot, watch, actual, receipts, ())
        assert response == {"watch_before_after": ["written", "refused"]}
        losses = lost_pairs(*all_cuts[slot-1:slot+1])
        record = {"slot": slot, "watch": watch, **response,
                  "actual_losses": len(losses), "omissions": {}}
        for labels in comparison_sets:
            if all(slots[name] < slot for name in labels):
                record["omissions"][" + ".join(labels)] = observed(labels, slot, watch, losses)
        result["losses"][label] = record

    for tag, names in setup.items():
        if tag not in slots:
            continue
        i = int(tag[1:])
        slot = slots[tag]
        a_slot = slots[f"A{i}"]
        inner = names["A"]
        x1 = names["X"][0]
        outgoing = entrances[tag]
        ten = outgoing["remainder"] + outgoing["first_double"]
        a_part = part_containing(all_cuts[a_slot], inner + (x1,))
        before_part = part_containing(all_cuts[slot-1], ten + (x1,))
        after_part = part_containing(all_cuts[slot], ten)
        effective = [support(actual[a_slot], inner), support(actual[slot-1], ten, 1), support(actual[slot], ten, 1)]
        assert effective == [[0, 1], [0, 1], [0]]
        assert (len(a_part), len(before_part), len(after_part)) == (24, 28, 10)
        assert after_part == set(ten) and prepared_ten(actual[slot], outgoing) == 432
        previous = names["previous_loss"]
        g_slot = slots[previous]
        assert BASE.FAN.mixed_factor(actual[g_slot], (names["free_pair"],), 1) == 2
        assert part_containing(all_cuts[g_slot], names["free_pair"]) == set(names["free_pair"])
        result["intermediates"][tag] = {"A_at_issue": inner, "A_part_at_issue": len(a_part),
                                       "prepared_part_size_before_release": len(before_part),
                                       "released_ten": sorted(after_part), "A_effective_parities": effective,
                                       "opposite_pair_separated_by_previous_loss": names["free_pair"]}

    for i, row in enumerate(rows[slots[H0]:], slots[H0]+1):
        part = part_containing(all_cuts[i-1], row.pair)
        assert sum(set(meeting) <= part for meeting in all_cuts[i-1].offers) == comb(len(part), 2)
        result["acting_part_sizes"][row.role] = len(part)
        result["survivor_losses_by_payment"][row.role] = len(lost_pairs(*all_cuts[i-1:i+1]))

    def verdict(target, source):
        return result["losses"][target]["omissions"][source]

    kept = ["written", "written"]
    refused = ["written", "refused"]
    assert verdict("g1", H0)["watch_before_after"] == kept
    for label in setup:
        index = int(label[1:])
        assert verdict(label, f"g{index}")["watch_before_after"] == kept
        if mode == "uncut":
            assert verdict(f"g{index+1}", label)["watch_before_after"] == kept
    if mode == "uncut":
        assert all(set(rows[slots[label]-1].output) <= actual[-1].live for label in named_sources)
    if mode != "uncut":
        slot = slots["exterior payment"]
        sections = {}
        for omitted in ((), *comparison_sets):
            cuts = actual if not omitted else tapes[omitted][0]
            if len(cuts) <= slot:
                continue
            k = " + ".join(omitted) or "actual"
            sections[k] = [entrance_parities(cut, entrances["H1"]) for cut in cuts[slot-1:slot+1]]
        result["exterior_control"] = {"mode": mode, "cut": slot, "payment": rows[slot-1].row,
                                      "source_receipts_still_live": [label for label in ("g1", "H1")
                                                                    if set(rows[slots[label]-1].output) <= actual[-1].live],
                                      "entrance_A_before_after": sections,
                                      "actual_losses": len(lost_pairs(*all_cuts[slot-1:slot+1]))}
        if mode == "external cross":
            no_restore = {"watch_before_after": refused, "restored_actual_pairs": 0}
            assert verdict("g2", "g1") == verdict("g2", "H1") == no_restore
            assert verdict("g2", "g1 + H1")["watch_before_after"] == kept
        else:
            failed = verdict("g2", "H1")["blocked_payment"]
            assert failed["status"] == "unavailable" and failed["role"] == "exterior payment"
    return result


def run(pilot):
    seed = R.POLICY.seed()
    rows, watches, entrances, setup = plan(1 if pilot else 3)
    primary = inspect(seed, rows, watches, entrances, setup, "uncut")
    if pilot:
        return primary
    controls, watches, entrances, setup = plan(1)
    return {"uncut": primary,
            "exterior_cross": inspect(seed, insert_control(controls, setup, False), watches, entrances, setup, "external cross"),
            "receipt_cross": inspect(seed, insert_control(controls, setup, True), watches, entrances, setup, "receipt cross")}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.pilot), indent=2))
