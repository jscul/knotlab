"""Comparable three-stock seed controls for the CHANGE-THE-LOSS study."""

import argparse
from fractions import Fraction
from itertools import combinations, product
import json
from math import comb, prod
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "AFTER-THE-DOUBLE-20261215-001/controls"))
from cross import (compact, conjunction, either, issue_groups, literal_parts, menu, mixed,
                   offers, parity, pay, prepayment_price, private_stock, rename, retire, side_names, trace)
from linked import alias_pair, priced
from compose import opening


def prepare(spent):
    tape, ready = opening()
    r = tape.pay("family_double", *ready[:2])
    a = tape.pay("family_first_cross", ready[2], r[0])
    b = tape.pay("family_second_cross", ready[3], r[1])
    ordinary_cut = len(tape.rows)
    g, first_b, second_b = [tape.pay("make_two_triples", a[i], b[i]) for i in range(3)]
    bank_six = tape.pay("open_bank", first_b[0], second_b[0])
    held, five = first_b[1:], second_b[1:]
    bank_groups = [held]
    for i in range(2):
        bank_groups.append(five[1:])
        five, bank_six = bank_six[1:], tape.pay(f"roll_bank_{i + 1}", five[0], bank_six[0])
    bank_groups.extend((five, bank_six))

    u, v, w = [tape.pay("source_three_doubles", *g[i:i + 2]) for i in (0, 2, 4)]
    eu = private_stock(tape, u, 3, "enlarge_U")
    ev = private_stock(tape, v, 3, "enlarge_V")
    p = tape.pay("W_double", *w[:2])
    q = tape.pay("W_open", w[2], p[0])
    j = tape.pay("W_cross1", p[1], q[0])
    l = tape.pay("W_cross2", p[2], q[1])
    ew = {"ordinary": [p[3:], q[2:], j, l], "boundary": w[3:], "phase": 0}
    entry = len(tape.rows)
    t = a[3:]
    source = (p[3], r[2])
    alternate = (t[0], r[2])
    issue = tape.pay("marked_source", *source)
    if spent:
        retire(tape, issue, bank_six, "spend_source")

    first_u, first_v = eu["ordinary"][0], ev["ordinary"][0]
    bank_watch = held[1]
    return {"seed_rows": tape.rows[:entry], "through_source": tape.rows[entry:], "family_seed": ready,
            "ordinary_rank": ordinary_cut, "initial_family_four_and_sixes": (r[2:], a, b),
            "initial_family_pair": ready[4:], "spare": b[3:], "entry": entry,
            "source": source, "alternate": alternate, "source_watch": (p[4], bank_watch),
            "P": p[3:], "T": t, "issue": issue, "stock": {"U": eu, "V": ev, "W": ew},
            "B": bank_groups, "marks": {"U": (first_u[1], bank_watch), "V": (first_v[1], bank_watch)},
            "payers": {"U": first_u[0], "V": first_v[0], "B": held[0]},
            "later_payers": {"U": first_u[2], "V": first_v[2], "B": held[2]},
            "wait": (bank_groups[1][2], bank_groups[2][2]), "eraser": (q[2], held[3]),
            "P_pair": p[4:], "T_pair": t[1:], "spent": spent,
            "next_fresh": tape.rows[-1].issue[-1] + 1}


def factor(d, state, names, formula):
    missing = d.negate(state[0])
    opposite = d.exists(missing, set(names))
    assert d.and_(formula, opposite) == missing


def checked_family(d, saved, setup):
    ready = setup["family_seed"]
    ready_state = saved[6]
    assert frozenset(ready) in literal_parts(d, ready_state)
    factor(d, ready_state, ready, conjunction(d, (mixed(d, ready), parity(d, ready, 0))))
    witness = saved[setup["ordinary_rank"]]
    groups = setup["initial_family_four_and_sixes"]
    region = frozenset(n for g in groups for n in g)
    pair = frozenset(setup["initial_family_pair"])
    parts = literal_parts(d, witness)
    assert region in parts and pair in parts
    formula = conjunction(d, [*(mixed(d, g) for g in groups), parity(d, region, 0)])
    factor(d, witness, region, formula)
    factor(d, witness, pair, parity(d, pair, 1))
    return {"ready_names": ready, "ready_parts": sorted(map(len, literal_parts(d, ready_state))),
            "ordinary_after_three": sorted(map(len, parts)), "ordinary_four_and_sixes": groups,
            "ordinary_names": sorted(region), "released_pair": sorted(pair)}


