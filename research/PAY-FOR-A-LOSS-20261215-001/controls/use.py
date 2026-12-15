"""Literal seed controls for the source of a later loss, with exact prices."""

import argparse
from fractions import Fraction
from itertools import chain
import json
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "ONE-COMMON-LOSS-20261214-001/physical"))
from prepare import Payment, opening, ordinary_stock

sys.path.insert(0, str(RESEARCH / "FIRST-USE-20261215-001/audit"))
from paired import Diagram, SEED, compact, conjunction, literal_parts, parity, pay, prepayment_price

sys.path.insert(0, str(RESEARCH / "KEEP-THE-BLOCK-20261215-001/paired"))
from physical import raw


def modify(rows, choices):
    return [Payment(row.tag, choices.get(i, row.pair), row.issue) for i, row in enumerate(rows, 1)]


def retirement(tape, tag, issue, helpers):
    for index, (name, helper) in enumerate(zip(issue[:4], helpers), 1):
        tape.pay(f"{tag}_single_{index}", name, helper[0])
    tape.pay(f"{tag}_redeem", *issue[4:])


def separate_b_roles(short_c):
    tape, even = opening()
    stock, pairs = ordinary_stock(tape, even, 8)
    a, b, d, c, ar, br, dr, cr = stock
    helpers = []
    for first, second in ((a, ar), (d, dr)):
        for i in range(3):
            helpers.append(tape.pay("make_triples", first[i], second[i]))
    for i in range(2):
        helpers.append(tape.pay("make_b_fours", b[i], br[i]))
    a, ar, d, dr = (group[3:] for group in (a, ar, d, dr))
    b, br = b[2:], br[2:]
    spare = ()
    if short_c:
        spare = (helpers[-1][1:],)
        helpers[-1] = tape.pay("make_left_c_five", c[0], helpers[-1][0])
        c = c[1:]
    entrance = len(tape.rows)
    w = tape.pay("left_source", a[0], b[0])
    left = len(tape.rows)
    retirement(tape, "left", w, helpers[:4])
    w = tape.pay("right_source", ar[0], br[0])
    right = len(tape.rows)
    retirement(tape, "right", w, helpers[4:])
    tape.pay("final_use", b[1], br[1])
    lz, rz = (d[0], c[0]), (dr[0], cr[0])
    swapped = {}
    if not short_c:
        first_module = [a, b, d, c, *helpers[:4], *(row.issue for row in tape.rows[left - 1:right - 1])]
        second_module = [ar, br, dr, cr, *helpers[4:], *(row.issue for row in tape.rows[right - 1:-1])]
        for first, second in zip(first_module, second_module, strict=True):
            swapped.update(chain(zip(first, second, strict=True), zip(second, first, strict=True)))
    return {"rows": tape.rows, "entrance": entrance, "source_ranks": (left, right),
            "settings": {"XZ": {right: rz}, "ZX": {left: lz}, "ZZ": {left: lz, right: rz}, "XX": {}},
            "opening_groups": (a, b, d, c, ar, br, dr, cr, *helpers, *spare), "old_pairs": pairs,
            "target_watch": (b[2], br[2]), "source_watch": ((a[1], b[2]), (ar[1], br[2])), "swapped": swapped}


