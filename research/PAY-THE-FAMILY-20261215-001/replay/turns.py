"""Whole-family service prices, bounded links and a nested retirement replay."""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
import json
from math import comb, prod
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "MANY-VISITS-20261215-001/replay"))
from last import (Diagram, E_RANK, J_RANK, PREFIX, SIXTEEN, SOURCE_WATCH, T,
                  X_RANK, checked, pay, row, snapshot, watch_status)
from replay import Row, factor, pair_weight
from retired_guard import issue, native_lost


CAP = 10
SIZE_CAP = 128
BEFORE_SOURCE = {"e": E_RANK, "X": X_RANK, "J": J_RANK}
WATCHES = {"e": (85, 91), "X": (89, 97), "J": SOURCE_WATCH}
RIVALS = {"e": (97, 98), "X": (135, 136), "J": (159, 164)}
TRACK = {"e", "X", "J", "pair_loss", "sixteen_loss", "pair_carry_loss", "fourth", "barrier_loss"}


def add(tape, label, pair):
    payment = row(len(tape) + 1, pair)
    tape.append((label, payment))
    return payment.fresh


def opening(tape, marked, rivals, label, origin):
    a = add(tape, label + "_double1", origin[:2])
    b = add(tape, label + "_double2", origin[2:4])
    add(tape, label + "_loss", (a[0], b[0]))
    marked[label + "_loss"] = (origin[4], a[2])
    rivals[label + "_loss"] = (a[0], a[5])


def j_prefix():
    tape = []
    tags = {rank: tag for tag, rank in BEFORE_SOURCE.items()}
    for rank, pair in enumerate(PREFIX, 1):
        add(tape, tags.get(rank, "initial_" + str(rank)), pair)
    return tape


def longer_tape(order, *, blocker=False, carry=None):
    tape = j_prefix()
    watches = dict(WATCHES)
    rivals = dict(RIVALS)
    if blocker:
        add(tape, "exterior_blocker", (91, 112))
    if order == "one_sibling_first":
        add(tape, "sixteen_cross1", (160, 166))
    r = add(tape, "pair_redeem", T)
    opening(tape, watches, rivals, "pair", r)
    if order == "pair_first":
        add(tape, "sixteen_cross1", (160, 166))
    add(tape, "sixteen_cross2", (161, 167))

    def spend_pair_branch():
        rr = add(tape, "pair_carry_redeem", r[4:])
        opening(tape, watches, rivals, "pair_carry", rr)

    if carry == "first":
        spend_pair_branch()
    f = add(tape, "sixteen_release", (162, 163))
    opening(tape, watches, rivals, "sixteen", f)
    if carry == "last":
        spend_pair_branch()
    return tape, watches, rivals


def ranks(tape):
    return {label: i for i, (label, _) in enumerate(tape, 1)}


def actual_ledger(d, tape, watches):
    entries = {}
    stage = snapshot(d)
    family = {}
    history = {}
    for rank, (label, payment) in enumerate(tape, 1):
        old = stage
        x, y = payment.x, payment.y
        paying = frozenset(old[1].state.part_of(x).names)
        p = pair_weight(old[1].state, (x, y))
        stage = checked(d, old, payment)
        relevant = {}
        for h, (names, age, width) in family.items():
            if x not in names:
                assert y not in names
                continue
            assert paying <= names
            relevant[h] = Fraction(2, len(names) * (len(paying) - 1))
            family[h] = (names.difference((x, y)).union(payment.fresh), age + 1, max(width, len(paying)))
        if label in TRACK:
            family[label] = paying.difference((x, y)).union(payment.fresh), 0, len(paying)
        history[rank] = dict(family)
        for names, _, _ in family.values():
            assert all(part.names <= names or part.names.isdisjoint(names) for part in stage[1].state.parts)
        loss = native_lost(old[1], stage[1], payment) if rank >= J_RANK or label in watches else ()
        target = watches.get(label)
        if target:
            assert tuple(watch_status(d, item, target) for item in (old, stage)) == ("offered", "refused")
        entries[label] = {
            "rank": rank, "pair": (x, y), "issue": payment.fresh, "size": len(paying),
            "global_size": len(old[0][1]), "global_price": p,
            "family_prices": relevant, "number_of_old_losses": len(loss),
            "watch": target, "after_parts": [sorted(part.names) for part in stage[1].state.parts],
        }
    return entries, history