def inlet(d, state, setup, seed_exterior, guard_w):
    missing = d.negate(state[0])
    parts = literal_parts(d, state)
    main = max(parts, key=len)
    gates = []
    factors = [seed_exterior]
    occupied = set()
    for k in (("U", "V", "W") if guard_w else ("U", "V")):
        block = setup["stock"][k]
        places = side_names(block)
        assert places <= main
        occupied.update(places)
        odd = parity(d, places, 1 ^ block["phase"])
        gates.append(odd)
        factors.extend(mixed(d, group) for group in block["ordinary"])
        factors.append(either(d, mixed(d, block["boundary"]), odd))
    factors.append(d.negate(conjunction(d, gates)))
    bank = issue_groups(main - occupied)
    assert min(map(len, bank)) >= 3
    factors.extend(mixed(d, g) for g in bank)
    for part in parts:
        if part == main or len(part) == 24:
            continue
        assert len(part) in (2, 6)
        factors.append(parity(d, part, int(len(part) == 2)))
        if len(part) == 6:
            factors.append(mixed(d, part))
    joint = conjunction(d, factors)
    phases = [p for p in (0, 1) if d.and_(joint, parity(d, main, p)) == missing]
    assert len(phases) == 1
    possible = []
    for bits in product((0, 1), repeat=len(gates)):
        if conjunction(d, [missing, *(q if b else d.negate(q) for q, b in zip(gates, bits, strict=True))]):
            possible.append("".join(map(str, bits)))
    assert len(possible) == 2 ** len(gates) - 1
    return {"part_sizes": sorted(map(len, parts)), "effective_patterns": possible, "total": phases[0]}


def source(d, old, setup, rival):
    pair = setup["alternate"] if rival else setup["source"]
    state, cost = priced(d, old, pair, setup["issue"])
    watch = [offers(d, point, setup["source_watch"]) for point in (old, state)]
    assert watch == [True, rival]
    records = [cost]
    for row in setup["through_source"][1:]:
        state, cost = priced(d, state, row.pair, row.issue)
        records.append(cost)
    assert set(setup["issue"]).isdisjoint(state[1]) == setup["spent"]
    return state, {"source_watch": watch, "prices": records, "word_price": prod(x["price"] for x in records)}


def cross_result(d, state, setup, cross, pair, start, *, rival):
    fresh = tuple(range(start, start + 6))
    after, cost = priced(d, state, pair, fresh)
    part_list = literal_parts(d, after)
    old_core = max(literal_parts(d, state), key=len)
    revised = (old_core - set(pair)) | set(fresh)
    u, v = (side_names(setup["stock"][name]) for name in ("U", "V"))
    phase_u, phase_v = (setup["stock"][name]["phase"] for name in ("U", "V"))
    expected, phase = {"U/B": (v, phase_v), "V/B": (u, phase_u),
                       "U/V": ((u | v | set(fresh)) - set(pair), phase_u ^ phase_v)}[cross]
    if rival:
        assert revised in part_list
    else:
        assert expected in part_list and revised - expected in part_list
        factor(d, after, expected, conjunction(d, [parity(d, expected, phase),
                                                    *(mixed(d, group) for group in issue_groups(expected))]))
    readings = {name: [offers(d, s, watch) for s in (state, after)] for name, watch in setup["marks"].items()}
    for label, watch in setup["marks"].items():
        if set(pair).isdisjoint(watch):
            affected = label == "V" if cross == "U/B" else label == "U" or cross == "U/V"
            assert readings[label] == [True, rival or not affected]
        else:
            assert readings[label] == [True, "missing"]
    return after, {"paid": cost, "sizes": sorted(map(len, part_list)), "watches": readings,
                   "detached_stock": None if rival else (len(expected), phase)}