def exchanged_roles(retire_after_later=False):
    tape, even = opening()
    stock, pairs = ordinary_stock(tape, even, 8)
    a, ap, t, tp, b, c, d, spare = stock
    helpers = []
    for first, second in ((a, ap), (t, tp)):
        for i in range(3):
            helpers.append(tape.pay("make_triples", first[i], second[i]))
    for i in range(2):
        helpers.append(tape.pay("make_b_and_spare_four", b[i], spare[i]))
    spare_helper = tape.pay("make_c_and_d_five", c[0], d[0])
    a, ap, t, tp = (group[3:] for group in (a, ap, t, tp))
    b, spare, c, d = b[2:], spare[2:], c[1:], d[1:]
    entrance = len(tape.rows)
    first_issue = tape.pay("earlier_source", a[0], b[0])
    left = len(tape.rows)
    if not retire_after_later:
        retirement(tape, "earlier", first_issue, helpers[:4])
    second_issue = tape.pay("later_source", t[0], c[0])
    right = len(tape.rows)
    if retire_after_later:
        retirement(tape, "earlier", first_issue, helpers[:4])
    retirement(tape, "later", second_issue, helpers[4:])
    tape.pay("final_use", b[1], c[1])
    remap = {}
    for first, second in ((a, ap), (t, tp), (c, d)):
        remap.update(chain(zip(first, second), zip(second, first)))
    return {"rows": tape.rows, "entrance": entrance, "source_ranks": (left, right),
            "settings": {"earlier": {}, "later": {left: (ap[0], d[0]), right: (tp[0], b[0])}},
            "changed_parent": {"earlier": {left: (ap[0], d[0])}, "later": {right: (t[0], c[0])}},
            "changes_inactive": {"earlier": {right: (tp[0], c[0])}, "later": {left: (a[0], d[0])}},
            "opening_groups": (a, ap, t, tp, b, c, d, spare, *helpers, spare_helper), "old_pairs": pairs,
            "target_watch": (b[2], c[2]), "source_watch": ((a[1], b[2]), (tp[1], b[2])),
            "marker_free_rival_final": (b[1], spare[0]), "transported_final": (b[1], d[1]),
            "marker_swap": remap, "roles": dict(a=a, ap=ap, t=t, tp=tp, b=b, c=c, d=d, spare=spare),
            "earlier_preparation": {entrance - 1: (helpers[0][-1], d[-1])}}


def trace(rows, checkpoints, omit=None):
    d = Diagram()
    state = d.primitive(SEED), frozenset(SEED)
    saved, prices = {}, []
    for row in rows:
        rank = (row.issue[0] - 9) // 6 + 1
        if rank == omit:
            continue
        before = state
        state, status = pay(d, state, row.pair, row.issue)
        if status != "paid":
            return d, saved, prices, {"rank": rank, "status": status, "pair": row.pair}
        prices.append({"rank": rank, "tag": row.tag, "paid": row.pair, "fresh": row.issue,
                       "population": len(before[1]), "price": prepayment_price(d, before, row.pair)})
        if rank in checkpoints:
            saved[rank] = state
        if len(d.nodes) > 50000:
            d, copy = compact(d, {"current": state, **saved})
            state = copy.pop("current")
            saved = copy
    return d, saved, prices, None


def next_groups(panel, rows):
    groups = list(map(frozenset, panel["opening_groups"]))
    pairs = list(map(frozenset, panel["old_pairs"]))
    even = []
    for row in rows[panel["entrance"]:]:
        a, b = row.pair
        if frozenset((a, b)) in pairs:
            pairs.remove(frozenset((a, b)))
            even.append(frozenset(row.issue))
            continue
        old = [next(group for group in groups if payer in group) for payer in (a, b)]
        assert old[0] != old[1], row
        for group, payer in zip(old, (a, b)):
            groups.remove(group)
            remainder = group - {payer}
            (pairs if len(remainder) == 2 else groups).append(remainder)
        groups.append(frozenset(row.issue))
    return groups, pairs, even


def receipt_odds(n, groups):
    s = sum(map(len, groups))
    k = 3 * sum(len(group) == 3 for group in groups)
    terms = Fraction(k, 5) + Fraction(k * (k - 3), 2 * (s - 1))
    terms += Fraction(k * (s - k), s + 1) + Fraction((s - k) * (s - k - 1), 2 * (s + 3))
    return Fraction(60, n * (n + 4) * (s - 1)) * terms


