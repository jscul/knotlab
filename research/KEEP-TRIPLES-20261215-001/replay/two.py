"""Replay two fixed changes in matched fifth-loss histories."""

from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction
from functools import cache
import json
from math import comb, prod
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "REMAINING-PART-20261215-001/replay"))
from exchanges import freeze, in_one, lost_rosters, rooted_shape, shape_stats, thaw
from past import E_PREFIX, PREPARE, meets, physical, rows_for
from replay import Diagram, Replay, Row, SEED, factor, literal_play, pair_weight, reverse_payment, word_filter
from retired_guard import check_actual_parts, parity_tests


sys.setrecursionlimit(5000)
OFFSET = len(E_PREFIX)
ASSIGNMENTS = {"same": (5, 3, 4, 5), "different": (3, 4, 5, 5)}
MODES = {"actual": (), "first": (1,), "fourth": (4,), "both": (1, 4)}
MIXED_WEIGHTS = {1, 2, 3, 4, 5}


def make_tape(kind, balance=False, retire=None):
    """Issue the same physical labels at every chronological slot."""
    payments = list(PREPARE[:4])
    indices, issues = {}, {}

    def pay(x, y, tag=None):
        first = 7 + 6 * len(payments)
        payments.append((x, y))
        fresh = tuple(range(first, first + 6))
        if tag is not None:
            indices[tag] = len(payments) + OFFSET
            issues[tag] = physical(fresh)
        return fresh

    pool = [tuple(range(19, 25)), tuple(range(25, 31))]
    for _ in range(7):
        a, b, *pool = pool
        pool.extend(pay(a[slot], b[slot]) for slot in range(3))
    *groups, target, helper, p, q = pool
    assert len(groups) == 5
    held = [0] * 5
    receptions = []
    for destination in ASSIGNMENTS[kind]:
        receptions.append(groups[destination - 1][held[destination - 1]])
        held[destination - 1] += 1
    for group, occupied in zip(groups, held, strict=True):
        for name in group[occupied:3]:
            helper = pay(name, helper[0])
    for name in (target[0], target[2]):
        helper = pay(name, helper[0])

    for i, (group, reception) in enumerate(zip(groups, (*receptions, target[1]), strict=True), 1):
        fresh = pay(group[3], reception, f"e{i}")
        for j in (0, 2, 4):
            pay(*fresh[j:j + 2])
    if balance:
        for i, group in enumerate(groups[:4], 1):
            pay(*group[4:], f"settle{i}")
    w = pay(*groups[-1][4:], "redeem")
    restored = ((groups[-1][0] if kind == "same" else groups[2][0]), groups[-1][1])
    if retire == "together":
        pay(*restored, "retire_one")
    if retire == "separate":
        pay(restored[0], p[3], "retire_one")
        pay(restored[1], q[3], "retire_two")
    if retire is not None:
        pay(groups[0][3], groups[3][3], "retire_sources")
    a = pay(*w[:2], "double_one")
    b = pay(*w[2:4], "double_two")
    pay(a[0], b[0], "cross")
    pay(*w[4:], "redeem_again")

    rows = rows_for(payments)
    assert [indices[f"e{i}"] for i in range(1, 6)] == [45, 49, 53, 57, 61]
    assert indices["redeem"] == (69 if balance else 65)
    parents = {f"e{i}": [] for i in range(1, 6)}
    earlier_losses = {indices[tag]: tag for tag in parents}
    for i, group in enumerate(groups, 1):
        tag = f"e{i}"
        old = set(physical(group))
        hits = [(j, old & {row.x, row.y}) for j, row in enumerate(rows[:indices[tag]], 1)
                if old.intersection((row.x, row.y))]
        assert len(hits) == 4 and all(len(hit) == 1 for _, hit in hits)
        assert hits[-1] == (indices[tag], {physical(group)[3]})
        parents[tag] = [earlier_losses[j] for j, _ in hits[:-1] if j in earlier_losses]
    return {
        "kind": kind, "rows": rows, "indices": indices, "issues": issues, "parents": parents,
        "source_groups": tuple(map(physical, groups)), "spare_groups": (physical(p), physical(q)),
        "watches": {f"e{i}": physical((group[4], p[1])) for i, group in enumerate(groups, 1)},
        "second_watch": physical((w[4], a[2])), "tagged_outside": physical((p[1],))[0],
        "rivals": {i: physical((p[slot], q[slot])) for i, slot in ((1, 0), (2, 0), (3, 0), (4, 2))},
        "retirement": retire, "restored": physical(restored),
    }


