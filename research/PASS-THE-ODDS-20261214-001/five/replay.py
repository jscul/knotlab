"""Replay the frozen five-intervening-payment test and change only its first pair."""

import argparse
from collections import Counter
from fractions import Fraction
from itertools import combinations
import json
from pathlib import Path
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "RENEWED-USE-20261214-001/census"))
from count import can_meet, entrance, issue, loss_count, pay


RESERVE = frozenset(range(27, 33))
FIRST = (35, 36)
SECOND = (18, 81)
RIVAL_SECOND = (18, 27)
INTERVENING = ((41, 51), (42, 52), (46, 53), (47, 54), (48, 82))
LAST = (75, 87)
RIVAL_LAST = (27, 75)
WATCH = (6, 19)
END = 8
PROTECTED_GROUPS = ((41, 42, 43, 44), (46, 47, 48, 49, 50), (51, 52, 53, 54, 55, 56))


def pair_state(world, pair):
    if not set(pair) <= world.where.keys():
        return "missing"
    return "offered" if can_meet(world, pair) else "refused"


def observe(world, pair, draw):
    """Attempt a specified pair and charge its own weight in the whole state."""
    state = pair_state(world, pair)
    before = pair_state(world, WATCH)
    if state != "offered":
        return None, {"pair": pair, "draw": draw, "status": state, "watch_before": before,
                      "missing": sorted(set(pair) - world.where.keys())}
    size = len(world.parts[world.where[pair[0]]].names)
    eligible = len(world.where)
    assert eligible == 56 + 4 * (draw - 1)
    weight = Fraction(2, eligible * (size - 1))
    after, old_survivors = pay(world, pair, issue(12 + draw))
    return after, {"pair": pair, "draw": draw, "status": "paid", "eligible": eligible,
                   "serving_size": size, "weight": weight, "watch_before": before,
                   "watch_after": pair_state(after, WATCH), "separated_meetings": loss_count(old_survivors),
                   "part_sizes_after": sorted(len(part.names) for part in after.parts.values())}


def ending(steps):
    """Classify the actual specified last payment independently of entry and rivals."""
    last = steps[-1]
    if last["status"] != "paid":
        return f"draw_{last['draw']}_{last['status']}"
    assert len(steps) == END
    if last["watch_before"] == "missing":
        return "watch_missing"
    if last["watch_before"] == "refused":
        first_loss = next(step["draw"] for step in steps if step["watch_after"] == "refused")
        return f"watch_lost_at_draw_{first_loss}"
    return "watch_kept" if last["watch_after"] == "offered" else "watch_newly_lost"


def trace(mid, first_receipt, second, rivals=False):
    world = mid
    steps = [first_receipt]
    weight = first_receipt["weight"]
    alternatives = {}
    for draw, pair in enumerate((second, *INTERVENING, LAST), 2):
        if rivals and draw in (2, END):
            _, comparison = observe(world, RIVAL_SECOND if draw == 2 else RIVAL_LAST, draw)
            alternatives["second" if draw == 2 else "last"] = comparison
        world, step = observe(world, pair, draw)
        steps.append(step)
        if world is None:
            break
        weight *= step["weight"]
    return {"steps": steps, "outcome": ending(steps), "last_paid": world is not None,
            "named_weight": weight if world is not None else Fraction(0), "paid_prefix_weight": weight,
            **({"older_comparisons": alternatives} if rivals else {})}


def no_old_loss(record):
    return record is not None and record["status"] == "paid" and record["separated_meetings"] == 0


def first_barrier(actual, changed, first_whole, reserve_intact):
    """Chronological first failure of the required strong comparison for an alternative."""
    if not first_whole:
        return "draw_1_not_whole"
    if not reserve_intact:
        return "draw_1_spent_reserve"
    for step in actual["steps"]:
        draw = step["draw"]
        if step["status"] != "paid":
            return f"draw_{draw}_{step['status']}"
        if step["watch_after"] == "missing":
            return f"draw_{draw}_watch_missing"
        if draw < END and step["watch_after"] == "refused":
            return f"draw_{draw}_watch_lost_early"
        if draw == 2 and step["separated_meetings"]:
            return "draw_2_still_separates"
    if actual["outcome"] == "watch_kept":
        return "draw_8_watch_kept"
    assert actual["outcome"] == "watch_newly_lost"
    if not no_old_loss(actual["older_comparisons"].get("last")):
        return "last_older_control_failed"
    if not no_old_loss(actual["older_comparisons"].get("second")):
        return "second_older_control_failed"
    if changed["outcome"] != "watch_kept":
        return "changed_second_" + changed["outcome"]
    return "strong_shortcut"


