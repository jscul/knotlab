"""Check the first prepared ten along a sequence with two prepaid doubles."""

import argparse
import json
from importlib.util import module_from_spec, spec_from_file_location
from itertools import count
from pathlib import Path


SOURCE = Path(__file__).resolve().parents[2] / "SMALL-RETURNS-20261213-001/replay/check.py"
SPEC = spec_from_file_location("small_return_physical_checks", SOURCE)
CHECK = module_from_spec(SPEC)
SPEC.loader.exec_module(CHECK)
BASE, R, READER, Cut = CHECK.BASE, CHECK.R, CHECK.READER, CHECK.Cut
legal, lost_pairs, literal_watch, pair = CHECK.legal, CHECK.lost_pairs, CHECK.literal_watch, CHECK.pair
raw_watch, raw_payments, slot_of = CHECK.raw_watch, CHECK.raw_payments, CHECK.slot_of
MissingQuery = CHECK.MissingQuery


def plan(k):
    rows, numbers = [], count(9, 6)

    def pay(label, inputs):
        row = R.step(label, inputs, next(numbers))
        rows.append(row)
        return row.output

    for i, inputs in enumerate(BASE.SHORT_OPEN, 1):
        root = pay(f"opening {i}", inputs)

    b = pay("B1", root[:2])
    d = pay("D1", root[2:4])
    checkpoints = []
    for j in range(1, k+1):
        c = pay(f"C{j}", root[4:])
        i = pay(f"I{j}", b[:2])
        s = pay(f"S{j}", b[2:4])
        t = pay(f"T{j}", i[:2])
        w = pay(f"W{j}", (b[4], i[2]))
        pay(f"J{j}", (t[0], w[0]))
        prepaid = ()
        if j < k:
            prepaid = (f"B{j+1}", f"D{j+1}")
            next_b = pay(prepaid[0], d[:2])
            next_d = pay(prepaid[1], d[2:4])
        label = f"h{j}"
        pay(label, (s[0], i[3]))
        checkpoints.append({"high": label, "watch": pair(c[0], d[4]), "D": d, "C": c, "prepaid": prepaid})
        if j < k:
            root, b, d = d, next_b, next_d

    u = pay("last first double", d[:2])
    v = pay("last second double", d[2:4])
    pay("f", (u[0], v[0]))
    return tuple(rows), checkpoints, {"high": "f", "watch": pair(d[4], u[1]),
                                       "ten": {"remainder": d[2:], "first_double": u}}


def delayed_order(rows, checkpoints):
    changed = list(rows)
    for high in checkpoints[:-1]:
        early = high["prepaid"]
        boundary = next(j for j, r in enumerate(changed) if r.role == high["high"])
        prep = changed[boundary-2:boundary]
        assert tuple(r.role for r in prep) == early
        assert set(prep[0].pair + prep[1].pair).isdisjoint(changed[boundary].pair)
        changed[boundary-2:boundary+1] = [changed[boundary], *prep]
    return tuple(changed)


def menu_parts(cut):
    parts = tuple(map(frozenset, READER.components(cut.state.live, cut.offers)))
    assert cut.offers == {pair(a, b) for p in parts for a in p for b in p if a < b}
    return parts


def chosen_ancestry(rows, actual, menus, checkpoints, last):
    high_slots = [slot_of(rows, rec["high"]) for rec in checkpoints]
    soon = last["high"]
    trace = {}
    previous = None
    for cut in range(high_slots[0], slot_of(rows, soon)):
        stage = max(j for j, slot in enumerate(high_slots) if slot <= cut)
        rec = checkpoints[stage]
        active = rec["D"][4]
        if rec["prepaid"] and slot_of(rows, rec["prepaid"][1]) <= cut:
            active = checkpoints[stage+1]["D"][4]
        containing = next(p for p in menus[cut] if active in p)
        if previous is not None and previous != active:
            assert previous in containing
        actual_state = actual[cut]
        assert active in actual_state.live
        trace[cut] = {"continuing_name": active, "whole_part_size": len(containing),
                      "other_tens": sum(len(p) == 10 and p != containing for p in menus[cut])}
        previous = active
    first_tens = {rec["high"]: next(i for i, mark in trace.items() if i >= slot and mark["whole_part_size"] == 10)
                  for rec, slot in zip(checkpoints, high_slots, strict=True)}
    return trace, first_tens


