"""Seed replays of the raw-payer change and the first ordinary cross."""

import argparse
from fractions import Fraction
from itertools import combinations, product
import json
from math import comb, prod
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "SAVE-BOTH-20261215-001/controls"))
from compose import Tape, compact, issue_groups, literal_parts, retire, trace
from paired import conjunction, either, mixed, parity, pay, prepayment_price, rename


def private_stock(tape, issued, k, tag):
    if k is None:
        return {"ordinary": [issued], "boundary": (), "phase": 0}
    undo = tape.pay(tag + "_double", *issued[:2])
    fresh = tape.pay(tag + "_open", issued[2], undo[0])
    five = undo[1:]
    ordinary = []
    for turn in range(k):
        ordinary.append(five[1:])
        five, fresh = fresh[1:], tape.pay(f"{tag}_cross_{turn + 1}", five[0], fresh[0])
    return {"ordinary": [*ordinary, five, fresh], "boundary": issued[3:], "phase": k % 2}


def build(u_growth, v_growth, b_growth, *, symmetric=False, reverse=False, spent=False):
    tape = Tape()
    original = tape.pay("seed_double", 1, 2)
    g, second, third = [tape.pay("seed_cross", n, original[i]) for i, n in enumerate((3, 4, 5))]
    h, left, right = [tape.pay("seed_stock", a, b) for a, b in zip(second[:3], third[:3], strict=True)]
    newest = tape.pay("bank_open", left[0], right[0])
    held = left[1:]
    five = right[1:]
    ordinary_bank = [held]
    for step in range(b_growth):
        ordinary_bank.append(five[1:])
        five, newest = newest[1:], tape.pay(f"bank_cross_{step + 1}", five[0], newest[0])
    ordinary_bank.extend((five, newest))
    regimes = [("g", g, u_growth, v_growth),
               ("h", h, u_growth if symmetric else None, v_growth if symmetric else None)]
    if reverse:
        regimes.reverse()
    units = {}
    for tag, issued, k1, k2 in regimes:
        u = tape.pay(tag + "_double_u", *issued[:2])
        v = tape.pay(tag + "_double_v", *issued[2:4])
        units[tag] = dict(raw=issued[4:], u=private_stock(tape, u, k1, tag + "_u"),
                          v=private_stock(tape, v, k2, tag + "_v"))
    prefix = len(tape.rows)
    a, t = (6, 7, 8), (12, 13, 14)
    trigger = {"actual": (units["g"]["raw"][1], a[0]), "raw_only": (units["h"]["raw"][1], a[0]),
               "triple_only": (units["g"]["raw"][1], t[0]), "both": (units["h"]["raw"][1], t[0])}
    source = tape.pay("source", *trigger["actual"])
    if spent:
        retire(tape, source, newest, "spend_source")
        assert set(source) <= {n for row in tape.rows[prefix + 1:] for n in row.pair}
    units_big = units["g"]
    u_group = units_big["u"]["ordinary"][0]
    v_group = units_big["v"]["ordinary"][0]
    targets = {"U/B": (u_group[0], held[0]), "V/B": (v_group[0], held[0]), "U/V": (u_group[0], v_group[0])}
    watches = {"source": (a[1], held[2]), "U/B": (v_group[1], held[2]),
               "V/B": (u_group[1], held[2]), "U/V": (u_group[1], held[2])}
    return dict(rows=tape.rows, prefix=prefix, trigger=trigger, source_issue=source, units=units,
                triggers=(a, t), targets=targets, watches=watches, filter_bank=ordinary_bank,
                second_bank_slot=held[1], spent=spent, symmetric=symmetric, reverse=reverse)


def side_names(side):
    return frozenset([*side["boundary"], *(n for group in side["ordinary"] for n in group)])


