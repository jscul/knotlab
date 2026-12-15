"""Literal and all-rival checks of the two named past records."""

from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction
from itertools import combinations
import json
from math import prod
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "OLDER-CAUSES-20261215-001/menus"))
from replay import Diagram, Replay, Row, SEED, factor, literal_play, names_mask, pair_weight
from replay import reverse_payment
from retired_guard import check_actual_parts, native_lost
from study import Numbering


PHYSICAL_OFFSET = 38
E_PREFIX = ((1, 2), (3, 9), (4, 10), (5, 11), (6, 12), (7, 8))
PREPARE = ((1, 2), (3, 7), (8, 13), (9, 14), (19, 25), (20, 26), (21, 27),
           (31, 37), (32, 38), (33, 39))
PANEL_SUFFIXES = {
    "clean": (((44, 61), (45, 62), (46, 63)), (47, 64)),
    "intact_U_leaves": (((44, 61), (45, 46), (47, 62)), (85, 63)),
    "old_pair_leaves_at_U_first_use": (((44, 61), (45, 46), (85, 62)), (47, 63)),
    "old_pair_leaves_after_U_first_use": (((44, 45), (79, 61), (46, 62)), (47, 63)),
}


def physical(local):
    return tuple(n + PHYSICAL_OFFSET for n in local)


def rows_for(local_pairs):
    numbers = Numbering()
    for pair in E_PREFIX:
        numbers.pay(*pair)
    assert numbers.tape[-1].fresh == physical(range(1, 7))
    for pair in local_pairs:
        numbers.pay(*physical(pair))
    return tuple(numbers.tape)


def make_switch(panel, high, spent):
    suffix, watch = PANEL_SUFFIXES[panel]
    first = ((10, 43), (55, 49)) if high else ((10, 49), (55, 43))
    retirement = ()
    if spent:
        retirement = ((67, 73), (68, 74), (69, 75), (70, 76), (71, 72))
        suffix = tuple(tuple(n + 30 if n >= 79 else n for n in pair) for pair in suffix)
        watch = tuple(n + 30 if n >= 79 else n for n in watch)
    return PREPARE + first + retirement + suffix, watch


def make_same_watch(k):
    tape = list(PREPARE)
    e_watches = {}
    no_losses = set(range(1, 14))

    def pay(x, y):
        start = 7 + 6 * len(tape)
        tape.append((x, y))
        return tuple(range(start, start + 6))

    pay(43, 49)
    pay(44, 50)
    u = pay(45, 46)
    assert u[0] == 79
    y = pay(10, 55)
    e_watches[len(tape)] = (11, 56)
    for _ in range(k - 1):
        a, b, _ = (pay(*y[i:i + 2]) for i in (0, 2, 4))
        d = pay(a[0], b[0])
        for x, z in ((d[0], a[1]), (d[1], b[1]), (d[2], a[2])):
            pay(x, z)
            no_losses.add(len(tape))
        y = pay(d[3], b[2])
        e_watches[len(tape)] = (d[4], b[3])
    a, _, _ = (pay(*y[i:i + 2]) for i in (0, 2, 4))
    pay(47, 61)
    assert len(tape) == 8 * k + 10
    return tuple(tape), e_watches, (u[0], a[0]), no_losses


def meets(state, pair):
    part = state.part_of(pair[0])
    return part is not None and part is state.part_of(pair[1])


def part_rosters(world):
    return frozenset(part.names for part in world.state.parts)


def actual(local_pairs, diagram):
    tape = rows_for(local_pairs)
    worlds = [Replay.start()]
    truths = [(diagram.primitive(SEED), frozenset(SEED))]
    losses = []
    prices = []
    for i, row in enumerate(tape):
        before = worlds[-1]
        after = before.pay(row)
        worlds.append(after)
        compared = literal_play(diagram, *truths[-1], (row,))
        truths.append(compared)
        losses.append(native_lost(before, after, row))
        n = len(truths[-2][1])
        s = len(before.state.part_of(row.x))
        full_price = pair_weight(before.state, (row.x, row.y))
        assert full_price == Fraction(2, n * (s - 1))
        local_n = 6 + 4 * (i - len(E_PREFIX))
        family_price = Fraction(2, local_n * (s - 1)) if i >= len(E_PREFIX) else None
        prices.append({"part_size": s, "system_size": n, "system_price": full_price,
                       "family_size": local_n if family_price else None, "family_price": family_price})
    factor(diagram, truths[len(E_PREFIX)], physical(range(1, 7)), {2, 4})
    return tape, worlds, truths, losses, prices


