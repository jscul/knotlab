"""All fourth singles of the physical B in the previous seed replay."""

import argparse
from collections import Counter
from fractions import Fraction
from itertools import combinations, chain
import json
from math import comb
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "PAY-FOR-A-LOSS-20261215-001/controls"))
from use import (Diagram, Payment, compact, conjunction, exchanged_roles, factor_check, literal_parts,
                 modify, next_groups, parity, pay, raw, receipt_odds, trace)


def from_route(panel, choices):
    rows = modify(panel["rows"], choices)[:-1]
    rank = len(rows)
    diagram, saved, _, failure = trace(rows, {6, rank})
    assert failure is None
    roster = next_groups(panel, rows)
    check = factor_check(diagram, saved, rank, roster)
    state = saved[rank]
    origin = {n: group for group in roster[0] for n in group}
    return dict(diagram=diagram, saved=saved, check=check, rows=rows, rank=rank,
                state=state, roster=roster, main=set(origin), origin=origin)


def swap_roles(panel):
    role = panel["roles"]
    return dict(chain.from_iterable(chain(zip(role[a], role[b]), zip(role[b], role[a]))
                                   for a, b in (("a", "tp"), ("ap", "t"), ("c", "d"))))


def image(group, mapping):
    return frozenset(mapping.get(n, n) for n in group)


def transport(first, second, mapping):
    assert all({image(g, mapping) for g in left} == set(right) for left, right in zip(first["roster"], second["roster"]))
    assert image(first["state"][1], mapping) == second["state"][1]
    assert first["check"]["main_parity"] == second["check"]["main_parity"]


def competition(sizes, b, main):
    n = sum(sizes)
    pair_price = Fraction(2, n * (main - 1))
    single_count = b * (main - b)
    double_count = comb(b, 2)
    return {"all_legal_pairs": sum(comb(s, 2) for s in sizes), "B_fourth_singles": single_count,
            "within_B_doubles": double_count, "named_main_pair_price": pair_price,
            "P_B_fourth_single": single_count * pair_price, "P_B_double": double_count * pair_price,
            "P_does_not_touch_B": 1 - (single_count + double_count) * pair_price}


def with_birth(snapshot, panel, pair):
    d, snap = compact(snapshot["diagram"], snapshot["saved"])
    final = panel["rows"][-1]
    child, status = pay(d, snap[snapshot["rank"]], pair, final.issue)
    if status != "paid":
        return status, None, None
    assert len(child[1]) == len(snapshot["state"][1]) + 4
    snap[snapshot["rank"] + 1] = child
    roster = next_groups(panel, [*snapshot["rows"], Payment(final.tag, pair, final.issue)])
    check = factor_check(d, snap, snapshot["rank"] + 1, roster)
    return status, check, roster


def check_b_double(snapshot, panel):
    d, snap = compact(snapshot["diagram"], snapshot["saved"])
    groups, pairs, evens = snapshot["roster"]
    b = frozenset(panel["roles"]["b"][1:])
    payers = sorted(b)[:2]
    final = panel["rows"][-1]
    child, status = pay(d, snap[snapshot["rank"]], payers, final.issue)
    assert status == "paid"
    local = snapshot["main"] - set(payers)
    seed_outside = d.exists(d.negate(snap[6][0]), frozenset(range(39, 45)))
    factors = [seed_outside, raw(d, local, [g for g in groups if g != b], 1 ^ snapshot["check"]["main_parity"]),
               *(parity(d, g, 1) for g in pairs), *(raw(d, g, [g], 0) for g in (*evens, final.issue))]
    assert conjunction(d, factors) == d.negate(child[0])
    return {"paid": payers, "same_group_old_survivor_still_in_main": True,
            "all_part_sizes": sorted(map(len, literal_parts(d, child))), "lost_old_meetings": 0}


def cross_parts(snapshot, pair):
    old_groups = [snapshot["origin"][n] for n in pair]
    assert old_groups[0] != old_groups[1]
    detached = [g - {n} for g, n in zip(old_groups, pair) if len(g) == 3]
    kept = snapshot["main"] - set(pair) - set().union(*detached)
    return [frozenset(kept), *detached]