def replay_source(d, tape, source, rival, watches):
    result = {}
    stage = snapshot(d)
    source_status = None
    for rank, (label, payment) in enumerate(tape, 1):
        if label == source:
            payment = row(rank, rival)
        old = stage
        stage, failure = pay(d, stage, payment)
        if failure:
            return {"watch_results": result, "stop": (label, (payment.x, payment.y), failure),
                    "source_watch": source_status}
        if label in watches:
            saw = tuple(watch_status(d, item, watches[label]) for item in (old, stage))
            result[label] = saw
            if label == source:
                source_status = saw
    return {"watch_results": result, "stop": None, "source_watch": source_status}


def link_checks(entries, history, comparisons, watches):
    links = {}
    for source, records in comparisons.items():
        source_rank = entries[source]["rank"]
        for target, target_watch in records["watch_results"].items():
            if entries[target]["rank"] <= source_rank:
                continue
            rank = entries[target]["rank"]
            in_family = source in entries[target]["family_prices"]
            _, age, width = history[rank][source]
            physical = target_watch == ("offered", "offered")
            assert not physical or in_family
            bounded = physical and in_family and age <= CAP and width <= SIZE_CAP
            links[(source, target)] = {
                "watch": watches[target], "physical": physical,
                "replay_watch_before_and_after": target_watch,
                "strong": physical and records["source_watch"] == ("offered", "offered"),
                "target_in_source_family": in_family, "family_rank_gap": age,
                "largest_acting_part_including_source": width,
                "bounded_link": bounded,
            }
    return links


def reached_at(entries, links, initial, cut):
    reaches = {initial}
    for h in entries:
        if entries[h]["rank"] > cut:
            break
        if any(target == h and parent in reaches and value["bounded_link"]
               for (parent, target), value in links.items()):
            reaches.add(h)
    return reaches


def retirement(entries, history, comparisons, links, initial, retiring=None):
    retiring = retiring or initial
    active_ranks = [rank for rank, recorded in history.items() if retiring in recorded and recorded[retiring][1] == CAP]
    if not active_ranks:
        return None
    cut = active_ranks[0]
    labels = reached_at(entries, links, initial, cut)
    retained = {}
    for name in sorted(labels):
        family, age, width = history[cut][name]
        if age >= CAP or width > SIZE_CAP:
            continue
        entry = entries[name]
        rival = comparisons.get(name, {})
        still_matched = rival.get("stop") is None or entries[rival["stop"][0]]["rank"] > cut
        retained[name] = {
            "family": sorted(family), "age": age, "earlier_maximum": width,
            "paid_at": entry["rank"], "some_named_rival_still_legal": still_matched,
            "parts_at_cut": [p for step in entries.values() if step["rank"] == cut
                             for p in step["after_parts"] if set(p) <= family],
        }
    distinct = {frozenset(record["family"]) for record in retained.values()}
    maximal = [sorted(family) for family in distinct if all(not family < other for other in distinct)]
    return {"source": initial, "retiring": retiring, "cut": cut, "reached_through_cut": sorted(labels),
            "retained": retained, "maximal_families": sorted(maximal)}


def long_panel(order, blocker=False, carry=None):
    d = Diagram()
    tape, watches, rivals = longer_tape(order, blocker=blocker, carry=carry)
    entries, history = actual_ledger(d, tape, watches)
    comparisons = {source: replay_source(d, tape, source, rival, watches) for source, rival in rivals.items()}
    links = link_checks(entries, history, comparisons, watches)
    cut_x = retirement(entries, history, comparisons, links, "X")
    cut_j = retirement(entries, history, comparisons, links, "J")
    past_j = [entry for entry in entries.values() if entry["rank"] > J_RANK]
    past_cut = [entry for entry in entries.values() if cut_x and entry["rank"] > cut_x["cut"]]
    return {
        "order": order, "blocker": blocker, "carry": carry, "named_ledger": entries,
        "literal_comparisons": comparisons,
        "links": {parent + " -> " + child: data for (parent, child), data in links.items()},
        "retirement_X": cut_x, "retirement_J": cut_j,
        "retirement_J_with_X_reachability": retirement(entries, history, comparisons, links, "X", "J"),
        "global_price_from_seed": prod(entry["global_price"] for entry in entries.values()),
        "global_price_given_J": prod(entry["global_price"] for entry in past_j),
        "whole_J_family_named_prices": [
            (entry["rank"], entry["family_prices"]["J"]) for entry in past_j if "J" in entry["family_prices"]
        ],
        "global_price_from_X_retirement": prod(entry["global_price"] for entry in past_cut) if cut_x else None,
        "age_at_end": {tag: age for tag, (_, age, _) in history[len(tape)].items()},
    }