def complete_draw_menu(diagram, truth, replay, mark, tagged_outside):
    """Run the next draw over all eligible names in every part."""
    check_actual_parts(diagram, truth, replay)
    state = replay.state
    parts = tuple(part.names for part in state.parts)
    names = frozenset.union(*parts)
    assert names == truth[1] and all(len(part) > 1 for part in parts)
    mark = frozenset(mark)
    assert len(mark) == 6 and mark <= names
    marked_part = state.part_of(min(mark)).names
    assert mark <= marked_part
    family_size = len(names) - (len(SEED) + 4 * OFFSET - 6)
    all_pairs, marked_other, marked_old = 0, 0, 0
    total_weight, event, any_other_event = Fraction(), Fraction(), Fraction()
    for part in parts:
        n, k = len(part), len(part & mark)
        weight = Fraction(2, len(names) * (n - 1))
        older = sum(name < min(mark) for name in part)
        all_pairs += comb(n, 2)
        marked_other += k * (n - k)
        marked_old += k * older
        total_weight += comb(n, 2) * weight
        event += k * older * weight
        any_other_event += k * (n - k) * weight
    assert total_weight == 1
    assert marked_other == 6 * (len(marked_part) - 6)
    tagged = (min(mark), tagged_outside)
    assert diagram.meet(truth[0], tagged) == meets(state, tagged)
    return {"system_size": len(names), "family_size": family_size, "part_sizes": sorted(map(len, parts)),
            "marked_part_size": len(marked_part), "all_legal_pairs": all_pairs,
            "marked_old_pairs": marked_old, "marked_other_pairs": marked_other, "all_draw_mass": total_weight,
            "event_global": event, "any_other_event_global": any_other_event,
            "event_family": event * len(names) / family_size,
            "tagged_pair": tagged, "tagged_global": pair_weight(state, tagged) if meets(state, tagged) else Fraction()}


def full_sectors(diagram, truth, names):
    """Check each permitted parity gives the full mixed six at a fixed exterior."""
    missing = diagram.negate(truth[0])
    sectors = []
    for parity, weights in enumerate(({2, 4}, {1, 3, 5})):
        piece = word_filter(diagram, names, weights)
        overlap = diagram.and_(missing, piece)
        if overlap:
            exterior = diagram.exists(overlap, set(names))
            assert diagram.and_(exterior, piece) == overlap
            sectors.append(parity)
    assert diagram.and_(missing, word_filter(diagram, names, {0, 6})) == 0
    return sectors


def assert_coupled(diagram, truth, replay, part_member, local_names, predicate):
    """Check a proposed local predicate with its whole part's parity."""
    missing = diagram.negate(truth[0])
    main = replay.state.part_of(part_member).names
    assert set(local_names) <= main
    parities = parity_tests(diagram, main)
    part_parity, = (i for i, parity in enumerate(parities) if diagram.and_(missing, parity))
    exterior = diagram.exists(missing, set(local_names))
    model = diagram.and_(diagram.and_(exterior, predicate), parities[part_parity])
    assert model == missing
    return part_parity


def guard_check(diagram, truth, replay, residual, fresh):
    missing = diagram.negate(truth[0])
    r_even, r_odd = parity_tests(diagram, residual)
    w_even, w_odd = parity_tests(diagram, fresh)
    guard = diagram.negate(diagram.and_(r_even, w_odd))
    mixed = word_filter(diagram, fresh, MIXED_WEIGHTS)
    parity = assert_coupled(diagram, truth, replay, fresh[0], (*residual, *fresh), diagram.and_(mixed, guard))
    assert diagram.and_(missing, diagram.and_(r_odd, w_odd))
    assert diagram.and_(missing, diagram.and_(r_even, w_even))
    return {"guard_names": residual, "part_parity": parity, "whole_relation_matches_guard": True}


def after_retirement(diagram, truth, replay, replacement, fresh_guard):
    mixed = word_filter(diagram, replacement, MIXED_WEIGHTS)
    _, w_odd = parity_tests(diagram, replacement)
    _, g_odd = parity_tests(diagram, fresh_guard)
    not_both_odd = diagram.negate(diagram.and_(w_odd, g_odd))
    both_mixed = diagram.and_(mixed, word_filter(diagram, fresh_guard, MIXED_WEIGHTS))
    parity = assert_coupled(diagram, truth, replay, replacement[0], (*replacement, *fresh_guard),
                            diagram.and_(both_mixed, not_both_odd))
    return {"part_parity": parity, "new_guard_six": fresh_guard, "both_new_sixes_cannot_be_odd": True}


