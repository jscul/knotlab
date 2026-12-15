"""Cross-check the literal results with fully named physical part replays."""

from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction
from itertools import combinations, permutations
import json
from math import comb
from pathlib import Path

from replay import Replay, Row, names_mask, pair_weight
from retired_guard import fixture


def meets(state, pair):
    x, y = pair
    part = state.part_of(x)
    return part is not None and part is state.part_of(y)


def enumerate_names(case, expected, limit=None):
    before, _ = Replay.start().play(case["prefix"])
    state = before.state
    source = case["source"]
    live = sorted(name for part in state.parts for name in part.names)
    old_watches = tuple(map(tuple, expected["source_watch_roster"]))
    new_watches = tuple(map(tuple, expected["target_watch_roster"]))
    status = Counter()
    failures = Counter()
    watch_counts = Counter()
    complete = []
    examined = 0
    for payers in combinations(live, 2):
        if payers == tuple(sorted((source.x, source.y))):
            continue
        if limit is not None and examined == limit:
            return examined
        examined += 1
        assert meets(state, payers)
        changed = state.copy()
        Row(*payers, source.fresh, names_mask(source.fresh)).pay(changed)
        source_count = sum(meets(changed, pair) for pair in old_watches)
        source_kept = meets(changed, case["source_watch"])
        target_count = 0
        target_kept = False
        for birth, (role, row) in enumerate(case["suffix"], len(case["prefix"]) + 2):
            pair = (row.x, row.y)
            if not meets(changed, pair):
                name = "missing_input" if any(changed.part_of(a) is None for a in pair) else "refused"
                failures[name, birth, role] += 1
                break
            candidates = tuple(watch for watch in new_watches if meets(changed, watch)) if role == "guard_release" else ()
            row.pay(changed)
            if role == "guard_release":
                saved = tuple(watch for watch in candidates if meets(changed, watch))
                target_count = len(saved)
                target_kept = case["target_watch"] in saved
        else:
            name = "legal_through_target"
            complete.append(payers)
        status[name] += 1
        watch_counts[source_count, source_kept, target_count, target_kept] += 1
    assert status == expected["rival_status"]
    assert failures == {
        (v["status"], v["birth"], v["role"]): v["rivals"]
        for v in expected["failure_counts"]
    }
    assert watch_counts == {
        (v["source_watches_saved"], v["fixed_source_watch_saved"],
         v["target_watches_saved"], v["fixed_target_watch_saved"]): v["rivals"]
        for v in expected["watch_counts"]
    }
    assert complete == list(map(tuple, expected["complete_legal_source_rivals"]))
    assert examined == comb(len(live), 2) - 1
    return examined


def order_prices(case, expected):
    prefix, _ = Replay.start().play(case["prefix"])
    e = case["source"]
    alt = Row(*case["fixed_rival"], e.fresh, e.fresh_mask)
    actual, rival = (prefix.pay(row).state for row in (e, alt))
    _, target = case["suffix"][-1]
    rows = tuple(row for _, row in case["suffix"][:-1])
    orders = 0
    for order in permutations(rows):
        a, b = actual.copy(), rival.copy()
        price = Fraction(1)
        for row in (*order, target):
            if row == target:
                assert all(meets(state, case["target_watch"]) for state in (a, b))
            assert all(meets(state, (row.x, row.y)) for state in (a, b))
            price *= pair_weight(a, (row.x, row.y))
            row.pay(a)
            row.pay(b)
        assert not meets(a, case["target_watch"]) and meets(b, case["target_watch"])
        assert price == Fraction(expected["named_price_after_source"])
        orders += 1
    assert orders == 120
    physical_slots = comb(6, 2) * comb(4, 2) * comb(2, 2)
    order_classes = orders // 6
    exact = expected["including_any_retirement_slots_and_orders"]
    assert physical_slots * order_classes == exact["histories"]
    assert Fraction(exact["conditional_price"]) == exact["histories"] * Fraction(expected["named_price_after_source"])
    return orders


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    saved = json.loads(Path(__file__).with_name("retired_guard.json").read_text())
    for label, outside in (("three_doubles", False), ("outside_single_first", True)):
        case = fixture(outside)
        count = enumerate_names(case, saved[label], 50 if args.pilot else None)
        print(label, count, "named rivals")
        if not outside and not args.pilot:
            print(order_prices(case, saved[label]), "full physical order checks")


if __name__ == "__main__":
    main()