def matched_carry_orders():
    early, early_watch, _ = longer_tape("one_sibling_first", carry="first")
    late, late_watch, _ = longer_tape("one_sibling_first", carry="last")
    early_rows = dict(early)
    mapped = {late_name: early_name for label, payment in late
              for late_name, early_name in zip(payment.fresh, early_rows[label].fresh, strict=True)}
    d = Diagram()
    first = snapshot(d)
    second = snapshot(d)
    for _, payment in early:
        first = checked(d, first, payment)
    for label, payment in late:
        expected = early_rows[label]
        alternative = Row(mapped.get(payment.x, payment.x), mapped.get(payment.y, payment.y),
                          expected.fresh, expected.fresh_mask)
        assert alternative == expected
        second = checked(d, second, alternative)
    assert first[0] == second[0] and first[1].world_description() == second[1].world_description()
    assert all(tuple(mapped.get(name, name) for name in names) == early_watch[label]
               for label, names in late_watch.items())
    return {"complete_actual_relations_equal": True, "all_watches_match": True,
            "fresh_slots_for_late_to_early": [(a, b) for a, b in mapped.items() if a != b]}


def orbit_pairs(native, family):
    for part in sorted(native.state.parts, key=lambda part: sorted(part.names)):
        if part.names.isdisjoint(family):
            continue
        assert part.names <= family
        groups = defaultdict(list)
        for name in sorted(part.names):
            groups[(issue(name), name if name in SOURCE_WATCH else None)].append(name)
        orbits = []
        for values in groups.values():
            if len(values) >= 2:
                orbits.append((tuple(values[:2]), comb(len(values), 2)))
        for a, b in combinations(groups.values(), 2):
            orbits.append((tuple(sorted((a[0], b[0]))), len(a) * len(b)))
        assert sum(weight for _, weight in orbits) == comb(len(part.names), 2)
        for pair, weight in orbits:
            yield pair, weight, len(part.names)


def new_rivals(d, pre_j, waits, before, after, target_payment):
    lost = native_lost(before[1], after[1], target_payment)
    if not lost:
        return {"old_losses": 0, "weak": False, "strong": False}
    options = sorted(pre_j[1].state.part_of(PREFIX[-1][0]).names)
    successes = []
    for rival in combinations(options, 2):
        if rival == PREFIX[-1]:
            continue
        altered = checked(d, pre_j, row(J_RANK, rival))
        own = watch_status(d, altered, SOURCE_WATCH) == "offered"
        failed = False
        for payment in waits:
            altered, failure = pay(d, altered, payment)
            if failure:
                failed = True
                break
        if failed:
            continue
        next_stage, failure = pay(d, altered, target_payment)
        if failure:
            continue
        for watch in lost:
            if all(watch_status(d, snap, watch) == "offered" for snap in (altered, next_stage)):
                successes.append((rival, own, watch))
                break
    return {"old_losses": len(lost), "weak": bool(successes),
            "strong": any(own for _, own, _ in successes), "one_example": successes[:1]}