def compare(start, first):
    middle, first_receipt = observe(start, first, 1)
    assert middle is not None
    actual = trace(middle, first_receipt, SECOND, rivals=True)
    changed = trace(middle, first_receipt, RIVAL_SECOND)
    first_whole = len(middle.parts) == 1
    reserve_intact = RESERVE <= middle.where.keys()
    second_no_loss = no_old_loss(actual["steps"][1])
    weak_unrestricted = second_no_loss and actual["outcome"] == "watch_newly_lost"
    weak = first_whole and weak_unrestricted
    strong_last_controls = (weak and reserve_intact and no_old_loss(actual["older_comparisons"].get("last"))
                            and changed["outcome"] == "watch_kept")
    strong = strong_last_controls and no_old_loss(actual["older_comparisons"].get("second"))
    barrier = first_barrier(actual, changed, first_whole, reserve_intact)
    assert strong == (barrier == "strong_shortcut")
    return {"first": first, "first_whole": first_whole, "reserve_intact": reserve_intact,
            "second_no_loss": second_no_loss, "weak_ignoring_entry": weak_unrestricted, "weak": weak,
            "weak_with_intact_reserve": weak and reserve_intact, "strong_last_controls": strong_last_controls,
            "strong": strong, "first_strong_barrier": barrier, "actual": actual, "changed_second": changed}


def baseline_check(row):
    actual = row["actual"]
    assert row["first_whole"] and row["reserve_intact"] and not row["second_no_loss"]
    assert actual["outcome"] == "watch_newly_lost" and actual["last_paid"]
    assert all(no_old_loss(comparison) for comparison in actual["older_comparisons"].values())
    assert row["changed_second"]["outcome"] == "watch_kept" and row["changed_second"]["last_paid"]


def summarize(rows):
    count_actual = Counter(row["actual"]["outcome"] for row in rows)
    count_changed = Counter(row["changed_second"]["outcome"] for row in rows)
    barrier = Counter(row["first_strong_barrier"] for row in rows)
    qualifying_entry = [r for r in rows if r["first_whole"] and r["reserve_intact"]]
    no_second_loss = [r for r in qualifying_entry if r["second_no_loss"]]
    shortened = [r for r in no_second_loss if r["actual"]["last_paid"]]
    complete = [r for r in qualifying_entry if r["actual"]["last_paid"]]
    nested = {"qualifying_entry": len(qualifying_entry), "qualifying_entry_no_second_loss": len(no_second_loss),
              "qualifying_entry_complete_actual": len(complete),
              "qualifying_entry_no_second_loss_complete_actual": len(shortened),
              "no_second_loss_outcomes": Counter(r["actual"]["outcome"] for r in no_second_loss),
              "complete_entry_outcomes": Counter(r["actual"]["outcome"] for r in complete),
              "no_second_loss_complete_outcomes": Counter(r["actual"]["outcome"] for r in shortened),
              "qualifying_entry_restorations": [r["first"] for r in complete if r["actual"]["outcome"] == "watch_kept"]}
    return {"first_pairs_examined": len(rows), "first_strong_barrier": barrier,
            "actual_replay_outcomes": count_actual, "changed_second_replay_outcomes": count_changed, **nested,
            "shortcuts": {k: [r["first"] for r in rows if r[k]] for k in (
                "strong", "strong_last_controls", "weak_with_intact_reserve", "weak", "weak_ignoring_entry")}}


def replay(pilot):
    opening, start, groups, reserve = entrance("00")
    assert set(reserve) == RESERVE
    assert all(group in groups.values() for group in PROTECTED_GROUPS)
    first_pairs = list(combinations(sorted(start.where), 2))
    assert len(first_pairs) == 1540
    baseline = compare(start, FIRST)
    baseline_check(baseline)
    if pilot:
        first_pairs = [(35, 43), (35, 49), (35, 55), (43, 44), (49, 50), (55, 56),
                       (59, 60), (35, 76), (70, 71), (6, 70), (27, 71)][:pilot]
    rows = []
    for first in first_pairs:
        if first == FIRST:
            continue
        case = compare(start, first)
        rows.append(case)
        if not pilot and case["strong"]:
            break
    return {"pilot": pilot, "entrance": "00", "opening": opening, "watch": WATCH, "reserve": sorted(RESERVE),
            "fixed_later_payments": (SECOND, *INTERVENING, LAST), "protected_groups": PROTECTED_GROUPS,
            "remaining_originals_by_group": [sorted(set(g) - {n for pair in INTERVENING for n in pair})
                                             for g in PROTECTED_GROUPS],
            "baseline": baseline, "first_pair_total": len(rows) + 1,
            "all_first_pairs_examined": len(rows) + 1 == 1540,
            "summary": summarize(rows), "alternatives": rows}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", type=int, default=0)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    start = perf_counter()
    record = replay(args.pilot)
    print(json.dumps(record["summary"], default=str))
    print(f"{record['first_pair_total']} first pairs counting the baseline, {perf_counter() - start:.3f} s")
    if args.output:
        args.output.write_text(json.dumps(record, default=str, separators=(",", ":")) + "\n")
