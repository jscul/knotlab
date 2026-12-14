"""Reach the two-role returns from one advance-prepared twenty-four."""

import argparse
import json

from advance import BASE, R, Cut, fixture, legal, literal_watch, lost_pairs, pair, two_live
from mutual import view


def plan(n):
    previous, _, named = fixture()
    rows = list(previous[:named["ready"]])
    u, v, b, w = (named[key] for key in ("U", "V", "B", "F"))

    def pay(role, inputs):
        assert all(name is not None for name in inputs)
        birth = R.step(role, inputs, 9+6*len(rows))
        rows.append(birth)
        return birth.output

    p = pay("p", (u[0], b[0]))
    pay("retire advanced loss", w[:2])
    watches = {"p": pair(v[0], u[4])}
    ks = {-2: (None, None, *b[1:]), -1: u}
    for i in range(n+1):
        a = ks[i-2]
        ks[i] = pay(f"d{i}", a[2:4])
        pay(f"f{i}", (ks[i][0], ks[i-1][1]))
        watches[f"f{i}"] = pair(a[4], ks[i][5])
        if i == 1:
            pay("retire p", p[:2])
    return tuple(rows), watches, v


def inspect(seed, rows, watches, v):
    actual, receipts = legal(seed, rows)
    slots = {row.role: i for i, row in enumerate(rows, 1)}
    menus = [Cut.of(state) for state in actual]
    active = tuple(watches)
    outcomes = {}
    all_omits = {}

    def get(labels):
        if labels not in all_omits:
            all_omits[labels] = BASE.turn(seed, rows, labels)
        return all_omits[labels]

    def read_omission(labels, slot, lost, watch):
        states, attempted = get(labels)
        if len(states) <= slot:
            return {"blocked": attempted[-1], "last_legal_cut": len(states)-1}
        omitted_rows = {rows[slots[label]-1].row for label in labels}
        assert states[slot].roster == tuple(row for row in actual[slot].roster if row not in omitted_rows)
        return view(Cut.of(states[slot-1]), Cut.of(states[slot]), lost, watch)

    assert BASE.FAN.mixed_factor(actual[slots["p"]], (v,), 0) == 30
    expected = {"p": {"advanced loss"}, "f0": {"p"}}
    if "retire advanced loss" not in slots:
        expected["f0"].add("advanced loss")
    for label in active:
        slot, watch = slots[label], watches[label]
        lost = lost_pairs(menus[slot-1], menus[slot])
        assert watch in lost
        restored = {}
        for earlier in ("h", "G", "advanced loss", *active):
            if slots[earlier] < slot:
                restored[earlier] = read_omission((earlier,), slot, lost, watch)
        if label.startswith("f") and int(label[1:]) >= 1:
            i = int(label[1:])
            pair_omissions = ("p" if i == 1 else f"f{i-2}", f"f{i-1}")
            joined = " + ".join(pair_omissions)
            restored[joined] = read_omission(pair_omissions, slot, lost, watch)
            expected[label] = {*pair_omissions, joined}
        assert {source for source, answer in restored.items() if answer.get("restored_the_watch")} == expected[label]
        outcomes[label] = {"actual_watch": two_live.watch(actual, slot, watch, "refused"),
                           "actual_loss_count": len(lost), "omissions": restored}
    without_p, _ = get(("p",))
    initial_f = slots["f0"]
    before, after = (Cut.of(s) for s in without_p[initial_f-1:initial_f+1])
    shift = {"f0_lost_pairs_under_p_omission": sorted(lost_pairs(before, after)),
             "f0_usual_watch_before_after": [literal_watch(s.state, watches["f0"]) for s in (before, after)],
             "p_watch_at_f0_before_after": [literal_watch(s.state, watches["p"]) for s in (before, after)]}
    assert shift["f0_usual_watch_before_after"] == ["written", "written"]
    assert shift["p_watch_at_f0_before_after"] == ["written", "refused"]
    expiries = {r.role: {"slot": i, "row": r.row, "K1_K2_K3": receipts[i-1]["whole_K1_K2_K3"],
                        "old_pairs_lost": len(lost_pairs(menus[i-1], menus[i]))}
                for i, r in enumerate(rows, 1) if r.role.startswith("retire ")}
    for retired, receipt in expiries.items():
        source = retired.removeprefix("retire ")
        assert receipt["old_pairs_lost"] == 0 and receipt["K1_K2_K3"] == [True, True, True]
        omitted_cuts, omitted_attempts = get((source,))
        assert len(omitted_cuts) == receipt["slot"]
        assert omitted_attempts[-1]["role"] == retired and omitted_attempts[-1]["status"] == "unavailable"
    return {"order": [r.role for r in rows], "outcomes": outcomes,
            "f0_when_p_omitted": shift, "spent_receipts": expiries}


def run(pilot):
    seed = R.POLICY.seed()
    rows, watches, v = plan(1 if pilot else 6)
    active = inspect(seed, rows, watches, v)
    if pilot:
        return active
    control = tuple(r for r in rows if not r.role.startswith("retire "))
    return {"rows_by_payment": {r.role: r.row for r in rows}, "with_expiry": active,
            "expiry_births_held_out": inspect(seed, control, watches, v)}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pilot", action="store_true")
    args = p.parse_args()
    print(json.dumps(run(args.pilot), indent=2))