def lost_meetings(parts):
    return {tuple(sorted((a, b))) for first, second in combinations(parts, 2) for a in first for b in second}


def classify(actual, rival, pair, b_group):
    parts = cross_parts(actual, pair)
    losses = lost_meetings(parts)
    b_losses = {watch for watch in losses if set(watch) & b_group}
    if not set(pair) <= rival["state"][1]:
        return "missing_payer", len(losses), len(b_losses), Counter(), Counter()
    if not set(pair) <= rival["main"]:
        return "refused_payment", len(losses), len(b_losses), Counter(), Counter()

    def status(watch):
        watching = set(watch)
        if not watching <= rival["state"][1]:
            return "missing_watch"
        if not watching <= rival["main"]:
            return "unavailable_before"
        if any(watching <= part for part in rival_parts):
            return "restored"
        return "still_lost"

    rival_parts = cross_parts(rival, pair)
    return "paid", len(losses), len(b_losses), Counter(map(status, losses)), Counter(map(status, b_losses))


def exterior_first_counts(snapshot):
    d, saved = compact(snapshot["diagram"], {6: snapshot["saved"][6]})
    state = saved[6]
    part = next(part for part in literal_parts(d, state) if len(part) == 24)
    outside = state[1] - part
    projected = d.negate(d.exists(d.negate(state[0]), outside))
    result = Counter()
    fresh = tuple(range(45, 51))
    for pair in combinations(sorted(part), 2):
        work, copy = compact(d, {"24": (projected, part)})
        child, status = pay(work, copy["24"], pair, fresh)
        assert status == "paid"
        receiving = next(p for p in literal_parts(work, child) if fresh[0] in p)
        assert set(fresh) <= receiving
        result[len(receiving)] += 1
    return result


def D_full(next_check, counts):
    sizes = list(next_check["all_part_sizes"])
    n = sum(sizes)
    sizes.remove(next_check["main_size"])
    sizes.remove(24)
    assert set(sizes) == {2, 6}
    value = next_check["D_main"]
    value += sizes.count(2) * Fraction(2 * 30, n * (n + 4) * 5)
    value += sizes.count(6) * Fraction(6 * 30, n * (n + 4) * 9)
    return value + sum(Fraction(2 * multiplicity * 30, n * 23 * (n + 4) * (s - 1))
                       for s, multiplicity in counts.items())


def spare_rival(panel, matching):
    rows = panel["rows"]
    final = len(rows)
    pair = (panel["roles"]["b"][1], panel["roles"]["ap"][0])
    mappable_watch = (panel["roles"]["b"][2], panel["roles"]["ap"][1])
    ordinary_watch = (panel["roles"]["b"][2], panel["roles"]["spare"][0])
    safe_pair = tuple(g[1] for g in panel["opening_groups"][8:10])
    results = {}
    for i, (setting, choices) in enumerate(panel["settings"].items()):
        source = panel["source_ranks"][i]
        transport = lambda p: p if i == 0 else tuple(matching.get(n, n) for n in p)
        old_watch = panel["source_watch"][i]
        unseen = transport(mappable_watch)
        f_pair = transport(pair)
        outcomes = []
        for additional in ({}, {source: safe_pair}):
            trace_rows = modify(rows, {**choices, **additional, final: f_pair})
            d, saved, prices, failed = trace(trace_rows, {source - 1, source, final - 1, final})
            assert failed is None

            def watch(p, j):
                root, live = saved[j]
                assert set(p) <= live
                return d.meet(root, p)

            old_answers = [watch(old_watch, j) for j in (source - 1, source)]
            ordinary_answers = [watch(ordinary_watch, j) for j in (final - 1, final)]
            unseen_answers = [watch(unseen, j) for j in (final - 1, final)]
            assert old_answers == ordinary_answers == [True, bool(additional)]
            assert unseen_answers == [True, False]
            outcomes.append({"source": prices[source - 1], "final": prices[-1], "source_watch": old_answers,
                             "ordinary_final_watch": ordinary_answers, "other_pair_watch": unseen_answers})
        results[setting] = {"watches": (old_watch, ordinary_watch, unseen), "actual_and_spare_rival": outcomes}
    return results


