"""Exact source-rival census for a ready guard after retiring all of W."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, combinations_with_replacement, product
import json
from math import comb, prod
from pathlib import Path

from replay import Diagram, Replay, Row, SEED, data, factor, literal_play, names_mask
from replay import ordinary_stock, pair_weight, reverse_payment


def issue(name):
    return (name - 9) // 6 if name >= 9 else -1


def fixture(first_outside):
    numbering, (ordinary, guard_source, helper, spare, delay, outside) = ordinary_stock(6)
    for slot in range(2):
        numbering.pay(guard_source[slot], helper[slot])
    u = numbering.pay(*guard_source[2:4])
    r = guard_source[4:]
    prefix = tuple(numbering.tape)
    w = numbering.pay(12, ordinary[0])
    e = numbering.tape[-1]
    suffix = []

    def pay(label, a, b):
        fresh = numbering.pay(a, b)
        suffix.append((label, numbering.tape[-1]))
        return fresh

    pay("redeem_X", 13, 14)
    pay("outside_wait", spare[1], delay[1])
    if first_outside:
        children = (
            pay("first_W_single", w[0], outside[0]),
            pay("first_W_double", w[1], w[2]),
            pay("second_W_double", w[3], w[4]),
            pay("last_W_single", w[5], outside[1]),
        )
    else:
        children = tuple(pay("W_double", *w[i:i + 2]) for i in (0, 2, 4))
    pay("guard_release", r[0], spare[0])
    return {
        "prefix": prefix, "source": e, "suffix": suffix, "U": u, "R": r, "W": w,
        "W_children": children, "fixed_rival": u[:2],
        "source_watch": (13, ordinary[1]), "target_watch": (u[2], children[0][0]),
        "quiet_rival": (spare[2], delay[2]),
        "first_outside": first_outside,
    }


def part_map(replay):
    return {name: part.names for part in replay.state.parts for name in part.names}


def native_lost(before, after, row):
    old, new = map(part_map, (before, after))
    survivors = sorted(set(old).difference((row.x, row.y)))
    return tuple(
        pair for pair in combinations(survivors, 2)
        if old[pair[0]] == old[pair[1]] and new[pair[0]] != new[pair[1]]
    )


def available_watches(diagram, truth, watches):
    """A queried pair represents all surviving pairs with the same issuers."""
    allowed, live = truth
    tested = {}
    offered = []
    for x, y in watches:
        if x not in live or y not in live:
            continue
        key = tuple(sorted((issue(x), issue(y))))
        if key not in tested:
            tested[key] = diagram.meet(allowed, (x, y))
        if tested[key]:
            offered.append((x, y))
    return tuple(offered)


def check_actual_parts(diagram, truth, replay):
    menu = part_map(replay)
    pairs = tuple(combinations(sorted(menu), 2))
    assert set(available_watches(diagram, truth, pairs)) == {
        (x, y) for x, y in pairs if menu[x] == menu[y]
    }


def actual_tape(case):
    d = Diagram()
    seed = d.primitive(SEED), frozenset(SEED)
    prefix = literal_play(d, *seed, case["prefix"])
    e = case["source"]
    before_e, preparation_price = Replay.start().play(case["prefix"])
    assert len(before_e.state.parts) == 1
    actual = before_e.pay(e)
    truth = literal_play(d, *prefix, (e,))
    source_lost = native_lost(before_e, actual, e)
    assert case["source_watch"] in source_lost
    check_actual_parts(d, prefix, before_e)
    check_actual_parts(d, truth, actual)
    reverse_payment(d, prefix, truth, e)
    source_price = pair_weight(before_e.state, (e.x, e.y))
    prices = []
    for name, row in case["suffix"]:
        new = actual.pay(row)
        new_truth = literal_play(d, *truth, (row,))
        reverse_payment(d, truth, new_truth, row)
        prices.append({
            "role": name, "row": data(row), "paying_size": len(actual.state.part_of(row.x)),
            "family_size": len(truth[1]), "pair_price": pair_weight(actual.state, (row.x, row.y))
        })
        if name == "guard_release":
            target_lost = native_lost(actual, new, row)
            assert case["target_watch"] in target_lost
            assert not set(case["W"]).intersection(truth[1])
            check_actual_parts(d, truth, actual)
            check_actual_parts(d, new_truth, new)
            factor(d, new_truth, case["U"], {2, 4})
            after_parts = tuple(sorted(map(len, new.state.parts)))
        actual, truth = new, new_truth
    continuation_price = prod(row["pair_price"] for row in prices)
    return {
        "live_at_source": tuple(sorted(prefix[1])), "source_watch_roster": source_lost,
        "target_watch_roster": target_lost, "step_prices": prices,
        "source_price": source_price, "after_target_part_sizes": after_parts,
        "named_price_after_source": continuation_price,
        "named_price_from_seed": preparation_price * source_price * continuation_price,
    }


def parity_tests(diagram, names):
    even, odd = 1, 0
    for name in sorted(names, reverse=True):
        even, odd = diagram.node(name, even, odd), diagram.node(name, odd, even)
    return even, odd


def check_fixed_sectors(diagram, truth, case):
    u, w = map(tuple, (case["U"][2:], sum(case["W_children"], ())))
    missing = diagram.negate(truth[0])
    sectors = [
        (i, j)
        for i, a in enumerate(parity_tests(diagram, u))
        for j, b in enumerate(parity_tests(diagram, w))
        if diagram.and_(missing, diagram.and_(a, b))
    ]
    assert sectors == [(0, 0), (1, 1)]
    return sectors


def candidate(case, comparison, payers, keep_details=False):
    d = Diagram()
    pre = literal_play(d, d.primitive(SEED), frozenset(SEED), case["prefix"])
    assert d.meet(pre[0], payers)
    fresh = case["source"].fresh
    changed = Row(*payers, fresh, names_mask(fresh))
    truth = literal_play(d, *pre, (changed,))
    source_saved = available_watches(d, truth, comparison["source_watch_roster"])
    result = {
        "source_watches_saved": len(source_saved),
        "fixed_source_watch_saved": case["source_watch"] in source_saved,
        "target_watches_saved": 0,
        "fixed_target_watch_saved": False,
    }
    for index, (role, row) in enumerate(case["suffix"], len(case["prefix"]) + 2):
        missing = tuple(sorted({row.x, row.y}.difference(truth[1])))
        legal = not missing and d.meet(truth[0], (row.x, row.y))
        if not legal:
            result.update({
                "status": "missing_input" if missing else "refused", "birth": index, "role": role,
                "missing_inputs": missing,
            })
            if role == "guard_release":
                available = available_watches(d, truth, (case["target_watch"],))
                result["fixed_target_watch_before"] = bool(available)
            return result
        later = literal_play(d, *truth, (row,))
        if role == "guard_release":
            earlier_watches = available_watches(d, truth, comparison["target_watch_roster"])
            saved = available_watches(d, later, earlier_watches)
            result.update({
                "status": "legal_through_target", "target_watches_saved": len(saved),
                "fixed_target_watch_before": case["target_watch"] in earlier_watches,
                "fixed_target_watch_saved": case["target_watch"] in saved,
            })
            if keep_details:
                reverse_payment(d, truth, later, row)
                result["named_target_watches_saved"] = saved
                if not case["first_outside"]:
                    result["U_tail_and_W_children_sectors"] = check_fixed_sectors(d, later, case)
        truth = later
    return result


def rival_classes(case, live):
    source = case["source"]
    pinned = {source.x, source.y, *case["source_watch"], *case["target_watch"]}
    pinned.update(name for _, row in case["suffix"] for name in (row.x, row.y))
    groups = defaultdict(list)
    for name in live:
        groups[(0, name) if name in pinned else (1, issue(name))].append(name)
    for a, b in combinations_with_replacement(groups.values(), 2):
        pairs = combinations(a, 2) if a == b else product(a, b)
        klass = tuple(tuple(sorted(pair)) for pair in pairs)
        if klass:
            yield klass


def run(first_outside, pilot=False):
    case = fixture(first_outside)
    comparison = actual_tape(case)
    source = case["source"]
    own = tuple(sorted((source.x, source.y)))
    if pilot:
        sample = (case["fixed_rival"], tuple(sorted(case["quiet_rival"])), (case["R"][1], case["U"][0]))
        return {
            "live_at_source": len(comparison["live_at_source"]),
            "representative_classes": sum(1 for _ in rival_classes(case, comparison["live_at_source"])),
            "sample": [
                {"pair": pair, **candidate(case, comparison, pair, pair == case["fixed_rival"])}
                for pair in sample
            ],
        }
    by_status = Counter()
    by_watch = Counter()
    by_failure = Counter()
    successful = []
    complete = []
    checked = 0
    fixed = None
    quiet = None
    for klass in rival_classes(case, comparison["live_at_source"]):
        representative = klass[0]
        if representative == own:
            assert len(klass) == 1
            continue
        checked += 1
        result = candidate(case, comparison, representative, case["fixed_rival"] in klass)
        count = len(klass)
        by_status[result["status"]] += count
        if result["status"] != "legal_through_target":
            by_failure[result["status"], result["birth"], result["role"]] += count
        else:
            complete.extend(klass)
        by_watch[
            result["source_watches_saved"], result["fixed_source_watch_saved"],
            result["target_watches_saved"], result["fixed_target_watch_saved"]
        ] += count
        if result["target_watches_saved"]:
            successful.append({"source_pairs": klass, **result})
        if case["fixed_rival"] in klass:
            assert representative == case["fixed_rival"]
            fixed = result
        if tuple(sorted(case["quiet_rival"])) in klass:
            quiet = result
    assert sum(by_status.values()) == comb(len(comparison["live_at_source"]), 2) - 1
    assert sum(by_watch.values()) == sum(by_status.values())
    assert fixed and quiet
    metadata = {k: case[k] for k in (
        "U", "R", "W", "source_watch", "target_watch", "W_children", "fixed_rival", "quiet_rival"
    )}
    metadata.update({
        "prefix": tuple(data(row) for row in case["prefix"]), "actual_source": data(source),
        "source_birth": len(case["prefix"]) + 1, "target_birth": len(case["prefix"]) + len(case["suffix"]) + 1,
    })
    if not first_outside:
        domain = 90 * 4 * 5
        metadata["including_any_retirement_slots_and_orders"] = {
            "histories": domain, "conditional_price": domain * comparison["named_price_after_source"]
        }
    return {
        **metadata, **comparison, "representative_classes_checked": checked,
        "rival_status": by_status, "fixed_rival_check": fixed, "quiet_rival_check": quiet,
        "failure_counts": [
            {"status": status, "birth": birth, "role": role, "rivals": n}
            for (status, birth, role), n in sorted(by_failure.items())
        ],
        "watch_counts": [
            {"source_watches_saved": m, "fixed_source_watch_saved": s,
             "target_watches_saved": n, "fixed_target_watch_saved": t, "rivals": count}
            for (m, s, n, t), count in sorted(by_watch.items())
        ],
        "complete_legal_source_rivals": sorted(complete),
        "source_rivals_saving_a_target_watch": successful,
    }


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = {
        "three_doubles": run(False, args.pilot),
        "outside_single_first": run(True, args.pilot),
    }
    formatted = json.dumps(result, indent=2, default=str) + "\n"
    if args.output:
        args.output.write_text(formatted)
    else:
        print(formatted, end="")


if __name__ == "__main__":
    main()