def run_lane(case, edit_sources, *, keep_fourth_reception=False, include_draws=True, stop=None):
    rows, indices, issues = (case[name] for name in ("rows", "indices", "issues"))
    edits = {indices[f"e{i}"]: case["rivals"][i] for i in edit_sources}
    if keep_fourth_reception:
        fourth = indices["e4"]
        edits[fourth] = (edits[fourth][0], rows[fourth - 1].y)
    edited_names = tuple(edits.values())
    assert len(set(sum(edited_names, ()))) == 2 * len(edited_names)
    watch_events = {indices[tag]: (tag, pair) for tag, pair in case["watches"].items()}
    watch_events[indices["cross"]] = ("cross", case["second_watch"])
    cut_events = {rank: tag for tag, rank in indices.items() if tag in ("redeem", "redeem_again") or tag.startswith("retire")}
    settle_ranks = {rank for tag, rank in indices.items() if tag.startswith("settle")}
    source_indices = tuple(indices[f"e{i}"] for i in (1, 4))
    terminal = indices["e5"]
    d = Diagram()
    truth = d.primitive(SEED), frozenset(SEED)
    world = Replay.start()
    prices, observed, comparisons, menus = [], {}, {}, {}
    shifted, old_losses, settlements = {}, {}, {}
    shares_receiver = case["kind"] == "same" and set(edits) == set(source_indices) and not keep_fourth_reception

    for rank, old in enumerate(rows[:stop], 1):
        row = Row(*edits[rank], old.fresh, old.fresh_mask) if rank in edits else old
        assert {row.x, row.y} <= truth[1], (rank, edits, "missing", row)
        assert in_one(world.state, row.x, row.y), (rank, edits, "illegal", row)
        size = len(world.state.part_of(row.x))
        price = pair_weight(world.state, (row.x, row.y))
        assert price == Fraction(2, len(truth[1]) * (size - 1))
        from_even_six = rank > OFFSET
        local_names = 6 + 4 * (rank - OFFSET - 1)
        prices.append({"rank": rank, "paid": (row.x, row.y), "issue": row.fresh, "paying_part": size,
                       "eligible": len(truth[1]), "global_probability": price,
                       "family_probability": Fraction(2, local_names * (size - 1)) if from_even_six else None})
        if rank == terminal:
            for source in source_indices:
                assert set(rows[source - 1].fresh).isdisjoint(truth[1])
        if rank in watch_events:
            tag, pair = watch_events[rank]
            assert set(pair) <= truth[1]
            before_watch = d.meet(truth[0], pair)
            assert before_watch == meets(world.state, pair)
        after = world.pay(row)
        next_truth = literal_play(d, *truth, (row,))
        if rank in watch_events or rank in cut_events:
            reverse_payment(d, truth, next_truth, row)
        if rank == OFFSET:
            factor(d, next_truth, physical(range(1, 7)), {2, 4})
        if rank in watch_events:
            assert set(pair) <= next_truth[1]
            after_watch = d.meet(next_truth[0], pair)
            assert after_watch == meets(after.state, pair)
            observed[tag] = (before_watch, after_watch)
            if rank in edits:
                assert observed[tag] == (True, True)
        if from_even_six:
            rosters = lost_rosters(world.state, after.state, row)
            if len(rosters) > 1:
                old_losses[str(rank)] = sorted(map(len, rosters))
            if not edits and rank < indices["redeem"]:
                if rank in watch_events:
                    tag, _ = watch_events[rank]
                    parted = frozenset(case["source_groups"][int(tag[1]) - 1][4:])
                    assert len(rosters) == 2 and parted in rosters and observed[tag] == (True, False)
                    factor(d, next_truth, parted, {1})
                else:
                    assert len(rosters) <= 1
        if rank in settle_ranks:
            factor(d, next_truth, row.fresh, {2, 4})
            settlements[str(rank)] = row.fresh
        if rank in cut_events:
            tag = cut_events[rank]
            retired_guard = tag.startswith("retire")
            mark = issues["redeem"] if retired_guard else row.fresh
            predicted_odd = shares_receiver and (tag == "redeem" or case["retirement"] != "separate")
            if tag == "redeem_again":
                assert set(issues["redeem"]).isdisjoint(next_truth[1])
            if tag == "retire_sources":
                all_source_names = set().union(*case["source_groups"])
                assert all_source_names.isdisjoint(next_truth[1])
            if include_draws:
                menu = complete_draw_menu(d, next_truth, after, mark, case["tagged_outside"])
                menu["parities_with_full_mixed_section"] = full_sectors(d, next_truth, mark)
                assert menu["parities_with_full_mixed_section"] == ([0, 1] if predicted_odd else [0])
                assert bool(menu["event_global"]) == bool(menu["tagged_global"]) == predicted_odd
                menu["exact_independent_even_factor"] = not predicted_odd
                if not predicted_odd:
                    factor(d, next_truth, mark, {2, 4})
                if predicted_odd and tag == "redeem":
                    menu.update(guard_check(d, next_truth, after, case["source_groups"][-1][:2], mark))
                if predicted_odd and retired_guard:
                    menu.update(after_retirement(d, next_truth, after, mark, issues["retire_one"]))
                menu["named_probability_from_seed"] = prod(step["global_probability"] for step in prices)
                menu["named_probability_from_even_six_given_family_draws"] = prod(
                    step["family_probability"] for step in prices[OFFSET:])
                menus[tag] = menu
        if rank >= terminal - 1:
            comparisons[rank] = (freeze(d, next_truth), after.world_description(),
                                 frozenset(part.names for part in after.state.parts))
        if rank in edits:
            following = rows[rank]
            first_retirement = (following.x, following.y)
            assert set(first_retirement) <= set(row.fresh)
            shifted[str(rank)] = {"rival_pair": (row.x, row.y), "first_consumed_issue_labels": first_retirement,
                                  "first_missing_if_literally_omitted": rank + 1}
        truth = next_truth
        world = after
        if len(d.nodes) > 25000:
            d, truth = thaw(freeze(d, truth))
    return {"watches_pre_and_post": observed, "old_loss_sizes_by_rank": old_losses, "earlier_even_replacements": settlements,
            "changes": shifted, "draws_after": menus, "all_draw_prices": prices}, comparisons