def factor_check(diagram, saved, rank, roster):
    groups, pairs, sixes = roster
    local = set().union(*groups, *pairs, *sixes)
    core = set().union(*groups)
    state = saved[rank]
    initial_six = frozenset(range(39, 45))
    seed_exterior = diagram.exists(diagram.negate(saved[6][0]), initial_six)
    assert state[1] - local == saved[6][1] - initial_six
    outside = conjunction(diagram, [seed_exterior, *(parity(diagram, g, 1) for g in pairs),
                                    *(raw(diagram, g, [g], 0) for g in sixes)])
    totals = [p for p in (0, 1) if diagram.and_(outside, raw(diagram, core, groups, p)) == diagram.negate(state[0])]
    assert len(totals) == 1
    parts = literal_parts(diagram, state)
    assert {frozenset(core), *pairs, *sixes} <= set(parts)
    return {"all_part_sizes": sorted(map(len, parts)), "main_group_sizes": sorted(map(len, groups)),
            "main_parity": totals[0], "main_size": len(core), "new_detached_pairs": len(pairs),
            "new_detached_sixes": len(sixes), "D_main": receipt_odds(len(state[1]), groups)}


def run_route(panel, setting, changes=None, detailed=True, omit=None):
    rows = modify(panel["rows"], {**panel["settings"][setting], **(changes or {})})
    source = panel["source_ranks"]
    final = len(rows)
    checkpoints = {6, panel["entrance"], final, final - 1, *source, *(r - 1 for r in source)}
    d, saved, prices, failed = trace(rows, checkpoints, omit)
    if omit is not None:
        return failed
    assert failed is None, failed

    def watch(pair, r):
        root, live = saved[r]
        assert set(pair) <= live, (pair, r)
        return d.meet(root, pair)

    before, after = [watch(panel["target_watch"], r) for r in (final - 1, final)]
    assert before
    early = [[watch(pair, r) for r in (i - 1, i)] for pair, i in zip(panel["source_watch"], source)]
    result = {"source_watches_before_after": early, "target_watch_before_after": [before, after],
              "prices": prices if detailed else [p for p in prices if p["rank"] in (*source, final)]}
    for label, r in (("entrance", panel["entrance"]), ("before_f", final - 1), ("after_f", final)):
        result[label] = factor_check(d, saved, r, next_groups(panel, rows[:r]))
    return result


def exact_match(panel, row_choices_1, row_choices_2, mapping):
    left, right = [modify(panel["rows"], choices) for choices in (row_choices_1, row_choices_2)]

    def factors(rows):
        return [set(members) for members in next_groups(panel, rows)]

    matches = []
    for rank in (len(left) - 1, len(left)):
        parts_1, parts_2 = (factors(rows[:rank]) for rows in (left, right))
        matches.append(all({frozenset(mapping.get(a, a) for a in group) for group in first} == second
                           for first, second in zip(parts_1, parts_2)))
    return matches


def full_prices(route):
    return [row["price"] for row in route["prices"]]


