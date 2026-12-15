"""Three-double source and two common legal erasers, all from the seed."""

import argparse
from itertools import product
import json

from cross import (Tape, build, conjunction, either, issue_groups, literal_parts, menu, mixed,
                   offers, parity, pay, prepayment_price, private_stock, rename, retire,
                   shared_source, side_names, trace)


def opening(spent):
    tape = Tape()
    first = tape.pay("seed_double", 1, 2)
    g, b1, b2 = [tape.pay("seed_cross", n, first[i]) for i, n in enumerate((3, 4, 5))]
    bank = tape.pay("bank_open", b1[0], b2[0])
    held, five = b1[1:], b2[1:]
    for i in range(3):
        five, bank = bank[1:], tape.pay(f"bank_roll_{i + 1}", five[0], bank[0])
    u, v, w = [tape.pay("three_doubles", g[i], g[i + 1]) for i in (0, 2, 4)]
    large_u, large_v = private_stock(tape, u, 2, "large_u"), private_stock(tape, v, 3, "large_v")
    p = tape.pay("W_double", *w[:2])
    q = tape.pay("W_open", w[2], p[0])
    j = tape.pay("W_cross1", p[1], q[0])
    l = tape.pay("W_cross2", p[2], q[1])
    third = {"ordinary": [p[3:], q[2:], j, l], "boundary": w[3:], "phase": 0}
    prefix = len(tape.rows)
    ordinary_triple = (12, 13, 14)
    source = tape.pay("private_source", p[3], held[0])
    if spent:
        retire(tape, source, bank, "full_source_turnover")
    return {"prefix_rows": tape.rows[:prefix], "later_rows": tape.rows[prefix + 1:], "prefix": prefix,
            "source_issue": source, "source": (p[3], held[0]), "rival": (ordinary_triple[0], held[0]),
            "source_watch": (p[4], held[3]), "target_watch": (large_u["ordinary"][0][1], held[3]),
            "target": (large_v["ordinary"][0][0], held[1]), "pair_P": p[4:], "pair_T": ordinary_triple[1:],
            "cross_eraser": (q[2], held[2]), "whole_P": p[3:], "whole_T": ordinary_triple,
            "U": large_u, "V": large_v, "W": third, "spent": spent,
            "next_name": tape.rows[-1].issue[-1] + 1}


def priced(d, state, pair, issue):
    after, status = pay(d, state, pair, issue)
    assert status == "paid", (pair, status)
    return after, {"pair": pair, "fresh": issue, "price": prepayment_price(d, state, pair)}


def section(d, state, panel, w_prepared):
    root, live = state
    parts = literal_parts(d, state)
    main = max(parts, key=len)
    names = set()
    gates = []
    factors = []
    for kind in (["U", "V", "W"] if w_prepared else ["U", "V"]):
        body = panel[kind]
        all_names = side_names(body)
        assert all_names <= live and all_names <= main
        names.update(all_names)
        odd = parity(d, all_names, 1 ^ body["phase"])
        gates.append(odd)
        factors.extend(mixed(d, group) for group in body["ordinary"])
        factors.append(either(d, mixed(d, body["boundary"]), odd))
    factors.append(d.negate(conjunction(d, gates)))
    bank = issue_groups(main - names)
    assert all(len(group) >= 3 for group in bank)
    factors.extend(mixed(d, group) for group in bank)
    for part in parts:
        if part == main:
            continue
        assert len(part) in (2, 6)
        factors.append(parity(d, part, int(len(part) == 2)))
        if len(part) == 6:
            factors.append(mixed(d, part))
    combined = conjunction(d, factors)
    phases = [q for q in (0, 1) if d.and_(combined, parity(d, main, q)) == d.negate(root)]
    assert len(phases) == 1
    viable = []
    for values in product((0, 1), repeat=len(gates)):
        qs = [gate if q else d.negate(gate) for q, gate in zip(values, gates, strict=True)]
        if conjunction(d, [d.negate(root), *qs]):
            viable.append("".join(map(str, values)))
    assert len(viable) == 2 ** len(gates) - 1
    return {"sizes": sorted(map(len, parts)), "effective_sums": viable, "parity": phases[0]}


def source(d, state, panel, rival):
    pair = panel["rival"] if rival else panel["source"]
    changed, prices = priced(d, state, pair, panel["source_issue"])
    watch = panel["source_watch"]
    values = [offers(d, stage, watch) for stage in (state, changed)]
    assert values == [True, rival]
    rows = [prices]
    for row in panel["later_rows"]:
        changed, quote = priced(d, changed, row.pair, row.issue)
        rows.append(quote)
    assert set(panel["source_issue"]).isdisjoint(changed[1]) == panel["spent"]
    return changed, rows, values


def target(d, state, panel, rival, fresh):
    after, price = priced(d, state, panel["target"], fresh)
    test = [offers(d, cut, panel["target_watch"]) for cut in (state, after)]
    assert test == [True, rival]
    parts = literal_parts(d, after)
    detached = side_names(panel["U"])
    if rival:
        assert detached not in parts
        main = max(literal_parts(d, state), key=len)
        assert (main - set(panel["target"]) | set(fresh)) in parts
    else:
        assert detached in parts
        pure = conjunction(d, [parity(d, detached, panel["U"]["phase"]),
                               *(mixed(d, g) for g in issue_groups(detached))])
        assert d.and_(pure, d.exists(d.negate(after[0]), detached)) == d.negate(after[0])
    return {"prices": price, "watch": test, "sizes": sorted(map(len, parts))}


