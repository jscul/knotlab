"""Literal seed replay of symmetric four-member candidates on guarded sides."""

import argparse
import json
from fractions import Fraction
from itertools import product
from math import prod

from compose import Tape, ending_D, issue_groups, literal_parts, modify, opening, ordinary_stock, retire, trace
from guard_order import physical_trace
from paired import conjunction, either, mixed, parity, pay, rename


def prepare_side(tape, five, tag):
    triple = tape.pay(tag + "_double", *five[:2])
    other = tape.pay(tag + "_cross", five[2], triple[0])
    c = tape.pay(tag + "_shorten1", triple[1], other[0])
    j = tape.pay(tag + "_shorten2", triple[2], other[1])
    issue = tape.pay(tag + "_primary", triple[3], c[0])
    source = len(tape.rows)
    ready = tape.pay(tag + "_safe", c[1], j[0])
    end_prep = len(tape.rows)
    retire(tape, issue, ready, tag + "_retire")
    retired = [row.issue for row in tape.rows[end_prep:end_prep + 4]]
    return {"candidate": c[2:], "raw": five[3:], "source": source,
            "source_watch": (triple[4], j[2]), "source_rival": (other[-1], j[-1]),
            "origins": [triple, other, c, j, ready, *retired],
            "J": j, "intact": retired[-1], "same_side": other[2:], "phase": 0, "size": 39}


def prepare(depth, reverse_age=False):
    tape, even = opening()
    stock, _ = ordinary_stock(tape, even, 8)
    g1, h1, g2, h2, a, b, spare1, spare2 = stock
    helpers = [tape.pay("prepare_bank_triples", a[i], b[i]) for i in range(3)]
    sites = []
    for i, (g, h) in enumerate(((g1, h1), (g2, h2))[:depth], 1):
        tape.pay(f"site{i}_common_birth", g[0], h[0])
        fives = (g[1:], h[1:])
        sides = {}
        for j in ((1, 0) if reverse_age else (0, 1)):
            sides[j] = prepare_side(tape, fives[j], f"site{i}_side{j + 1}")
        side = sides[1]
        added = tape.pay(f"site{i}_decorate_second", side["J"][1], side["intact"][0])
        side["origins"].append(added)
        side.update(phase=1, size=43)
        sites.append(tuple(sides[j] for j in (0, 1)))
    return tape, sites, a[3:], helpers, spare1, spare2


def make(choices, order, reverse_age=False):
    tape, sites, trigger, helpers, bank1, bank2 = prepare(len(choices), reverse_age)
    entrance = len(tape.rows)
    chosen = [sites[i][int(choice)] for i, choice in zip(order, choices, strict=True)]
    unchosen = [sites[i][1 - int(choice)] for i, choice in zip(order, choices, strict=True)]
    tests = {side["source"]: side["source_watch"] for site in sites for side in site}
    payer, watched = trigger[:2]
    ranks = []
    for i, side in enumerate(chosen, 1):
        f_issue = tape.pay(f"use_{i}", payer, side["candidate"][0])
        f = len(tape.rows)
        ranks.append(f)
        tests[f] = (watched, bank1[-1])
        retire(tape, f_issue, helpers[i - 1], f"retire_use_{i}")
        payer, watched = side["candidate"][1:3]
    tape.pay("last_loss", payer, bank2[0])
    last = len(tape.rows)
    ranks.append(last)
    tests[last] = (watched, bank1[-1])
    for f, after in zip(ranks[:-1], ranks[1:], strict=True):
        spent = {n for row in tape.rows[f:after - 1] for n in row.pair}
        assert set(tape.rows[f - 1].issue) <= spent
    return {"rows": tape.rows, "choices": choices, "order": order, "reverse_age": reverse_age,
            "entrance": entrance, "sites": sites, "chosen": chosen, "unchosen": unchosen,
            "ranks": ranks, "watches": tests, "safe": (bank1[1], bank2[1])}


def watch(d, snapshot, pair):
    root, live = snapshot
    if not set(pair) <= live:
        return "missing"
    return d.meet(root, pair)


