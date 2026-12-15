"""Seed controls for a later candidate issued by an ordinary payment."""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from math import prod
import json
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "AFTER-THREE-20261215-001/controls"))
from four import literal, retire
from partners import D_full, receipt_odds, trace
from prepare import opening, ordinary_stock


def prepare():
    tape, even = opening()
    stock, _ = ordinary_stock(tape, even, 12)
    c, d, a, b, f, first_l, second_l, helper, *pool = stock
    for i in range(3):
        pool.append(tape.pay("prepare_two_source_triples", a[i], b[i]))
    old_fives = []
    for i in range(3):
        old_fives.append(helper[1:])
        helper = tape.pay("prepare_f_triple", f[i], helper[0])
    pool.append(helper)
    extra = tape.pay("two_ordinary_fives", first_l[0], second_l[0])
    old_fives.extend((first_l[1:], second_l[1:]))
    return tape, c, d, (a[3:], b[3:], f[3:]), old_fives, [*pool, extra]


def make(l_size, old_d, u_on, y_role, y_use, l_index=0):
    tape, c, old_candidate, (a, b, f), fives, others = prepare()
    before_e = len(tape.rows)
    options = fives if l_size == 5 else (others if old_d else [old_candidate, *others])
    l = options[l_index]
    helpers = [group for group in others if group != l]
    assert len(helpers) >= 6
    block = dict(C=c, D=old_candidate, L=l)
    multiplicity = {}

    def on_role(tag, role, outsider):
        group = block[role]
        multiplicity[tag] = len(group)
        block[role] = group[1:]
        return tape.pay(tag, group[0], outsider)

    w_e = on_role("e", "C", a[0])
    e = len(tape.rows)
    w_u = on_role("u", u_on, l[0])
    block["L"] = l[1:]
    if not old_d:
        block["D"] = w_u
    w_g = on_role("g", "D", b[0])
    g = len(tape.rows)
    retire(tape, w_e, helpers[0], "e_issue")
    retire(tape, w_g, helpers[1], "g_issue")
    before_f = dict(block)
    w_f = on_role("f", y_role, f[0])
    fr = len(tape.rows)
    on_role("y", y_use, helpers[2][0])
    yr = len(tape.rows)
    retire(tape, w_f, helpers[3], "f_issue")
    assert len(block[y_role]) == 3
    on_role("t", y_role, helpers[4][0])
    tr = len(tape.rows)
    assert len(block[y_role]) == 2
    spare_watch = helpers[4][2]
    watch = block[y_role][0], spare_watch
    return {"rows": tape.rows, "before_e": before_e, "tested": {
                e: (a[1], watch[0] if y_role == "C" else spare_watch),
                g: (b[1], watch[0] if y_role == "D" else spare_watch), fr: (f[1], watch[0]), tr: watch},
            "ranks": (e, g, fr, yr, tr), "safe_pair": (helpers[2][2], helpers[4][3]),
            "selected_primary": e if y_role == "C" else g, "L": l, "L_options": options,
            "before_f": before_f, "after_t": block, "slot_counts": multiplicity}


def ending_D(final_check):
    sizes = final_check["part_sizes"]
    n = sum(sizes)
    main = dict(all_part_sizes=sizes, main_size=sum(final_check["ordinary_groups"]),
                D_main=receipt_odds(n, [range(s) for s in final_check["ordinary_groups"]]))
    return D_full(main, {28: 276})


def cases(l_size, old_d, pilot):
    for u_on in (("C", "D") if old_d else ("C",)):
        for y_role in ("C", "D"):
            y_uses = [role for role in ("C", "D", "L") if role != y_role] if y_role == u_on else [y_role]
            for y_use in y_uses:
                options = make(l_size, old_d, u_on, y_role, y_use)["L_options"]
                for l_index, group in enumerate(options):
                    yield u_on, y_role, y_use, l_index, group
                    if pilot:
                        return


def run(l_size, old_d, pilot=False):
    outcomes, stages, options = {}, {}, set()
    weights, complete_prices = Counter(), defaultdict(Fraction)
    expected_D, future_profiles = defaultdict(Fraction), defaultdict(set)
    stages_before_f = set()
    for u_on, y_role, y_use, l_index, group in cases(l_size, old_d, pilot):
        panel = make(l_size, old_d, u_on, y_role, y_use, l_index)
        assert panel["L"] == group
        actual = literal(panel)
        e, g, f, y, t = panel["ranks"]
        pre_f = actual["main_checks"][f - 1]
        after = actual["main_checks"][t]
        scopes = tuple(sorted(len(g) for label, g in panel["after_t"].items() if label != y_role))
        stages_before_f.add((tuple(pre_f["ordinary_groups"]), tuple(pre_f["part_sizes"]), pre_f["parity"]))
        stage = "early" if y_role == "C" else "late"
        key = stage + ":" + str(scopes)
        slots = panel["slot_counts"]
        row_prices = tuple(row["price"] for row in actual["prices"][panel["before_e"]:])
        stages.setdefault(u_on, row_prices)
        assert stages[u_on] == row_prices
        weights[key] += slots["f"] * slots["y"]
        # Named external actor and helper slots stay fixed in this numerator.
        chance = prod(row_prices) * l_size * prod(slots.values())
        complete_prices[key] += chance
        expected_D[stage] += chance * ending_D(after)
        future_profiles[stage].add((tuple(after["ordinary_groups"]), tuple(after["part_sizes"]), after["parity"]))
        options.add(group)
        representative = f"{u_on}:{y_role}:{y_use}"
        result_row = {"L": group, "actual": actual, "watches": panel["tested"], "counts": slots,
                      "block_before_f": panel["before_f"], "block_after_t": panel["after_t"], "P_D": ending_D(after)}
        if l_index == 0 and (l_size == 5 or y_use == "L"):
            result_row["rivals"] = [literal(panel, rank) for rank in (e, g, f)]
            result_row["literal_omissions"] = [trace(panel["rows"], set(), omit=rank)[-1] for rank in (e, g, f)]
            assert all(r["status"] == "missing" for r in result_row["literal_omissions"])
        outcomes.setdefault(representative, []).append(result_row)
    if pilot:
        return {"representatives_partial": outcomes}
    assert len(stages_before_f) == len(set(stages.values())) == 1
    subtotals = {stage: sum(v for k, v in complete_prices.items() if k.startswith(stage + ":")) for stage in ("early", "late")}
    conditional = {stage: expected_D[stage] / subtotals[stage] for stage in subtotals}
    if l_size == 6 or old_d:
        assert conditional["early"] == conditional["late"] and future_profiles["early"] == future_profiles["late"]
    else:
        assert conditional["early"] > conditional["late"] and future_profiles["late"] < future_profiles["early"]
    return {"role_weights_per_L_group": {key: Fraction(value, len(options)) for key, value in weights.items()},
            "L_groups": sorted(options), "full_price_given_fixed_outside_slots": dict(complete_prices),
            "qualifying_price_given_fixed_outside_slots": sum(subtotals.values()),
            "P_early_given_qualifying": subtotals["early"] / sum(subtotals.values()), "P_D_by_parent_age": conditional,
            "P_D_early_minus_late": conditional["early"] - conditional["late"], "representatives": outcomes}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    results = {"fresh_D_L5": run(5, False, args.pilot)}
    if not args.pilot:
        results["fresh_D_L6"] = run(6, False)
        results["older_D_L5"] = run(5, True)
    print(json.dumps(results, default=str, separators=(",", ":")))