def alias_pair(a, b):
    return dict(zip((*a, *b), (*b, *a), strict=True))


def linked(spent, pilot=False):
    panel = opening(spent)
    d, saved, ledger, error = trace(panel["prefix_rows"], {panel["prefix"]})
    assert error is None
    pre = saved[panel["prefix"]]
    inlet = section(d, pre, panel, True)
    actual, actual_prices, wa = source(d, pre, panel, False)
    rival, rival_prices, wb = source(d, pre, panel, True)
    a = section(d, actual, panel, False)
    b = section(d, rival, panel, True)
    swap = alias_pair(panel["whole_P"], panel["whole_T"])
    ma, mb = menu(d, actual), menu(d, rival)
    assert {frozenset(swap.get(n, n) for n in group) for group in ma["parts"]} == set(map(frozenset, mb["parts"]))
    assert [row["price"] for row in actual_prices] == [row["price"] for row in rival_prices]
    name = panel["next_name"]
    fresh = tuple(range(name, name + 6))
    data = {"seed_prices": ledger, "panel": {k: v for k, v in panel.items() if not k.endswith("_rows")},
            "inlet": inlet, "actual": {"source": wa, "before_target": a, "prices": actual_prices,
                                        "target": target(d, actual, panel, False, fresh)},
            "rival": {"source": wb, "before_target": b, "prices": rival_prices,
                       "target": target(d, rival, panel, True, fresh)}, "common_menu_count": ma["count"]}
    if pilot:
        return data

    old_pairs = {}
    for first in ("pair_P", "pair_T"):
        last = "pair_T" if first == "pair_P" else "pair_P"
        effects = []
        for rival_path, current in enumerate((actual, rival)):
            one, cost1 = priced(d, current, panel[first], fresh)
            two, cost2 = priced(d, one, panel[last], tuple(range(name + 6, name + 12)))
            parts = literal_parts(d, two)
            assert frozenset(fresh) in parts and frozenset(cost2["fresh"]) in parts
            effects.append(dict(rows=[cost1, cost2], weighted_price=cost1["price"] * cost2["price"],
                                later=target(d, two, panel, bool(rival_path), tuple(range(name + 12, name + 18)))))
        assert effects[0]["weighted_price"] == effects[1]["weighted_price"]
        old_pairs[first] = effects
    filler_a, ca = priced(d, actual, panel["cross_eraser"], fresh)
    filler_b, cb = priced(d, rival, panel["cross_eraser"], fresh)
    assert ca["price"] == cb["price"]
    assert rename(d, filler_a[0], swap) == filler_b[0] and {swap.get(n, n) for n in filler_a[1]} == filler_b[1]
    later = [target(d, cut, panel, False, tuple(range(name + 6, name + 12))) for cut in (filler_a, filler_b)]
    additional = {}
    if not spent:
        private_q = panel["cross_eraser"][0]
        p, b = panel["source"]
        for label, rival_pair, source_saved, target_saved in (
                ("another_W_payer", (private_q, b), True, False),
                ("both_payers_inside_W", (p, private_q), False, True)):
            state, quote = priced(d, pre, rival_pair, panel["source_issue"])
            answer = offers(d, state, panel["source_watch"])
            assert answer is source_saved
            additional[label] = {"source_payment": quote, "source_watch_after": answer,
                                 "target": target(d, state, panel, target_saved, fresh)}
    return dict(data, common_pair_orders=old_pairs, within_stock_variants=additional,
                eraser={"actual": ca, "changed": cb, "full_matching": swap, "later_actual_and_changed": later})


def raw_eraser():
    panel = build(2, 3, 3, spent=True)
    prefix = panel["prefix"]
    d, saved, _, failure = trace(panel["rows"][:prefix], {prefix})
    assert failure is None
    old = saved[prefix]
    actual, _, _ = shared_source(d, old, panel, "actual")
    changed, _, _ = shared_source(d, old, panel, "both")
    g, h = panel["units"]["g"]["raw"], panel["units"]["h"]["raw"]
    eraser = (g[0], h[0])
    start = panel["rows"][-1].issue[-1] + 1
    fresh = tuple(range(start, start + 6))
    post_a, ca = priced(d, actual, eraser, fresh)
    post_b, cb = priced(d, changed, eraser, fresh)
    swap = alias_pair(*panel["triggers"])
    swap.update({g[1]: h[1], h[1]: g[1]})
    assert ca["price"] == cb["price"]
    assert rename(d, post_a[0], swap) == post_b[0] and {swap.get(n, n) for n in post_a[1]} == post_b[1]
    results = []
    for current in (post_a, post_b):
        watch_pair = panel["watches"]["V/B"]
        later, price = priced(d, current, panel["targets"]["V/B"], tuple(range(start + 6, start + 12)))
        assert [offers(d, cut, watch_pair) for cut in (current, later)] == [True, False]
        results.append({"watch": watch_pair, "after": False, "payment": price,
                        "sizes": sorted(map(len, literal_parts(d, later)))})
    return {"eraser": ca, "whole_mapping": swap, "later_actual_and_changed": results}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot:
        result = {"linked_fresh": linked(False, pilot=True)}
    else:
        result = {"linked_fresh": linked(False), "linked_spent": linked(True), "two_raw_eraser": raw_eraser()}
    print(json.dumps(result, default=str, separators=(",", ":")))
