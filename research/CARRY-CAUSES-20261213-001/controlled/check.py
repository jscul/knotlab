"""Test whether two comparisons continue in different daughters of one loss."""

import argparse
import json
from importlib.util import module_from_spec, spec_from_file_location
from itertools import count, product
from pathlib import Path


SOURCE = Path(__file__).resolve().parents[2] / "SMALL-RETURNS-20261213-001/replay/check.py"
SPEC = spec_from_file_location("small_return_reference", SOURCE)
CHECK = module_from_spec(SPEC)
SPEC.loader.exec_module(CHECK)
BASE, R, READER, Cut = CHECK.BASE, CHECK.R, CHECK.READER, CHECK.Cut
MissingQuery = CHECK.MissingQuery
legal, literal_watch, lost_pairs, pair = CHECK.legal, CHECK.literal_watch, CHECK.lost_pairs, CHECK.pair


def plan():
    rows, names = [], count(9, 6)

    def pay(role, inputs):
        write = R.step(role, inputs, next(names))
        rows.append(write)
        return write.output

    for j, inputs in enumerate(BASE.SHORT_OPEN, 1):
        root = pay(f"opening {j}", inputs)
    b = pay("high B", root[:2])
    q = pay("high D", root[2:4])
    side = pay("high side C", root[4:])
    i = pay("high I", b[:2])
    s = pay("high S", b[2:4])
    t = pay("high T", i[:2])
    w = pay("high W", (b[4], i[2]))
    pay("high J", (t[0], w[0]))

    a = pay("first double inside D", q[:2])
    outer = pay("cross inside D", (q[2], a[0]))
    odd_receipt = pay("shorten four supplier", outer[:2])
    u = pay("odd first double", odd_receipt[:2])
    v = pay("odd second double", odd_receipt[2:4])
    pay("odd cross", (u[0], v[0]))
    pay("require odd entrance", (odd_receipt[4], u[1]))

    r, c, five = q[3:], outer[2:], a[1:]
    h = pay("h", (s[0], i[3]))
    f = pay("f", (r[0], c[0]))
    r_six = pay("redeem R pair", r[1:])
    c_six = pay("double C triple", c[1:3])
    watches = {"h": pair(side[0], r[1]), "f": pair(r[1], c[1])}
    fresh = {}
    for label, group in (("g_R", r_six), ("g_C", c_six)):
        u = pay(f"{label} first double", group[:2])
        v = pay(f"{label} second double", group[2:4])
        out = pay(label, (u[0], v[0]))
        watches[label] = pair(group[4], u[1])
        fresh[label] = pair(out[0], u[1])
    return tuple(rows), {"R": r, "C": c, "five": five, "h": h, "f": f, "R_six": r_six, "C_six": c_six,
                         "watches": watches, "fresh": fresh}


def compare_pair(rows, cut, watch, cuts, removed=()):
    assert cut <= len(rows) and cut < len(cuts), (cut, watch, removed)
    visible_rows = [row for row in rows[:cut] if row.role not in removed]
    assert cuts[cut].roster == (tuple(range(1, 9)), *(row.row for row in visible_rows))
    physical = [literal_watch(state, watch) for state in cuts[cut-1:cut+1]]
    raw = [MissingQuery(roster).offered(watch) for roster in (visible_rows[:-1], visible_rows)]
    assert physical == ["written" if allowed else "refused" for allowed in raw]
    return physical


def raw_check(rows, removed):
    retained = []
    for write in rows:
        if write.role not in removed:
            query = MissingQuery(retained)
            assert set(write.pair) <= query.live and query.offered(write.pair), (removed, write)
            retained.append(write)
    return len(retained)


def parity_sectors(state, groups):
    d, root = R.missing_diagram(state)
    jointly = [bits for bits in product((0, 1), repeat=len(groups))
               if d.all((root, *(d.parity(g, p) for g, p in zip(groups, bits, strict=True))))]
    # In each supported bit section the entire mixed word set shares one exterior.
    for group in groups:
        for parity in (0, 1):
            sector = d.both(root, d.parity(group, parity))
            if not sector:
                continue
            local, missing = R.FIRST.project(d, sector, group)
            outside, complement = R.FIRST.project(d, sector, state.live - set(group))
            assert missing == local.both(local.weight(group, (1, 2, 3, 4, 5)), local.parity(group, parity))
            assert sector == d.both(local.copy_to(missing, d), outside.copy_to(complement, d))
    return jointly