def exact_inlet(d, snapshot, panel, activated):
    root, live = snapshot
    parts = literal_parts(d, snapshot)
    main = max(parts, key=len)
    scope = []
    factors = []
    events = {}
    for tag, unit in panel["units"].items():
        raw = unit["raw"]
        scope.extend(n for n in raw if n in live)
        high = []
        for region in ("u", "v"):
            side = unit[region]
            tracked = side_names(side)
            assert tracked <= main
            scope.extend(tracked)
            odd = parity(d, tracked, 1 ^ side["phase"])
            factors.extend(mixed(d, group) for group in side["ordinary"])
            if side["boundary"]:
                factors.append(either(d, mixed(d, side["boundary"]), odd))
            high.append(odd)
        clause = d.and_(*high)
        if tag != activated:
            assert set(raw) <= live
            clause = d.and_(clause, parity(d, raw, 0))
        else:
            assert raw[0] in live and raw[1] not in live
        factors.append(d.negate(clause))
        word = d.negate(root)
        events[tag] = [f"{a}{b}" for a, b in product((0, 1), repeat=2)
                       if conjunction(d, (word, high[0] if a else d.negate(high[0]), high[1] if b else d.negate(high[1])))]
        assert events[tag] == (["00", "01", "10"] if tag == activated else ["00", "01", "10", "11"])
    bank_groups = issue_groups(main - set(scope))
    assert all(len(group) >= 3 for group in bank_groups)
    factors.extend(mixed(d, group) for group in bank_groups)
    for other in parts:
        if other == main:
            continue
        if len(other) == 2:
            factors.append(parity(d, other, 1))
        else:
            assert len(other) == 6
            factors.extend((mixed(d, other), parity(d, other, 0)))
    partial = conjunction(d, factors)
    parity_support = [s for s in (0, 1) if d.and_(partial, parity(d, main, s)) == d.negate(root)]
    assert len(parity_support) == 1
    return dict(main=sorted(main), parity=parity_support[0], cut_sizes=sorted(map(len, parts)),
                effective_pair_support=events, bank_groups=bank_groups)


def menu(d, snapshot):
    root, live = snapshot
    parts = literal_parts(d, snapshot)
    by_name = {n: part for part in parts for n in part}
    groups = issue_groups(live)
    pairs = 0
    for group in groups:
        assert all(by_name[n] == by_name[group[0]] for n in group)
        if len(group) > 1:
            assert d.meet(root, group[:2])
            pairs += comb(len(group), 2)
    for a, b in combinations(groups, 2):
        expected = by_name[a[0]] == by_name[b[0]]
        assert d.meet(root, (a[0], b[0])) == expected
        if expected:
            pairs += len(a) * len(b)
    assert pairs == sum(comb(len(part), 2) for part in parts)
    assert sum(comb(len(part), 2) * Fraction(2, len(live) * (len(part) - 1)) for part in parts) == 1
    return {"parts": sorted((tuple(sorted(part)) for part in parts), key=lambda p: (len(p), p)),
            "count": pairs, "group_representative_tests": comb(len(groups), 2)}


def offers(d, state, pair):
    root, live = state
    return d.meet(root, pair) if set(pair) <= live else "missing"


def raw_read(d, state, pair):
    if not set(pair) <= state[1]:
        return "missing"
    root = d.negate(state[0])
    return {"offers": d.meet(state[0], pair),
            "signs": [i for i in (0, 1) if d.and_(root, parity(d, pair, i))]}


def shared_source(d, before, panel, variant):
    sources = panel["trigger"]
    pair = sources[variant]
    tail = panel["rows"][panel["prefix"] + 1:]
    source = panel["source_issue"]
    rows = [(pair, source, "source"), *( (row.pair, row.issue, row.tag) for row in tail)]
    state = before
    prices = []
    source_watch = panel["watches"]["source"]
    support = [offers(d, state, source_watch)]
    for prior, newborn, kind in rows:
        weight = prepayment_price(d, state, prior)
        state, status = pay(d, state, prior, newborn)
        assert status == "paid", (variant, prior, status)
        prices.append({"paid": prior, "issue": newborn, "tag": kind, "price": weight})
        if kind == "source":
            support.append(offers(d, state, source_watch))
    assert support == [True, variant in ("both", "triple_only")]
    return state, prices, support


def after_cross(d, state, panel, variant, first, *, pair=None, complete=True):
    if pair is None:
        pair = panel["targets"][first]
    witness = panel["watches"][first]
    start = panel["rows"][-1].issue[-1] + 1
    fresh = tuple(range(start, start + 6))
    old = state
    price = prepayment_price(d, old, pair)
    state, status = pay(d, old, pair, fresh)
    assert status == "paid"
    saves = variant in ("raw_only", "both")
    before, after = offers(d, old, witness), offers(d, state, witness)
    if set(witness).isdisjoint(pair):
        assert (before, after) == (True, saves), (variant, first, pair, witness, before, after)
    else:
        assert (before, after) == (True, "missing")
    parts = menu(d, state)["parts"] if complete else literal_parts(d, state)
    main_before = max(literal_parts(d, old), key=len)
    main_after = main_before - set(pair) | set(fresh)
    unit = panel["units"]["g"]
    if first == "U/B":
        new_part = side_names(unit["v"])
        expected_phase = unit["v"]["phase"]
    elif first == "V/B":
        new_part = side_names(unit["u"])
        expected_phase = unit["u"]["phase"]
    else:
        new_part = (side_names(unit["u"]) | side_names(unit["v"]) | set(fresh)) - set(pair)
        expected_phase = unit["u"]["phase"] ^ unit["v"]["phase"]
    observed = set(map(frozenset, parts))
    if saves:
        assert main_after in observed, (variant, first, pair, sorted(map(len, parts)))
    else:
        assert new_part in observed and main_after - new_part in observed
        supported = issue_groups(new_part)
        relation = conjunction(d, [parity(d, new_part, expected_phase), *(mixed(d, g) for g in supported)])
        projection = d.exists(d.negate(state[0]), state[1] - new_part)
        assert relation == projection
        assert d.and_(projection, d.exists(d.negate(state[0]), new_part)) == d.negate(state[0])
    outcome = {"pair": pair, "watch": witness, "watch_readout": (before, after), "issue": fresh,
               "named_pair_price": price, "sizes": sorted(map(len, parts)),
               "released": None if saves else {"names": sorted(new_part), "parity": expected_phase,
                                               "groups": supported},
               "raw_after": {tag: raw_read(d, state, u["raw"]) for tag, u in panel["units"].items()}}
    return state, outcome