def data_at(d, saved, rank, sites, names, verify=True):
    state = saved[rank]
    parts = names.parts(d, state)
    main = max(parts, key=len)
    seed_ext = next(part for part in names.parts(d, saved[6]) if len(part) == 24)
    outside = sorted((tuple(sorted(part)) for part in parts if part != main), key=lambda g: (len(g), g))
    active = [(i, j, side) for i, site in enumerate(sites) for j, side in enumerate(site) if set(side["raw"]) <= main]
    remaining = main - {n for _, _, side in active for n in side["raw"]}
    groups = issue_groups(remaining)
    units = []
    ordinary = list(groups)
    for i, j, side in active:
        origin = {n for group in side["origins"] for n in group}
        private = [group for group in groups if group[0] in origin]
        assert all(set(group) <= origin for group in private)
        for group in private:
            ordinary.remove(group)
        units.append({"site": i, "side": j, "raw": side["raw"], "private": private,
                      "size": sum(map(len, private)), "phase": side["phase"]})
    if verify:
        assert all(len(gr) >= 3 for gr in groups)
        assert all(len(part) in (2, 6, 24) for part in outside)
        seed_root = d.exists(d.negate(saved[6][0]), saved[6][1] - set(names.encode(seed_ext)))
        factors = [seed_root, *(mixed(d, names.encode(group)) for group in groups)]
        for part in outside:
            if len(part) == 2:
                factors.append(parity(d, names.encode(part), 1))
            if len(part) == 6:
                factors.extend((parity(d, names.encode(part), 0), mixed(d, names.encode(part))))
        for guard in units:
            private = names.encode(n for group in guard["private"] for n in group)
            forbidden = []
            for bit in (0, 1):
                raw = [d.node(n, 1 - bit, bit) for n in names.encode(guard["raw"])]
                forbidden.append(conjunction(d, [*raw, parity(d, private, bit ^ guard["phase"])]))
            factors.append(d.negate(either(d, *forbidden)))
        subtotal = conjunction(d, factors)
        totals = [p for p in (0, 1) if d.and_(subtotal, parity(d, names.encode(main), p)) == d.negate(state[0])]
        assert len(totals) == 1, (rank, [(x["size"], x["phase"]) for x in units], sorted(map(len, parts)))
    else:
        totals = [None]
    return {"part_sizes": sorted(map(len, parts)), "ordinary_groups": sorted(map(len, groups)),
            "ordinary_bank": ordinary, "guarded": units, "outside": outside, "parity": totals[0],
            "raw_status": [{"site": i, "side": j, "raw_pair": side["raw"],
                            "active": set(side["raw"]) <= main,
                            "opposite_part": tuple(sorted(side["raw"])) in outside}
                           for i, site in enumerate(sites) for j, side in enumerate(site)]}


def replay(panel, changes=None, extra=(), marked=None):
    changed = changes or {}
    rows = [*modify(panel["rows"], changed), *extra]
    tests = panel["watches"]
    scored = {panel["entrance"], len(rows), *panel["ranks"], *(marked or ())}
    d, saved, prices, failure, names = physical_trace(panel, rows, {6, *tests, *(r - 1 for r in tests), *scored})
    assert failure is None, (changed, failure)
    watches = {r: [watch(d, saved[j], names.encode(pair)) for j in (r - 1, r)] for r, pair in tests.items()}
    assert all(before is True and after != "missing" for before, after in watches.values()), (changed, watches)
    cuts = {}
    for r in sorted(scored):
        sites = (marked or {}).get(r, panel["sites"])
        cuts[r] = data_at(d, saved, r, sites, names, verify=not changed)
    return {"watches": watches, "cuts": cuts, "named_price": prod(row["price"] for row in prices),
            "variant": changed, "prices": prices}


def competitors(panel, broad):
    actual_rows = panel["rows"]
    safe = panel["safe"]
    ranks = panel["ranks"]
    queries = {}
    for pos, (chosen, unchosen) in enumerate(zip(panel["chosen"], panel["unchosen"], strict=True)):
        f, after = ranks[pos:pos + 2]
        old, candidate = actual_rows[f - 1].pair
        opposite = (old, unchosen["candidate"][-1])
        queries[f"opposite_{f}"] = ({f: opposite}, {after})
        if not broad:
            break
        queries[f"keep_candidate_{f}"] = ({f: (safe[0], candidate)}, {f})
        queries[f"same_candidate_{f}"] = ({f: (old, chosen["candidate"][-1])}, set())
        queries[f"same_side_{f}"] = ({f: (old, chosen["same_side"][0])}, {after})
        queries[f"safe_{f}"] = ({f: safe}, {f, after})
        for side, selected in ((chosen, True), (unchosen, False)):
            source = side["source"]
            queries[f"primary_{source}"] = ({source: side["source_rival"]}, {source, after} if selected else {source})
    if broad and len(ranks) == 3:
        first, second, last = ranks
        both = {f: (actual_rows[f - 1].pair[0], side["candidate"][-1])
                for f, side in zip((first, second), panel["unchosen"], strict=True)}
        queries["opposite_both"] = (both, {second, last})
    results = {}
    for name, (changed, restored) in queries.items():
        result = replay(panel, changed)
        assert {r for r, bits in result["watches"].items() if bits[1]} == restored, (name, restored, result["watches"])
        results[name] = result
    return results