def inspect(seed, rows, information, pilot=False):
    slots = {row.role: j for j, row in enumerate(rows, 1)}
    if pilot:
        rows = rows[:slots["f"]]
    actual, receipts = legal(seed, rows)
    omits = (("h",),) if pilot else (("h",), ("f",), ("h", "f"))
    others = {}
    for labels in omits:
        cuts, attempted = BASE.turn(seed, rows, labels)
        assert len(cuts) == len(actual), (labels, attempted[-1])
        others[labels] = cuts
    raw_counts = {"actual": raw_check(rows, ())}
    raw_counts.update({" + ".join(labels): raw_check(rows, labels) for labels in omits})
    menus = list(map(Cut.of, actual))
    h, f = slots["h"], slots["f"]
    r, c, five = (information[key] for key in ("R", "C", "five"))
    entire_twelve = frozenset(r + c + five)
    assert entire_twelve in map(frozenset, READER.components(actual[h].live, menus[h].offers))
    assert BASE.FAN.mixed_factor(actual[h], (r, c, five), 0) == 1260
    assert BASE.FAN.mixed_factor(actual[f], (r[1:],), 1) == 2

    expected_restorations = {"h": set(), "f": {("h",)}, "g_R": {("h",), ("h", "f")},
                             "g_C": {("f",), ("h", "f")}}
    report = {"rows": {row.role: row.row for row in rows}, "raw_SAT_checks": raw_counts,
              "all_actual_births_pass_K1_K2_K3": all(x["whole_K1_K2_K3"] == [True, True, True] for x in receipts),
              "released_twelve": (r, c, five), "initial_pair_released_by_f": r[1:], "losses": {}}
    for label, watch in information["watches"].items():
        slot = slots[label]
        if slot >= len(actual):
            continue
        real = compare_pair(rows, slot, watch, actual)
        assert real == ["written", "refused"], (label, real)
        old_losses = lost_pairs(*menus[slot-1:slot+1])
        assert watch in old_losses
        tests = {}
        for labels, cuts in others.items():
            if any(slots[key] >= slot for key in labels):
                continue
            answer = compare_pair(rows, slot, watch, cuts, labels)
            unchanged = labels in expected_restorations[label]
            assert answer == ["written", "written" if unchanged else "refused"], (label, labels, answer)
            before, after = (Cut.of(state) for state in cuts[slot-1:slot+1])
            restored = old_losses & before.offers & after.offers
            tests[" + ".join(labels)] = {"watch_before_after": answer, "restore_count": len(restored)}
        report["losses"][label] = {"slot": slot, "watch": watch, "actual": real,
                                   "actual_loss_count": len(old_losses), "omissions": tests}
    if pilot:
        return actual, report

    groups = information["R_six"], information["C_six"]
    entrance = slots["double C triple"]
    assert all(BASE.FAN.mixed_factor(actual[entrance], (group,), 0) == 30 for group in groups)
    expected = {(): [(0, 0)], ("h",): [(0, 0), (1, 0)], ("f",): [(0, 0), (0, 1)]}
    report["six_names"] = groups
    report["daughter_entrance_parities"] = {}
    for labels, cuts in (((), actual), *others.items()):
        check = parity_sectors(cuts[entrance], groups)
        if labels in expected:
            assert check == expected[labels], (labels, check)
        report["daughter_entrance_parities"][" + ".join(labels) or "actual"] = check
    report["both_watches_at_end"] = {" + ".join(labels) or "actual":
                                     {name: literal_watch(cuts[-1], information["watches"][name]) for name in ("g_R", "g_C")}
                                     for labels, cuts in (((), actual), *others.items())}
    assert set(information["h"] + information["f"]) <= actual[-1].live
    assert all(literal_watch(actual[-1], trial) == "written" for trial in information["fresh"].values())
    report["unused_h_and_f_receipt_names"] = (information["h"], information["f"])
    report["fresh_controls_offered_at_end"] = information["fresh"]
    report["old_losses_at_preparation_payments"] = {label: len(lost_pairs(*menus[slots[label]-1:slots[label]+1]))
                                                   for label in ("redeem R pair", "double C triple")}
    return actual, report


def run(pilot):
    rows, names = plan()
    seed = R.POLICY.seed()
    actual, first = inspect(seed, rows, names, pilot)
    if pilot:
        return first
    # Both entry payments are retained. Swap the three tests paid inside each six.
    switched = rows[:-6] + rows[-3:] + rows[-6:-3]
    alternate, second = inspect(seed, switched, names)
    assert CHECK.equal_allowed(actual[-1], alternate[-1])
    return {"R_then_C": first, "C_then_R": second, "same_whole_final_relation_on_original_names": True}


if __name__ == "__main__":
    options = argparse.ArgumentParser(description=__doc__)
    options.add_argument("--pilot", action="store_true")
    print(json.dumps(run(options.parse_args().pilot), indent=2))