def short_menus(pilot=False):
    d = Diagram()
    stage = snapshot(d)
    for _, payment in j_prefix()[:-1]:
        stage = checked(d, stage, payment)
    pre_j = stage
    initial = checked(d, pre_j, row(J_RANK, PREFIX[-1]))
    family = frozenset(T).union(SIXTEEN)
    raw = []
    total_weight = {1: Fraction(), 2: Fraction()}
    record = {1: Counter(), 2: Counter()}
    for index, (a, multiplicity1, size1) in enumerate(orbit_pairs(initial[1], family)):
        if pilot and index > 0:
            break
        first = row(J_RANK + 1, a)
        one = checked(d, initial, first)
        next_family = family.difference(a).union(first.fresh)
        check = new_rivals(d, pre_j, (), initial, one, first)
        p_a = Fraction(2, 18 * (size1 - 1))
        record[1]["physical_tapes"] += multiplicity1
        record[1]["old_loss_tapes"] += multiplicity1 * bool(check["old_losses"])
        record[1]["weak_link_tapes"] += multiplicity1 * check["weak"]
        record[1]["strong_link_tapes"] += multiplicity1 * check["strong"]
        total_weight[1] += p_a * multiplicity1
        raw.append({"tape": [a], "multiplicity": multiplicity1, "sizes": [size1], "family_price_each": p_a, **check})
        for b, multiplicity2, size2 in orbit_pairs(one[1], next_family):
            second = row(J_RANK + 2, b)
            two = checked(d, one, second)
            check = new_rivals(d, pre_j, (first,), one, two, second)
            count = multiplicity1 * multiplicity2
            p_b = Fraction(2, 22 * (size2 - 1))
            record[2]["physical_tapes"] += count
            record[2]["old_loss_tapes"] += count * bool(check["old_losses"])
            record[2]["weak_link_tapes"] += count * check["weak"]
            record[2]["strong_link_tapes"] += count * check["strong"]
            total_weight[2] += p_a * p_b * count
            raw.append({"tape": [a, b], "multiplicity": count, "sizes": [size1, size2],
                        "family_price_each": p_a * p_b, **check})
    if not pilot:
        assert total_weight == {1: 1, 2: 1}
        assert record[1]["physical_tapes"] == 121 and record[2]["physical_tapes"] == 23055
    return {"represented": raw, "counts": record, "total_family_weight": total_weight}


def four_single():
    tape = []
    for _, pair in enumerate(PREFIX[:6]):
        d6 = add(tape, "seed_" + str(len(tape) + 1), pair)
    issue_s = add(tape, "prepare", d6[:2])
    partner = d6[2]
    for paid in issue_s[:3]:
        issue_new = add(tape, "single_" + str(len(tape) + 1), (paid, partner))
        partner = issue_new[0]
    add(tape, "fourth", (issue_s[3], partner))
    r = add(tape, "fourth_redeem", issue_s[4:])
    watches = {"fourth": (issue_s[4], issue_new[1])}
    rivals = {}
    opening(tape, watches, rivals, "barrier", r)
    d = Diagram()
    entries, _ = actual_ledger(d, tape, watches)
    choice = (issue_new[2], issue_new[3])
    compared = replay_source(d, tape, "fourth", choice, watches)
    for rival in (False, True):
        stage = snapshot(d)
        for rank, (label, payment) in enumerate(tape, 1):
            stage = checked(d, stage, row(rank, choice) if rival and label == "fourth" else payment)
            if label == "fourth_redeem":
                factor(d, stage[0], r, {2, 4})
                break
    assert compared["stop"] is None
    assert compared["source_watch"] == ("offered", "offered")
    assert compared["watch_results"]["barrier_loss"] == ("offered", "refused")
    return {"named_ledger": entries, "fourth_rival": choice, "replay": compared,
            "upper_count_with_free_odd": 1, "legal_count_entering_this_family": 0,
            "exact_global_price": prod(step["global_price"] for step in entries.values())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    named = [
        ("pair_first", False, None),
        ("one_sibling_first", False, None),
        ("one_sibling_first", True, None),
        ("one_sibling_first", False, "first"),
        ("one_sibling_first", False, "last"),
    ]
    if args.pilot:
        named = named[:1]
    payload = {"short": short_menus(args.pilot), "panels": [long_panel(*case) for case in named]}
    if not args.pilot:
        payload["four_single"] = four_single()
        payload["carry_orders_full_relation"] = matched_carry_orders()
    rendered = json.dumps(payload, default=str, indent=2) + "\n"
    if args.output:
        args.output.write_text(rendered)
    else:
        print(rendered, end="")


if __name__ == "__main__":
    main()