def next_cross(d, state, panel, first):
    if first == "U/B":
        region = panel["units"]["g"]["v"]
    else:
        region = panel["units"]["g"]["u"]
    slot = region["ordinary"][0][2]
    second = (slot, panel["second_bank_slot"])
    start = panel["rows"][-1].issue[-1] + 7
    new, status = pay(d, state, second, tuple(range(start, start + 6)))
    if status != "paid":
        return {"paid_pair": second, "status": status}
    raw = panel["units"]["g"]["raw"]
    assert frozenset(raw) in literal_parts(d, new)
    assert raw_read(d, new, raw)["signs"] == [1]
    return {"paid_pair": second, "status": status, "raw_now_opposite_part": raw,
            "price": prepayment_price(d, state, second)}


def first_weights(d, state, panel, *, census=False, variant="actual"):
    big = panel["units"]["g"]
    marks = {"U": {n for group in big["u"]["ordinary"] for n in group},
             "V": {n for group in big["v"]["ordinary"] for n in group},
             "B": {n for group in panel["filter_bank"] for n in group}}
    groups = {label: issue_groups(state[1] & names) for label, names in marks.items()}
    population = len(state[1])
    core = max(literal_parts(d, state), key=len)
    unit_price = Fraction(2, population * (len(core) - 1))
    prices = {}
    for left, right in (("U", "B"), ("V", "B"), ("U", "V")):
        kind = f"{left}/{right}"
        n = sum(len(g) * len(h) for g, h in product(groups[left], groups[right]))
        prices[kind] = {"actual_pair_count": n, "full_next_draw_probability": unit_price * n,
                        "issuer_role_count": len(groups[left]) * len(groups[right])}
        if census:
            proposed = []
            for g, h in product(groups[left], groups[right]):
                witness = panel["watches"][kind]
                pair = (next(q for q in g if q not in witness), next(q for q in h if q not in witness))
                worker, snapshot = compact(d, {"stage": state})
                _, outcome = after_cross(worker, snapshot["stage"], panel, variant, kind, pair=pair, complete=False)
                assert outcome["named_pair_price"] == unit_price
                proposed.append({"pair": pair, "multiplicity": len(g) * len(h), "outcome": outcome["sizes"]})
            prices[kind]["literal_representatives"] = proposed
    competitor = 1 - sum(item["full_next_draw_probability"] for item in prices.values())
    return {"eligible": population, "main": len(core), "classes": prices,
            "all_other_draws": competitor, "named_main_pair_price": unit_price}


def inlet_menu_mapping(panel, label):
    mapping = {}
    if label in ("raw_only", "both"):
        wg = panel["units"]["g"]["raw"][1]
        wh = panel["units"]["h"]["raw"][1]
        mapping.update({wg: wh, wh: wg})
    if label in ("triple_only", "both"):
        a, t = panel["triggers"]
        mapping.update(zip((*a, *t), (*t, *a), strict=True))
    return mapping


def symmetric_matching(panel):
    g, h = panel["units"]["g"], panel["units"]["h"]
    mapping = inlet_menu_mapping(panel, "triple_only")

    def swap(a, b):
        mapping.update(zip((*a, *b), (*b, *a), strict=True))

    swap(g["raw"], h["raw"])
    for region in ("u", "v"):
        one, other = g[region], h[region]
        assert one["phase"] == other["phase"]
        swap(one["boundary"], other["boundary"])
        for a, b in zip(one["ordinary"], other["ordinary"], strict=True):
            swap(a, b)
    return mapping