def inspect(seed, rows, checkpoints, last, pilot=False):
    full_rows = rows
    if pilot:
        rows = rows[:slot_of(rows, checkpoints[0]["high"])]
    actual, receipts = legal(seed, rows)
    menus = list(map(Cut.of, actual))
    active = checkpoints[:1] if pilot else (*checkpoints, last)
    omissions, raw_counts = {}, {"actual": raw_payments(rows, None)}
    if not pilot:
        for source in checkpoints:
            label = source["high"]
            cuts, attempts = BASE.turn(seed, rows, (label,))
            assert len(cuts) == len(actual), attempts[-1]
            raw_counts[label] = raw_payments(rows, slot_of(rows, label))
            omissions[label] = cuts
    result = {"input_rows": {row.role: row.row for row in rows}, "raw_SAT_payment_counts": raw_counts,
              "all_actual_payments_pass_K1_K2_K3": all(r["whole_K1_K2_K3"] == [True, True, True] for r in receipts),
              "named_losses": {}}
    for target in active:
        label, watched = (target[key] for key in ("high", "watch"))
        slot = slot_of(rows, label)
        actual_answer = [literal_watch(state, watched) for state in actual[slot-1:slot+1]]
        assert actual_answer == raw_watch(rows, slot, watched) == ["written", "refused"]
        losses = lost_pairs(*menus[slot-1:slot+1])
        assert watched in losses
        answers = {}
        for source, cuts in omissions.items():
            e = slot_of(rows, source)
            if e >= slot:
                continue
            BASE.row_correspondence(actual[slot], cuts[slot], (rows[e-1],))
            before, after = (Cut.of(cut) for cut in cuts[slot-1:slot+1])
            answer = [literal_watch(cut.state, watched) for cut in (before, after)]
            raw = raw_watch(rows, slot, watched, e)
            assert answer == raw == ["written", "written"], (source, label, watched, answer)
            answers[source] = {"watch_before_after": answer,
                               "restored_actual_pairs": len(losses & before.offers & after.offers)}
        result["named_losses"][label] = {"slot": slot, "watch": watched, "actual_watch": actual_answer,
                                         "actual_losses": len(losses), "earlier_omissions": answers}
    if pilot:
        boundary = len(rows)
        active_d = checkpoints[1]["D"][4]
        size = len(next(p for p in menu_parts(menus[boundary]) if active_d in p))
        assert size == 14 and boundary == 16 and len(full_rows) == 26
        result["whole_continuing_part_at_first_high"] = size
        return result

    assert all(set(rows[slot_of(rows, rec["high"])-1].output) <= actual[-1].live for rec in checkpoints)
    final_loss = result["named_losses"][last["high"]]
    assert final_loss["actual_losses"] == 20
    assert len(final_loss["earlier_omissions"]) == len(checkpoints)
    assert all(test["restored_actual_pairs"] == 20 for test in final_loss["earlier_omissions"].values())
    part_menus = list(map(menu_parts, menus))
    trace, first = chosen_ancestry(rows, actual, part_menus, checkpoints, last)
    visit = slot_of(rows, "last first double")
    assert visit == 6+9*len(checkpoints)
    assert CHECK.prepared_ten(actual[visit], last["ten"]) == 432
    result["chosen_ancestry_trace"] = trace
    result["first_tens_by_cause"] = first
    result["prepared_visit_ten"] = (*last["ten"]["remainder"], *last["ten"]["first_double"])
    result["other_tens_by_cut"] = {i: record["other_tens"] for i, record in trace.items() if record["other_tens"]}
    result["h_receipts_untouched_at_final_cut"] = True
    return actual, result


def missing_prepaid_control(seed, rows, checkpoints):
    omitted = checkpoints[0]["prepaid"][0]
    cuts, attempts = BASE.turn(seed, rows, (omitted,))
    stopped = attempts[-1]
    e = slot_of(rows, omitted)
    failing = slot_of(rows, "I2")
    assert len(cuts) == failing and stopped["role"] == "I2" and stopped["status"] == "unavailable"
    before = MissingQuery([r for j, r in enumerate(rows[:failing-1], 1) if j != e])
    assert sorted(set(rows[failing-1].pair) - before.live) == stopped["unavailable_names"]
    return {"omitted": omitted, "omitted_slot": e, "first_blocked_slot": failing, "receipt": stopped}


def run(pilot):
    seed = R.POLICY.seed()
    if pilot:
        rows, checkpoints, last = plan(2)
        return inspect(seed, rows, checkpoints, last, pilot=True)
    report = {}
    for k in (2, 3):
        rows, checkpoints, last = plan(k)
        actual, data = inspect(seed, rows, checkpoints, last)
        delayed = delayed_order(rows, checkpoints)
        later, control = inspect(seed, delayed, checkpoints, last)
        visit = 6+9*k
        assert all(v == visit for v in data["first_tens_by_cause"].values())
        assert control["first_tens_by_cause"] == {c["high"]: slot_of(delayed, c["high"])+1 for c in checkpoints}
        assert len(actual) == 9+9*k
        by_paid_rows = {frozenset(r.role for r in delayed[:i]): i for i in range(len(later))}
        comparable = [(i, by_paid_rows[matching]) for i in range(len(actual))
                      if (matching := frozenset(r.role for r in rows[:i])) in by_paid_rows]
        assert all(CHECK.equal_allowed(actual[i], later[j]) for i, j in comparable)
        report[str(k)] = {"advanced": data, "delayed_order_control": control,
                          "whole_state_equal_at_matched_paid_sets": comparable,
                          "missing_prepaid_input_control": missing_prepaid_control(seed, rows, checkpoints)}
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.pilot), indent=2))