def watches_at(diagram, truths, worlds, watch, birth):
    results = tuple(diagram.meet(truths[j][0], watch) for j in (birth - 1, birth))
    assert results == tuple(meets(worlds[j].state, watch) for j in (birth - 1, birth))
    return results


def compare_rival(diagram, run, source, pair, source_watch, target_watch, saves, source_spent, redemption=False):
    tape, worlds, truths, losses, _ = run
    target = len(tape)
    source += len(E_PREFIX)
    earlier = tuple(sorted(physical(source_watch)))
    later = tuple(sorted(physical(target_watch)))
    assert earlier in losses[source - 1] and later in losses[target - 1]
    assert watches_at(diagram, truths, worlds, earlier, source) == (True, False)
    assert watches_at(diagram, truths, worlds, later, target) == (True, False)
    truth, world = truths[source - 1], worlds[source - 1]
    old = tape[source - 1]
    replacement = Row(*physical(pair), old.fresh, old.fresh_mask)
    assert diagram.meet(truth[0], (replacement.x, replacement.y))
    rows = (replacement, *tape[source:])
    for index, row in enumerate(rows, source):
        before = truth
        truth = literal_play(diagram, *truth, (row,))
        world = world.pay(row)
        if index in (source, target):
            reverse_payment(diagram, before, truth, row)
        if index == source:
            assert diagram.meet(truth[0], earlier) and meets(world.state, earlier)
        if redemption and (row.x, row.y) == old.fresh[4:]:
            factor(diagram, truth, row.fresh, {2, 4})
        if index == target:
            assert diagram.meet(before[0], later)
            remaining = set(old.fresh).intersection(before[1])
            assert remaining == (set() if source_spent else set(old.fresh))
            assert diagram.meet(truth[0], later) == saves == meets(world.state, later)
    return {"source": source - len(E_PREFIX), "rival": pair, "own_watch": source_watch,
            "final_watch": target_watch, "legal_through_target": True, "preserves_own_watch": True,
            "target_offered_before": True, "target_offered_after": saves}


def scan_earlier(run, local_targets, limit=None):
    tape, worlds, _, losses, _ = run
    offset = len(E_PREFIX)
    targets = {i + offset: tuple(sorted(physical(watch))) for i, watch in local_targets.items()}
    horizon = max(targets)
    result = {t: [] for t in targets}
    for birth, actual_losses in enumerate(losses[:horizon - 1], 1):
        if not actual_losses:
            continue
        watch_targets = {t: fixed for t, fixed in targets.items() if birth < t}
        if not watch_targets:
            continue
        before = worlds[birth - 1].state
        actual_row = tape[birth - 1]
        actual_payers = tuple(sorted((actual_row.x, actual_row.y)))
        paying = before.part_of(actual_row.x)
        counts = {t: Counter() for t in watch_targets}
        first = {}
        trials = 0
        for pair in combinations(sorted(paying.names), 2):
            if pair == actual_payers:
                continue
            if limit is not None and trials == limit:
                break
            trials += 1
            assert meets(before, pair)
            state = before.copy()
            Row(*pair, actual_row.fresh, actual_row.fresh_mask).pay(state)
            source_saved = any(meets(state, watch) for watch in actual_losses)
            for step in range(birth + 1, horizon + 1):
                row = tape[step - 1]
                if not meets(state, (row.x, row.y)):
                    missing = any(state.part_of(n) is None for n in (row.x, row.y))
                    for t in watch_targets:
                        if t >= step:
                            counts[t]["missing_input" if missing else "refused"] += 1
                    break
                if step in watch_targets:
                    candidates = [watch for watch in losses[step - 1] if meets(state, watch)]
                    fixed_present = all(state.part_of(n) is not None for n in watch_targets[step])
                    fixed_pre = meets(state, watch_targets[step])
                row.pay(state)
                if step in watch_targets:
                    counter = counts[step]
                    counter["complete"] += 1
                    saved = next((watch for watch in candidates if meets(state, watch)), None)
                    if saved:
                        counter["some_target_watch_saved"] += 1
                        if source_saved:
                            counter["both_source_and_some_target_saved"] += 1
                        first.setdefault(step, {"physical_rival": pair, "physical_restored_watch": saved})
                    if not fixed_present:
                        counter["fixed_watch_missing"] += 1
                    elif not fixed_pre:
                        counter["fixed_watch_already_refused"] += 1
                    elif meets(state, watch_targets[step]):
                        counter["fixed_target_watch_saved"] += 1
                    else:
                        counter["fixed_watch_lost_at_target"] += 1
        for t, counts_at_t in counts.items():
            assert sum(counts_at_t[k] for k in ("complete", "missing_input", "refused")) == trials
            if limit is None:
                assert trials == len(paying) * (len(paying) - 1) // 2 - 1
            result[t].append({
                "source_global_birth": birth, "source_local_birth": birth - offset if birth > offset else None,
                "source_old_meetings_lost": len(actual_losses), "source_part_size": len(paying),
                "alternatives_checked": trials, "counts": counts_at_t, "first_restoration": first.get(t),
            })
    return {local: result[local + offset] for local in local_targets}