def clear(panel):
    tape = Tape(panel["rows"])
    start = len(tape.rows)
    for i, chosen in enumerate(panel["chosen"], 1):
        tape.pay(f"clear_{i}_redeem_detached_raw", *chosen["raw"])
    after_raw = len(tape.rows)
    sites = [tuple(dict(side) for side in site) for site in panel["sites"]]
    for i, (chosen, unchosen) in enumerate(zip(panel["chosen"], panel["unchosen"], strict=True), 1):
        tape.pay(f"clear_{i}_redeem_previous_candidate", *chosen["candidate"][2:])
        candidate = unchosen["candidate"]
        first = tape.pay(f"clear_{i}_unused_candidate_single1", candidate[0], unchosen["same_side"][0])
        second = tape.pay(f"clear_{i}_unused_candidate_single2", candidate[1], first[0])
        tape.pay(f"clear_{i}_redeem_unused_candidate", *candidate[2:])
        site = panel["order"][i - 1]
        updated = sites[site][1 - int(panel["choices"][i - 1])]
        updated.update(origins=[*unchosen["origins"], first, second], phase=unchosen["phase"] ^ 1)
    after_candidates = len(tape.rows)
    for i, unchosen in enumerate(panel["unchosen"], 1):
        tape.pay(f"clear_{i}_redeem_attached_raw", *unchosen["raw"])
    return tape.rows[start:], {after_raw: panel["sites"], after_candidates: sites}, (after_raw, after_candidates, len(tape.rows))


def anonymous_form(cut):
    return (cut["parity"], cut["part_sizes"], sorted(map(len, cut["ordinary_bank"])),
            sorted((g["phase"], sorted(map(len, g["private"]))) for g in cut["guarded"]))


def same_side_check(panel):
    rank = panel["ranks"][0]
    row = panel["rows"][rank - 1]
    d, saved, _, failed = trace(panel["rows"][:rank - 1], {rank - 1})
    assert failed is None
    before = saved[rank - 1]
    side = panel["chosen"][0]
    c, b = side["candidate"], side["same_side"]
    actual, status_a = pay(d, before, row.pair, row.issue)
    rival_pair = row.pair[0], b[0]
    rival, status_b = pay(d, before, rival_pair, row.issue)
    assert status_a == status_b == "paid"
    matching = dict(zip((*c, *b), (*b, *c), strict=True))
    assert {matching.get(n, n) for n in actual[1]} == rival[1]
    assert rename(d, actual[0], matching) == rival[0]
    old_common = set(before[1]) & set(actual[1]) & set(rival[1])

    def menu(state):
        parts = literal_parts(d, state)
        return {frozenset(part & old_common) for part in parts if part & old_common}

    assert menu(actual) == menu(rival)
    return {"rank": rank, "actual_pair": row.pair, "rival_pair": rival_pair, "full_matching": matching,
            "common_survivor_parts_equal": True}


def align(first, second):
    """One named matching taking the two checked full predicates to each other."""
    assert anonymous_form(first) == anonymous_form(second)
    matching = {}

    def groups(left, right):
        a, b = set(map(tuple, left)), set(map(tuple, right))
        common = a & b
        for group in common:
            matching.update(zip(group, group))
        left = sorted(a - common, key=lambda g: (len(g), g))
        right = sorted(b - common, key=lambda g: (len(g), g))
        for g, h in zip(left, right, strict=True):
            matching.update(zip(g, h, strict=True))

    for kind in ("ordinary_bank", "outside"):
        groups(first[kind], second[kind])
    key = lambda unit: (unit["phase"], sorted(map(len, unit["private"])), unit["raw"])
    for a, b in zip(sorted(first["guarded"], key=key), sorted(second["guarded"], key=key), strict=True):
        groups(a["private"], b["private"])
        matching.update(zip(a["raw"], b["raw"], strict=True))
    assert len(matching) == len(set(matching.values())) == sum(first["part_sizes"])
    return {a: b for a, b in matching.items() if a != b}