def later_clearance(d, state, setup, cross, start):
    axis = "V" if cross == "U/B" else "U"
    pair = setup["later_payers"][axis], setup["later_payers"]["B"]
    fresh = tuple(range(start, start + 6))
    after, result = pay(d, state, pair, fresh)
    if result != "paid":
        return {"pair": pair, "status": result}
    old_private = side_names(setup["stock"]["W"])
    assert old_private in literal_parts(d, after)
    simple = conjunction(d, [parity(d, old_private, 0), *(mixed(d, g) for g in issue_groups(old_private))])
    factor(d, after, old_private, simple)
    return {"pair": pair, "status": result, "price": prepayment_price(d, state, pair),
            "private_now_detached": len(old_private)}


def ordinary_marks(setup, state):
    groups = {label: setup["stock"][label]["ordinary"] for label in ("U", "V")}
    groups["B"] = setup["B"]
    return {label: issue_groups({n for group in blocks for n in group} & state[1]) for label, blocks in groups.items()}


def first_classes(d, states, setup, *, census):
    marks = [ordinary_marks(setup, s) for s in states]
    assert marks[0] == marks[1]
    groups = marks[0]
    part = max(literal_parts(d, states[0]), key=len)
    size = len(part)
    assert all(set(group) <= part for stocks in groups.values() for group in stocks)
    unit_price = Fraction(2, len(states[0][1]) * (size - 1))
    totals = {k: sum(map(len, g)) for k, g in groups.items()}
    if setup["spent"]:
        assert totals == {"U": 23, "V": 23, "B": 23}
    summary = {}
    name = setup["next_fresh"]
    for a, b in (("U", "B"), ("V", "B"), ("U", "V")):
        label = f"{a}/{b}"
        pair = setup["payers"][a], setup["payers"][b]
        details = []
        for rival, state in enumerate(states):
            worker, cp = compact(d, {"before": state})
            after, outcome = cross_result(worker, cp["before"], setup, label, pair, name, rival=bool(rival))
            assert outcome["paid"]["price"] == unit_price
            next_arm = later_clearance(worker, after, setup, label, name + 6)
            assert next_arm["status"] == ("paid" if rival else "refused")
            details.append(dict(outcome, next_arm=next_arm))
        counts = totals[a] * totals[b]
        fixed = setup["marks"]["U"]
        fixed_count = (totals[a] - sum(n in fixed for g in groups[a] for n in g)) * (
            totals[b] - sum(n in fixed for g in groups[b] for n in g))
        summary[label] = {"pair_count": counts, "full_next_probability": counts * unit_price,
                          "fixed_U_watch_survives_paid_pair_count": fixed_count,
                          "fixed_U_watch_lost_only_actual_pair_count": fixed_count if label != "U/B" else 0,
                          "named_check": details}
        if census:
            roles = []
            protected = set(setup["marks"]["U"]) | set(setup["marks"]["V"])
            for g, h in product(groups[a], groups[b]):
                pair = next(n for n in g if n not in protected), next(n for n in h if n not in protected)
                results = []
                for rival, state in enumerate(states):
                    worker, cp = compact(d, {"before": state})
                    _, outcome = cross_result(worker, cp["before"], setup, label, pair, name, rival=bool(rival))
                    assert outcome["paid"]["price"] == unit_price
                    results.append(outcome["sizes"])
                roles.append({"pair": pair, "multiplicity": len(g) * len(h), "sizes_both": results})
            assert sum(entry["multiplicity"] for entry in roles) == counts
            summary[label]["literal_role_representatives"] = roles
    return {"marked_population": totals, "current_main_size": size, "full_population": len(states[0][1]),
            "price_per_marked_pair": unit_price, "cross_classes": summary,
            "full_mass_other_draws": 1 - sum(x["full_next_probability"] for x in summary.values())}