def run_exchange(pilot=False, retire_after_later=False):
    panel = exchanged_roles(retire_after_later)
    final = len(panel["rows"])
    early = run_route(panel, "earlier")
    late = run_route(panel, "later")
    assert full_prices(early) == full_prices(late)
    assert early["target_watch_before_after"] == late["target_watch_before_after"] == [True, False]
    l_choices, r_choices = list(panel["settings"].values())
    swap = panel["marker_swap"]
    actual_match = exact_match(panel, l_choices, r_choices, swap)
    assert actual_match == [True, False]
    assert early["before_f"]["main_parity"] == late["before_f"]["main_parity"]
    assert early["after_f"]["all_part_sizes"] == late["after_f"]["all_part_sizes"]
    assert early["after_f"]["D_main"] != late["after_f"]["D_main"]

    comparisons = {"earlier": early, "later": late, "matched_relations_at_before_after_f": actual_match,
                   "roles": panel["roles"], "watch": panel["target_watch"], "source_watches": panel["source_watch"],
                   "renaming": swap, "D_difference_after_actual_f": early["after_f"]["D_main"] - late["after_f"]["D_main"]}
    if pilot:
        return comparisons

    for label in ("changed_parent", "changes_inactive"):
        variants = {setting: run_route(panel, setting, changes, detailed=False) for setting, changes in panel[label].items()}
        for index, (setting, variant) in enumerate(variants.items()):
            assert variant["target_watch_before_after"][1] == (label == "changed_parent")
            if label == "changed_parent":
                assert comparisons[setting]["source_watches_before_after"][index] == [True, False]
                assert variant["source_watches_before_after"][index] == [True, True]
        comparisons[label] = variants
    assert modify(panel["rows"], {**l_choices, **panel["changed_parent"]["earlier"]}) == modify(
        panel["rows"], {**r_choices, **panel["changed_parent"]["later"]})

    still_loses = {}
    for setting in panel["settings"]:
        alternative = run_route(panel, setting, {final: panel["marker_free_rival_final"]}, detailed=False)
        assert alternative["target_watch_before_after"] == [True, False]
        assert alternative["prices"][-1]["price"] == comparisons[setting]["prices"][-1]["price"]
        still_loses[setting] = alternative
    comparisons["marker_free_rival_final"] = still_loses
    f_rival = {final: panel["marker_free_rival_final"]}
    assert exact_match(panel, {**l_choices, **f_rival}, {**r_choices, **f_rival}, swap) == [True, True]
    assert still_loses["earlier"]["after_f"] == still_loses["later"]["after_f"]

    transport = {final: panel["transported_final"]}
    transported = run_route(panel, "later", transport, detailed=False)
    assert exact_match(panel, l_choices, {**r_choices, **transport}, swap) == [True, True]
    assert early["after_f"] == transported["after_f"]
    assert early["prices"][-1]["price"] == transported["prices"][-1]["price"]
    comparisons["transported_f_on_later"] = transported
    other_transport = run_route(panel, "earlier", transport, detailed=False)
    assert exact_match(panel, {**l_choices, **transport}, r_choices, swap) == [True, True]
    assert late["after_f"] == other_transport["after_f"]
    assert late["prices"][-1]["price"] == other_transport["prices"][-1]["price"]
    assert transported["target_watch_before_after"] == other_transport["target_watch_before_after"] == [True, False]
    comparisons["transported_f_on_earlier"] = other_transport
    comparisons["literal_source_omission"] = {setting: run_route(panel, setting, omit=r)
                                                for setting, r in zip(panel["settings"], panel["source_ranks"])}
    assert all(failed["status"] == "missing" for failed in comparisons["literal_source_omission"].values())

    prep = panel["earlier_preparation"]
    prep_rank = next(iter(prep))
    changed_rows = modify(panel["rows"], prep)
    d, saved, prices, failed = trace(changed_rows, {prep_rank - 1, prep_rank, final - 1, final})
    assert failed is None
    assert all(d.meet(saved[r][0], panel["target_watch"]) for r in (final - 1, final))
    d, actual, _, failed = trace(panel["rows"][:prep_rank], {prep_rank - 1, prep_rank})
    assert failed is None
    part_before = next(part for part in literal_parts(d, actual[prep_rank - 1]) if panel["target_watch"][0] in part)
    part_after = next(part for part in literal_parts(d, actual[prep_rank]) if panel["target_watch"][0] in part)
    assert part_before - set(panel["rows"][prep_rank - 1].pair) == part_after - set(panel["rows"][prep_rank - 1].issue)
    comparisons["loss_free_preparation_bypass"] = {"change": prep, "price": prices[prep_rank - 1]["price"],
                                                  "watch_preserved": True}
    return comparisons


def run_separate(short_c):
    panel = separate_b_roles(short_c)
    result = {setting: run_route(panel, setting) for setting in panel["settings"]}
    for setting, state in result.items():
        assert full_prices(result["XZ"]) == full_prices(state)
        assert state["target_watch_before_after"] == [True, setting == "ZZ"]
        for index, answer in enumerate(state["source_watches_before_after"]):
            assert answer == [True, setting[index] == "Z"]
    for stage in ("before_f", "after_f"):
        first, second = result["XZ"][stage], result["ZX"][stage]
        assert first["all_part_sizes"] == second["all_part_sizes"]
        assert first["main_parity"] == second["main_parity"]
        assert (first["main_group_sizes"] == second["main_group_sizes"]) == (not short_c)
    if not short_c:
        assert exact_match(panel, *[panel["settings"][side] for side in ("XZ", "ZX")], panel["swapped"]) == [True, True]
    return {"target_watch": panel["target_watch"], "source_watches": panel["source_watch"], "settings": result}