def run(depth, pilot):
    choices = ["0" * depth] if pilot else ["".join(bits) for bits in product("01", repeat=depth)]
    orders = [tuple(range(depth))] if pilot or depth == 1 else [(0, 1), (1, 0)]
    outcomes = {}
    reference = {}
    common_prices = common_clear_prices = None
    endpoint = None
    for order in orders:
        for choice in choices:
            panel = make(choice, order)
            result = replay(panel)
            assert all(w == [True, False] for w in result["watches"].values())
            costs = tuple(row["price"] for row in result["prices"])
            assert common_prices is None or costs == common_prices
            common_prices = costs
            birth_cuts = [result["cuts"][r] for r in panel["ranks"]]
            for pos, cut in enumerate(birth_cuts, 1):
                visited = min(pos, depth)
                departed = {(order[i], int(choice[i])) for i in range(visited)}
                seen = {(v["site"], v["side"]) for v in cut["raw_status"] if v["opposite_part"]}
                assert departed == seen, (pos, cut["raw_status"])
            final = birth_cuts[-1]
            count = choice.count("0")
            reference.setdefault(count, final)
            record = {"panel": {k: v for k, v in panel.items() if k != "rows"}, "actual": result,
                      "whole_state_matching_at_fixed_count": align(reference[count], final)}
            if pilot or (order == orders[0] and (depth == 1 or choice == "00")):
                record["rivals"] = competitors(panel, broad=not pilot)
                ranks = (*[side["source"] for site in panel["sites"] for side in site], *panel["ranks"][:-1])
                record["omissions"] = {r: physical_trace(panel, panel["rows"], set(), omit=r)[-2] for r in ranks}
                assert all(v["status"] == "missing" for v in record["omissions"].values())
                if not pilot and depth == 1:
                    record["same_side_full_check"] = same_side_check(panel)

            if not pilot:
                extra, marked, stages = clear(panel)
                cleared = replay(panel, extra=extra, marked=marked)
                detached_redeemed, candidates_spent, all_raw_redeemed = [cleared["cuts"][r] for r in stages]
                assert sorted(u["size"] for u in detached_redeemed["guarded"]) == sorted(u["size"] for u in final["guarded"])
                assert sorted(u["size"] for u in candidates_spent["guarded"]) == sorted(u["size"] + 6 for u in final["guarded"])
                assert not all_raw_redeemed["guarded"]
                names_spent = {n for row in extra for n in row.pair}
                assert all(set(side["candidate"][2:]) <= names_spent for side in panel["chosen"])
                assert all(set(side["candidate"]) <= names_spent for side in panel["unchosen"])
                last_issue = set(panel["rows"][-1].issue)
                assert not last_issue & names_spent
                clearance_prices = cleared["prices"][-len(extra):]
                sequence = tuple(row["price"] for row in clearance_prices)
                assert common_clear_prices is None or sequence == common_clear_prices
                common_clear_prices = sequence
                if endpoint is None:
                    endpoint = all_raw_redeemed
                record["clearance"] = {"cuts": {r: cleared["cuts"][r] for r in stages}, "prices": clearance_prices,
                                       "all_cleared_matching": align(endpoint, all_raw_redeemed),
                                       "ordinary_two_draw_odds": ending_D(all_raw_redeemed)}
            outcomes[choice + "_" + "".join(str(i + 1) for i in order)] = record

    reversed_age = None
    if not pilot and depth == 1:
        changed_panel = make("0", (0,), reverse_age=True)
        changed_age = replay(changed_panel)
        rank = changed_panel["ranks"][-1]
        assert tuple(row["price"] for row in changed_age["prices"]) == common_prices
        reversed_age = {"active_size": [g["size"] for g in changed_age["cuts"][rank]["guarded"]],
                        "whole_state_matching": align(reference[1], changed_age["cuts"][rank]),
                        "primary_selected_and_other": [changed_panel["chosen"][0]["source"], changed_panel["unchosen"][0]["source"]],
                        "price": changed_age["named_price"]}
    count_per_order_and_string = 3 * 12 ** depth
    price = prod(common_prices)
    event = price * count_per_order_and_string * len(orders) * len(choices)
    return {"comparisons": outcomes, "multiplicity_per_choice_string_and_order": count_per_order_and_string,
            "qualifying_seed_event_mass": event, "probability_per_choice_string_given_qualification": Fraction(1, len(choices)),
            "reversed_age": reversed_age, "pilot": pilot}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--depth", choices=(1, 2), default=2, type=int)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.depth, args.pilot), default=str, separators=(",", ":")))