def forecast(d, state, early_stop=None):
    """Exactly price the next size-square and the two-payment event."""
    n = len(state[1])
    new = tuple(range(max(state[1]) + 1, max(state[1]) + 7))
    partitions = sorted(literal_parts(d, state), key=len, reverse=True)
    baseline = sum(len(part) ** 2 for part in partitions)
    second_event = square_after = total_price = Fraction()
    tested = 0
    outcomes = []
    root = d.negate(state[0])
    for part in partitions:
        c = len(part)
        group_order = issue_groups(part)
        local = d.exists(root, state[1] - part)
        factor(d, state, part, local)
        allowed = d.negate(local), part
        types = [(g[:2], comb(len(g), 2)) for g in group_order if len(g) >= 2]
        types.extend(((g[0], h[0]), len(g) * len(h)) for g, h in combinations(group_order, 2))
        assert sum(count for _, count in types) == comb(c, 2)
        part_contributions = {}
        for pair, count in types:
            worker, snap = compact(d, {"part": allowed})
            result, status = pay(worker, snap["part"], pair, new)
            assert status == "paid"
            children = literal_parts(worker, result)
            sizes = tuple(sorted(map(len, children)))
            first_price = Fraction(2 * count, n * (c - 1))
            old = sorted(((len(v & part), len(v)) for v in children if v & part))
            two = Fraction()
            if len(old) == 2 and old[0][0] == 2 and old[1][0] > 2:
                b, host = old[1]
                two = Fraction(2 * (comb(b, 2) + b * (host - b)), (n + 4) * (host - 1))
            second_event += first_price * two
            square_after += first_price * (baseline - c ** 2 + sum(s ** 2 for s in sizes))
            total_price += first_price
            tested += 1
            part_contributions[sizes] = part_contributions.get(sizes, 0) + count
            if early_stop is not None and tested >= early_stop:
                return {"timed_roles": tested}
        outcomes.append({"initial_size": c, "complete_role_count": len(types),
                         "first_sizes_and_pair_counts": [[ss, k] for ss, k in sorted(part_contributions.items())]})
    assert total_price == 1
    return {"all_first_pair_roles": tested, "whole_next_square_expectation": square_after,
            "two_payment_event_probability": second_event, "initial_square": baseline, "outcomes": outcomes}


def eraser_control(d, states, setup):
    start = setup["next_fresh"]
    fresh = tuple(range(start, start + 6))
    rows = [priced(d, state, setup["eraser"], fresh) for state in states]
    first, second = rows[0][0], rows[1][0]
    mapping = alias_pair(setup["P"], setup["T"])
    assert {mapping.get(n, n) for n in first[1]} == second[1]
    assert rename(d, first[0], mapping) == second[0]
    assert rows[0][1]["price"] == rows[1][1]["price"]
    named = {}
    for a, b in (("U", "B"), ("V", "B"), ("U", "V")):
        cross = f"{a}/{b}"
        pair = setup["payers"][a], setup["payers"][b]
        assert all(n not in mapping for n in pair)
        shots = [cross_result(d, state, setup, cross, pair, start + 6, rival=False)
                 for state in (first, second)]
        assert rename(d, shots[0][0][0], mapping) == shots[1][0][0]
        named[cross] = [point[1] for point in shots]
    return {"paid": rows[0][1], "full_relation_matching": mapping, "next_checks": named}


def extra_match(d, states, setup):
    start = setup["next_fresh"]
    step = tuple(range(start, start + 6))
    following = []
    for rival, state in enumerate(states):
        worker, snap = compact(d, {"cut": state})
        safe, price = priced(worker, snap["cut"], setup["wait"], step)
        named = {}
        for a, b in (("U", "B"), ("V", "B"), ("U", "V")):
            pair = setup["payers"][a], setup["payers"][b]
            _, outcome = cross_result(worker, safe, setup, f"{a}/{b}", pair, start + 6, rival=bool(rival))
            named[f"{a}/{b}"] = outcome
        following.append({"wait": price, "first_cross_checks": named})
    assert following[0]["wait"]["price"] == following[1]["wait"]["price"]
    return following