WATCH_SAVES = {
    "same": {"actual": set(), "first": {"e1", "e5"}, "fourth": {"e4", "e5"},
             "both": {"e1", "e4", "e5", "cross"}},
    "different": {"actual": set(), "first": {"e1", "e3"}, "fourth": {"e4", "e5"},
                  "both": {"e1", "e3", "e4", "e5"}},
}


def mapped_matching(snapshot, control, redeem_pair):
    """Match the two whole legal menus before the common final redemption."""
    left, _, left_parts = snapshot
    right, _, right_parts = control
    left_names, right_names = left[-1], right[-1]
    source, = left_names - right_names
    target, = right_names - left_names
    replace = {source: target}
    assert set(redeem_pair) <= left_names & right_names
    assert frozenset(frozenset(replace.get(name, name) for name in part) for part in left_parts) == right_parts
    assert {source, target}.isdisjoint(redeem_pair)
    assert sorted(map(len, left_parts)) == [2, 6, 6, 6, 6, 24, 230]

    # Compare the complete projected relation using the same map, including any
    # change in variable order caused by renaming the one different label.
    diagram, right_truth = thaw(right)
    old_root, old_nodes, _ = left

    @cache
    def transport(node):
        if node <= 1:
            return node
        name, left_child, right_child = old_nodes[node]
        name = replace.get(name, name)
        bit = diagram.node(name, 0, 1)
        when_zero = diagram.and_(diagram.negate(bit), transport(left_child))
        when_one = diagram.and_(bit, transport(right_child))
        return diagram.negate(diagram.and_(diagram.negate(when_zero), diagram.negate(when_one)))

    transported = transport(old_root)
    assert transported != right_truth[0]
    return {"pre_redemption_legal_menus_match": True, "pre_redemption_full_relations_match_under_that_map": False,
            "swap_available_label": (source, target), "every_other_label_fixed": True,
            "part_sizes": sorted(map(len, left_parts)), "common_payment": redeem_pair}