def replay_panel(panel, *, pilot=False, census=False, with_exact_menus=True):
    prefix_rows = panel["rows"][:panel["prefix"]]
    d, saved, prefix_prices, failure = trace(prefix_rows, {len(prefix_rows)})
    assert failure is None
    opening = saved[len(prefix_rows)]
    opening_read = exact_inlet(d, opening, panel, None)
    if with_exact_menus:
        opening_menu = menu(d, opening)
    else:
        opening_menu = None
    variants = ("actual", "both") if pilot or panel["symmetric"] or panel["reverse"] else tuple(panel["trigger"])
    kinds = ("V/B",) if pilot or panel["reverse"] else tuple(panel["targets"])
    results = {}
    reference_menu = reference_weights = reference_tape = None
    for label in variants:
        worker, saved = compact(d, {"start": opening})
        before, prices, watch = shared_source(worker, saved["start"], panel, label)
        activated = "h" if label in ("both", "raw_only") else "g"
        assert panel["spent"] == set(panel["source_issue"]).isdisjoint(before[1])
        read = exact_inlet(worker, before, panel, activated)
        relation_menu = menu(worker, before)
        weight_table = first_weights(worker, before, panel, census=census and label in ("actual", "both"), variant=label)
        memberships = {frozenset(p) for p in relation_menu["parts"]}
        price_history = tuple(row["price"] for row in prices)
        if label == "actual":
            reference_menu, reference_weights, reference_tape = memberships, weight_table, price_history
        mapping = inlet_menu_mapping(panel, label)
        assert {frozenset(mapping.get(n, n) for n in p) for p in reference_menu} == memberships
        assert price_history == reference_tape
        assert weight_table["all_other_draws"] == reference_weights["all_other_draws"]
        targets = {}
        for first in kinds:
            cross_worker, snap = compact(worker, {"stage": before})
            end, outcome = after_cross(cross_worker, snap["stage"], panel, label, first)
            follow = next_cross(cross_worker, end, panel, first)
            assert follow["status"] == ("paid" if activated == "h" else "refused")
            targets[first] = dict(outcome, next_cross=follow)
        results[label] = {"before_cross": read, "menu": relation_menu, "raw_before": {
                               tag: raw_read(worker, before, side["raw"]) for tag, side in panel["units"].items()},
                          "source_watch": watch, "source_and_clearance": prices,
                          "immediate_free_cross_weights": weight_table, "first_crosses": targets,
                          "matching_from_actual_menu": mapping}

    symmetry = None
    if panel["symmetric"]:
        first, p1, _ = shared_source(d, opening, panel, "actual")
        other, p2, _ = shared_source(d, opening, panel, "both")
        mapping = symmetric_matching(panel)
        assert rename(d, first[0], mapping) == other[0]
        assert {mapping.get(n, n) for n in first[1]} == other[1]
        a = panel["targets"]["V/B"]
        b = tuple(mapping.get(n, n) for n in a)
        start = panel["rows"][-1].issue[-1] + 1
        f = tuple(range(start, start + 6))
        new_a, status_a = pay(d, first, a, f)
        new_b, status_b = pay(d, other, b, f)
        assert status_a == status_b == "paid" and prepayment_price(d, first, a) == prepayment_price(d, other, b)
        assert rename(d, new_a[0], mapping) == new_b[0]
        symmetry = {"mapping": mapping, "actual_paid": a, "transported_paid": b,
                    "terminal_sizes": sorted(map(len, literal_parts(d, new_a))),
                    "old_issue_fixed": set(panel["source_issue"]).isdisjoint(mapping)}

    omission = None
    if panel["spent"] and not pilot:
        _, _, _, omission = trace(panel["rows"], set(), omit=panel["prefix"] + 1)
        assert omission["status"] == "missing"
    return {"panel": {k: v for k, v in panel.items() if k != "rows"}, "prefix": prefix_prices,
            "prefix_named_price": prod(row["price"] for row in prefix_prices), "pre_source": opening_read,
            "initial_menu": opening_menu, "variants": results, "role_exchange": symmetry, "omit_source": omission}


def run(pilot):
    if pilot:
        return replay_panel(build(2, 3, 3), pilot=True)
    return {"source_fresh": replay_panel(build(2, 3, 3)),
            "source_spent": replay_panel(build(2, 3, 3, spent=True), census=True),
            "matched_supply_role_exchange": replay_panel(build(2, 3, 3, spent=True, symmetric=True)),
            "opposite_preparation_order": replay_panel(build(2, 3, 3, spent=True, reverse=True))}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.pilot), default=str, separators=(",", ":")))