def check_loss_free(diagram, run, local_births):
    _, worlds, truths, losses, _ = run
    for i in sorted(local_births):
        birth = i + len(E_PREFIX)
        assert not losses[birth - 1], (i, losses[birth - 1])
        for at in (birth - 1, birth):
            check_actual_parts(diagram, truths[at], worlds[at])


def loss_summary(run):
    return [
        {"global_birth": i, "local_birth": i - len(E_PREFIX) if i > len(E_PREFIX) else None,
         "old_meetings_lost": len(watches)}
        for i, watches in enumerate(run[3], 1) if watches
    ]


def selected_sources(summary):
    return [
        row["source_local_birth"] if row["source_local_birth"] is not None else f"seed-{row['source_global_birth']}"
        for row in summary if row["counts"]["some_target_watch_saved"]
    ]


def verify_termination(diagram, run, local_factor, weights):
    _, worlds, truth, losses, _ = run
    names = physical(local_factor)
    factor(diagram, truth[-1], names, weights)
    assert all(set(names).intersection(pair) for pair in losses[-1])
    assert worlds[-1].state.part_of(names[0]).names == frozenset(names)


def own_pair(run, source, anchor):
    birth = source + len(E_PREFIX)
    pair = physical((anchor, anchor + 1))
    assert run[1][birth].state.part_of(pair[0]).names == frozenset(pair)
    assert all(set(pair).intersection(watch) for watch in run[3][birth - 1])


def check_same_watch(k, pilot=False):
    d = Diagram()
    local, e_watches, final_watch, no_losses = make_same_watch(k)
    run = actual(local, d)
    check_loss_free(d, run, no_losses)
    verify_termination(d, run, tuple(range(79, 85)), {2, 4})
    fixed = []
    for source, source_watch in e_watches.items():
        own_pair(run, source, source_watch[0])
        fixed.append(compare_rival(d, run, source, (80, 81), source_watch, final_watch, True, True))
    targets = {**e_watches, len(local): final_watch}
    audit = scan_earlier(run, targets, 80 if pilot else None)
    parents = {t: selected_sources(counts) for t, counts in audit.items()}
    if not pilot:
        assert all(not parents[t] for t in e_watches), parents
        assert set(e_watches).issubset(parents[len(local)]), parents
    return {
        "local_pairs": local, "fixed_rival_checks": fixed, "targets": targets, "loss_free_local_births_checked": sorted(no_losses),
        "actual_losses": loss_summary(run), "native_rival_audit": audit, "incoming_sources": parents,
        "family_price": prod(v["family_price"] for v in run[4][len(E_PREFIX):]),
        "seed_price": prod(v["system_price"] for v in run[4]),
        "guard_release": {"local_names": list(range(79, 85)), "size": 6, "parity": 0},
    }