def another_use():
    panel = exchanged_roles(retire_after_later=True)
    rows = panel["rows"]
    f = len(rows)
    fresh = tuple(range(rows[-1].issue[-1] + 1, rows[-1].issue[-1] + 7))
    roles = panel["roles"]
    h_pair = (rows[-1].issue[0], roles["c"][3])
    rows = [*rows, Payment("use_one_f_issue_slot", h_pair, fresh)]
    h = len(rows)
    h_watch = (roles["c"][2], roles["spare"][-1])
    f_watch = panel["target_watch"]
    g = panel["source_ranks"][1]
    g_watch = (roles["t"][1], roles["c"][2])
    b_payer, c_payer = rows[f - 1].pair
    spare = roles["spare"][0]
    other_spare = rows[panel["entrance"] - 1].issue[0]

    def outcome(setting, changes=None):
        tape = modify(rows, {**panel["settings"][setting], **(changes or {})})
        d, saved, prices, failed = trace(tape, {f - 1, f, h, g - 1, g})
        assert failed is None, failed

        def results(pair, ranks):
            assert all(set(pair) <= saved[r][1] for r in ranks)
            return [d.meet(saved[r][0], pair) for r in ranks]

        return {"f_watch_before_after": results(f_watch, [f - 1, f]),
                "h_watch_before_after": results(h_watch, [h - 1, h]),
                "earlier_c_source_watch": results(g_watch, [g - 1, g]),
                "tested_draws": [p for p in prices if p["rank"] in (f, h)]}

    alternatives = {"actual": {}, "change_both_f_payers": {f: (spare, other_spare)},
                    "change_only_f_b_payer": {f: (spare, c_payer)},
                    "change_only_f_c_payer": {f: (b_payer, spare)}}
    answers = {label: {setting: outcome(setting, changes) for setting in panel["settings"]}
               for label, changes in alternatives.items()}
    answers["change_the_b_parent"] = {setting: outcome(setting, changes)
                                       for setting, changes in panel["changed_parent"].items()}
    answers["shortcut_from_the_c_parent"] = outcome("earlier", {g: (roles["tp"][0], roles["d"][0])})
    assert answers["actual"]["earlier"]["earlier_c_source_watch"] == [True, False]
    assert answers["shortcut_from_the_c_parent"]["earlier_c_source_watch"] == [True, True]
    for label, (f_early, h_early, f_late, h_late) in {
        "actual": (False, False, False, True),
        "change_both_f_payers": (True, True, True, True),
        "change_only_f_b_payer": (True, False, True, True),
        "change_only_f_c_payer": (False, True, False, True),
        "change_the_b_parent": (True, False, True, False),
    }.items():
        for setting, f_answer, h_answer in (("earlier", f_early, h_early), ("later", f_late, h_late)):
            value = answers[label][setting]
            assert value["f_watch_before_after"] == [True, f_answer]
            assert value["h_watch_before_after"] == [True, h_answer]
    shortcut = answers["shortcut_from_the_c_parent"]
    assert shortcut["f_watch_before_after"] == [True, False]
    assert shortcut["h_watch_before_after"] == [True, True]
    _, _, _, failure = trace(rows, set(), omit=f)
    assert failure == {"rank": h, "status": "missing", "pair": h_pair}
    return {"f_watch": f_watch, "h_watch": h_watch, "h_pair": h_pair, "old_c_watch": g_watch,
            "answers": answers, "literal_f_omission": failure}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    results = {"fixed_b_exchange": run_exchange(args.pilot)}
    if not args.pilot:
        results["both_primaries_first"] = run_exchange(retire_after_later=True)
        results["two_b_groups_symmetric"] = run_separate(False)
        results["two_b_groups_heterogeneous"] = run_separate(True)
        results["f_and_one_later_use"] = another_use()
    print(json.dumps(results, default=str, separators=(",", ":")))