def run(pilot=False):
    panel = exchanged_roles(retire_after_later=True)
    first, late = panel["settings"].values()
    early = from_route(panel, first)
    later = from_route(panel, late)
    restored = from_route(panel, panel["changed_parent"]["earlier"])
    matching = swap_roles(panel)
    transport(early, later, matching)
    transport(restored, restored, matching)
    b = frozenset(panel["roles"]["b"][1:])
    assert image(b, matching) == b
    costs = competition(early["check"]["all_part_sizes"], len(b), len(early["main"]))
    reports = {"pre_use_rank": early["rank"], "b": sorted(b), "renaming": matching,
               "competition": costs, "B_double": check_b_double(early, panel)}
    candidates = [g for g in early["roster"][0] if g != b]
    if pilot:
        candidates = [next(g for g in candidates if len(g) == 3), next(g for g in candidates if len(g) == 6)]
    representatives = {}
    for group in candidates:
        partner = min(group)
        pair = min(b), partner
        mapped = min(b), matching.get(partner, partner)
        first_paid, left_result, left_roster = with_birth(early, panel, pair)
        second_paid, right_result, right_roster = with_birth(later, panel, mapped)
        assert first_paid == second_paid == "paid"
        assert left_result == right_result
        assert all({image(g, matching) for g in left} == set(right) for left, right in zip(left_roster, right_roster))
        rival_paid, left_rival, rival_roster = with_birth(restored, panel, pair)
        other_status, right_rival, other_roster = with_birth(restored, panel, mapped)
        assert rival_paid == other_status and left_rival == right_rival
        if rival_roster is not None:
            assert all({image(g, matching) for g in left} == set(right)
                       for left, right in zip(rival_roster, other_roster))
        representatives[str(sorted(group))] = dict(pair=pair, transported=mapped, actual=left_result,
                                                   common_rival_status=rival_paid, common_rival=left_rival)
    reports["group_representatives"] = representatives
    if pilot:
        return reports

    ext = exterior_first_counts(early)
    reports["old_external_24_receiver_counts"] = dict(sorted(ext.items()))
    type_counts, payer_status, all_status, b_status = Counter(), Counter(), Counter(), Counter()
    all_watch_count = b_watch_count = 0
    odds = Fraction()
    for group in candidates:
        type_counts[len(group)] += len(group) * len(b)
        representative = representatives[str(sorted(group))]
        prob = D_full(representative["actual"], ext)
        representative["P_D_all_parts"] = prob
        odds += prob * len(group) * len(b)
        for payer in b:
            for partner in group:
                pair = payer, partner
                mapped = payer, matching.get(partner, partner)
                status, all_count, b_count, all_answers, b_answers = classify(early, restored, pair, b)
                assert (status, all_count, b_count, all_answers, b_answers) == classify(later, restored, mapped, b)
                all_watch_count += all_count
                b_watch_count += b_count
                payer_status[status] += 1
                all_status.update(all_answers or {status: all_count})
                b_status.update(b_answers or {status: b_count})
    assert sum(type_counts.values()) == costs["B_fourth_singles"]
    assert sum(all_status.values()) == all_watch_count and sum(b_status.values()) == b_watch_count
    reports.update(payments_by_partner_size=dict(type_counts), common_rival_payer_status=dict(payer_status),
                   all_lost_meetings_by_replay_status=dict(all_status), b_watch_by_replay_status=dict(b_status),
                   all_lost_meeting_total=all_watch_count, b_watch_total=b_watch_count,
                   P_D_given_B_fourth=odds / costs["B_fourth_singles"],
                   P_B_fourth_and_D=odds * costs["named_main_pair_price"])
    reports["separate_spare_rivals"] = spare_rival(panel, matching)
    return reports


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.pilot), default=str, separators=(",", ":")))