def check_switch(panel, spent, pilot=False):
    d = Diagram()
    high, watch = make_switch(panel, True, spent)
    low, low_watch = make_switch(panel, False, spent)
    assert watch == low_watch
    high_run, low_run = actual(high, d), actual(low, d)
    offset = len(E_PREFIX)
    assert high_run[2][offset + 11] != low_run[2][offset + 11]
    same_cuts = range(offset + 12, len(high_run[2]))
    for cut in same_cuts:
        assert high_run[2][cut] == low_run[2][cut]
        assert part_rosters(high_run[1][cut]) == part_rosters(low_run[1][cut])
    assert high_run[4] == low_run[4]
    steps = high_run[4][offset:]
    for i, v in enumerate(steps):
        n = 6 + 4 * i
        expected_size = n if i <= 10 else (n - 2 if not spent or i <= 15 else (2 if i == 16 else n - 10))
        assert v["part_size"] == expected_size
        assert v["family_price"] == Fraction(2, n * (expected_size - 1))
    # The only possible extra loss is the common fourth Y--Z cross.
    expected_free = set(range(1, len(high))).difference((11, 16) if spent else (11,))
    check_loss_free(d, high_run, expected_free)
    check_loss_free(d, low_run, expected_free.intersection(range(1, 13)))
    assert all(not low_run[3][offset + i - 1] for i in expected_free)
    if spent:
        redeemed = high_run[0][offset + 16].fresh
        for run in (high_run, low_run):
            factor(d, run[2][offset + 17], redeemed, {2, 4})
    own_pair(high_run, 11, 11)
    own_pair(low_run, 11, 11)
    if panel == "intact_U_leaves":
        first_u = 85 + (30 if spent else 0)
        final = tuple(range(first_u, first_u + 6))
        weights = {2, 4}
    else:
        final = (47, 48)
        weights = {1}
    verify_termination(d, high_run, final, weights)
    verify_termination(d, low_run, final, weights)
    rival_high = compare_rival(d, high_run, 11, (56, 50), (11, 57), watch, True, spent, spent)
    rival_low = compare_rival(d, low_run, 11, (56, 50), (11, 57), watch, False, spent, spent)
    targets = {11: (11, 57), len(high): watch}
    result = {}
    for key, run, named in (("positive", high_run, rival_high), ("control", low_run, rival_low)):
        audit = scan_earlier(run, targets, 80 if pilot else None)
        parents = {t: selected_sources(counts) for t, counts in audit.items()}
        if not pilot:
            assert parents[11] == []
            assert parents[len(high)] == ([11] if key == "positive" else []), (panel, spent, parents)
        result[key] = {
            "local_pairs": high if key == "positive" else low, "fixed_rival_check": named,
            "actual_losses": loss_summary(run), "native_rival_audit": audit, "incoming_sources": parents,
        }
    return {
        **result, "loss_free_local_births_checked": sorted(expected_free),
        "equal_by_identity_after_local_births": [i - offset for i in same_cuts],
        "family_step_prices": steps, "family_price": prod(v["family_price"] for v in steps),
        "seed_price": prod(v["system_price"] for v in high_run[4]),
        "target_factor_local_names": final, "target_old_meetings_lost": len(high_run[3][-1]),
    }


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("--pilot", action="store_true")
    p.add_argument("--output", type=Path)
    args = p.parse_args()
    counts = (1,) if args.pilot else (1, 2, 3)
    panels = ("clean",) if args.pilot else tuple(PANEL_SUFFIXES)
    spendings = (False,) if args.pilot else (False, True)
    result = {
        "physical_seed_prefix": E_PREFIX,
        "map_local_to_physical_add": PHYSICAL_OFFSET,
        "same_watch": {k: check_same_watch(k, args.pilot) for k in counts},
        "switches": {
            panel: {("fully_spent" if spent else "untouched"): check_switch(panel, spent, args.pilot)
                    for spent in spendings} for panel in panels
        },
    }
    text = json.dumps(result, indent=2, default=str) + "\n"
    if args.output:
        args.output.write_text(text)
    else:
        print(text, end="")


if __name__ == "__main__":
    main()