def run(pilot, balance):
    evidence = {}
    common = None
    joint_control = None
    for kind in ("same",) if pilot else ASSIGNMENTS:
        case = make_tape(kind, balance)
        parents = case["parents"]
        assert shape_stats(parents, "e5")["ancestors"] == 4
        assert Counter(map(len, parents.values())) == {0: 2, 1: 2, 2: 1}
        results = {"parents": parents, "shape": rooted_shape(parents, "e5"), "global_ranks": case["indices"],
                   "physical_source_groups": case["source_groups"], "physical_watches": case["watches"],
                   "second_replacement_watch": case["second_watch"], "physical_spares": case["spare_groups"],
                   "lanes": {}}
        for mode, edits in MODES.items():
            if pilot and mode not in ("actual", "both"):
                continue
            lane, match = run_lane(case, edits)
            saved = {tag for tag, outcome in lane["watches_pre_and_post"].items() if outcome == (True, True)}
            assert saved == WATCH_SAVES[kind][mode], (kind, mode, saved)
            assert all(before for before, _ in lane["watches_pre_and_post"].values())
            if mode == "actual":
                price_profile = tuple((step["paying_part"], step["eligible"]) for step in lane["all_draw_prices"])
                if common is None:
                    common = match, price_profile
                else:
                    assert common == (match, price_profile)
            if mode == "both" and balance:
                rank = case["indices"]["redeem"]
                if joint_control is None:
                    joint_control = match[rank - 1]
                else:
                    row = case["rows"][rank - 1]
                    evidence["matched_before_redemption"] = mapped_matching(joint_control, match[rank - 1],
                                                                            (row.x, row.y))
            results["lanes"][mode] = lane
        if not pilot and not balance:
            results["remaining_clean_links"] = []
            for tag, sources in parents.items():
                for source in sources:
                    if source in ("e2", "e3"):
                        row_number = case["indices"][tag]
                        control, _ = run_lane(case, (int(source[1]),), stop=row_number, include_draws=False)
                        assert control["watches_pre_and_post"][tag] == (True, True)
                        results["remaining_clean_links"].append({"source": source, "target": tag,
                                                                 "fixed_named_rival_saves_target": True})
        evidence[kind] = results
    if not pilot:
        assert evidence["same"]["shape"] != evidence["different"]["shape"]
        if not balance:
            case = make_tape("same")
            negative, _ = run_lane(case, (1, 4), keep_fourth_reception=True)
            assert negative["watches_pre_and_post"]["e5"] == (True, True)
            evidence["named_negative_control"] = negative
    return {"seed_prefix_paid_pairs": E_PREFIX, "identical_full_actual_present_from_global_cut": 60 if not pilot else None,
            "panel": evidence, "pilot": pilot, "earlier_pair_redemptions": balance}


def run_turnover(pilot):
    evidence = {}
    for retirement in ("together", "separate"):
        arms = {}
        other = None
        for kind in ("same",) if pilot else ASSIGNMENTS:
            case = make_tape(kind, balance=True, retire=retirement)
            lane, cuts = run_lane(case, (1, 4))
            saved = {tag for tag, outcome in lane["watches_pre_and_post"].items() if outcome == (True, True)}
            expected = WATCH_SAVES[kind]["both"] - ({"cross"} if retirement == "separate" else set())
            assert saved == expected
            arms[kind] = lane
            if other is None:
                other = case, cuts
            else:
                earlier, earlier_cuts = other
                end = case["indices"]["retire_sources"]
                assert cuts[end][0][-1] == earlier_cuts[end][0][-1]
                if retirement == "separate":
                    first = case["indices"]["retire_one"]
                    assert all(cuts[rank] == earlier_cuts[rank] for rank in range(first, len(case["rows"]) + 1))
                    evidence["literal_identity_from_first_separate_use"] = first
                for rank in range(case["indices"]["retire_one"], len(case["rows"]) + 1):
                    left_row = earlier["rows"][rank - 1]
                    right_row = case["rows"][rank - 1]
                    mapped = tuple(case["restored"][0] if n == earlier["restored"][0] else n
                                   for n in (left_row.x, left_row.y))
                    assert mapped == (right_row.x, right_row.y) and left_row.fresh == right_row.fresh
        evidence[retirement] = arms
    return {"panel": evidence, "pilot": pilot, "seed_prefix_paid_pairs": E_PREFIX}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--balanced", action="store_true")
    parser.add_argument("--turnover", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = run_turnover(args.pilot) if args.turnover else run(args.pilot, args.balanced)
    encoded = json.dumps(report, indent=2, default=str) + "\n"
    if args.output:
        args.output.write_text(encoded)
    else:
        print(encoded, end="")


if __name__ == "__main__":
    main()