def pair_cleanup(d, states, setup):
    name = setup["next_fresh"]
    result = {}
    for labels in (("P_pair", "T_pair"), ("T_pair", "P_pair")):
        paths = []
        for rival, state in enumerate(states):
            worker, snap = compact(d, {"cut": state})
            costs = []
            current = snap["cut"]
            for i, label in enumerate(labels):
                current, price = priced(worker, current, setup[label], tuple(range(name + 6 * i, name + 6 * (i + 1))))
                costs.append(price)
            paid = setup["payers"]["V"], setup["payers"]["B"]
            _, target = cross_result(worker, current, setup, "V/B", paid, name + 12, rival=bool(rival))
            paths.append({"rows": costs, "matched_pair_price": prod(x["price"] for x in costs), "later": target})
        assert paths[0]["matched_pair_price"] == paths[1]["matched_pair_price"]
        result[" then ".join(labels)] = paths
    return result


def verify(spent, *, pilot, with_forecast):
    setup = prepare(spent)
    ranks = {6, setup["ordinary_rank"], setup["entry"]}
    d, saved, ledger, failed = trace(setup["seed_rows"], ranks)
    assert failed is None
    origin = checked_family(d, saved, setup)
    old = saved[setup["entry"]]
    excluded = next(p for p in literal_parts(d, saved[6]) if len(p) == 24)
    same_exterior = d.exists(d.negate(saved[6][0]), saved[6][1] - excluded)
    before = inlet(d, old, setup, same_exterior, True)
    states, cost = zip(*(source(d, old, setup, rival) for rival in (False, True)), strict=True)
    assert [x["price"] for x in cost[0]["prices"]] == [x["price"] for x in cost[1]["prices"]]
    comparisons = [inlet(d, state, setup, same_exterior, bool(rival)) for rival, state in enumerate(states)]
    menus = [menu(d, state) for state in states]
    swap = alias_pair(setup["P"], setup["T"])
    assert {frozenset(swap.get(n, n) for n in group) for group in menus[0]["parts"]} == set(map(frozenset, menus[1]["parts"]))

    membership = set(setup["family_seed"])
    for row in (*setup["seed_rows"][6:], *setup["through_source"]):
        assert set(row.pair) <= membership
        membership.difference_update(row.pair)
        membership.update(row.issue)
    assert setup["alternate"][0] in membership and set(setup["payers"].values()) <= membership
    family_local = []
    for j, row in enumerate(ledger[6:]):
        whole = 32 + 4 * j
        family = 6 + 4 * j
        assert whole == row["population"]
        family_local.append(row["price"] * Fraction(whole, family))
    report = {"seed_ledger": ledger, "origin": origin, "opened_relation": before,
              "local_family_readying_price": prod(family_local), "actual_and_rival_sources": cost,
              "actual_and_rival_inlets": comparisons, "matched_menus": menus,
              "watches": setup["marks"], "source_watch": setup["source_watch"],
              "crosses": first_classes(d, states, setup, census=spent and not pilot)}
    if pilot:
        report["all_draw_forecast_timing"] = forecast(d, states[0], early_stop=12)
    if with_forecast:
        report["unconditional_finite_forecasts"] = [forecast(d, state) for state in states]
    if spent and not pilot:
        report["eraser"] = eraser_control(d, states, setup)
        report["wait"] = extra_match(d, states, setup)
        report["pair_cleanup"] = pair_cleanup(d, states, setup)
        _, _, _, omission = trace([*setup["seed_rows"], *setup["through_source"]], set(), omit=setup["entry"] + 1)
        assert omission["status"] == "missing"
        report["literal_omission"] = omission
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot:
        result = {"pilot": verify(True, pilot=True, with_forecast=False)}
    else:
        result = {"post_source": verify(False, pilot=False, with_forecast=True),
                  "spent": verify(True, pilot=False, with_forecast=False)}
    print(json.dumps(result, default=str, separators=(",", ":")))
