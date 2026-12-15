"""Rebuild each tested physical prefix from its individual eight-name holders."""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
sys.path.insert(0, str(RESEARCH / "CHANGING-ODDS-20261214-001/review"))
from rebuild import closed_arms, origin, physical_parts, representatives, row


def move(rows, parts, pair):
    served = next((p for p in parts if set(pair) <= p), None)
    if served is None:
        return None
    after = rows + (row(len(rows), pair),)
    updated = physical_parts(after)
    loss = sum(bool(p & served) for p in updated) >= 2
    return after, updated, loss


def classes(names):
    groups = defaultdict(list)
    for x in sorted(names):
        groups[origin(x)].append(x)
    return list(groups.values())


def retained_pairs(pre, post, allowed):
    result = set()
    for old in pre:
        old = old.intersection(allowed)
        if len(old) < 2:
            continue
        indices = {x: j for j, group in enumerate(post) for x in old.intersection(group)}
        result.update((x, y) for x, y in combinations(sorted(indices), 2)
                      if indices[x] != indices[y])
    return result


def offered_pairs(parts, allowed):
    return {p for s in parts for p in combinations(sorted(s & allowed), 2)}


def first_controls(rows, before, reserve, first, second, third, watched):
    witnesses = {}
    older, = before
    prefix_counts = Counter()
    for fixed in first:
        for r in sorted(older.difference(first)):
            different = (fixed, r)
            if r in reserve:
                prefix_counts["used_comparison"] += 1
                continue
            if r in second or r in third:
                prefix_counts["later_input_spent"] += 1
                continue
            one = move(rows, before, different)
            two = move(one[0], one[1], second)
            if two is None:
                prefix_counts["second_unavailable"] += 1
                continue
            alt = move(two[0], two[1], third)
            if alt is None:
                prefix_counts["third_unavailable"] += 1
                continue
            old = set.union(*(set(s) for s in two[1]))
            prior = offered_pairs(two[1], old)
            lost = retained_pairs(two[1], alt[1], old)
            eligible = watched & prior
            if not eligible:
                prefix_counts["all_watches_spent_or_unavailable_before_third"] += 1
                if not alt[2] and "earlier_loss" not in witnesses:
                    surviving = {p for p in watched if set(p) <= old}
                    if surviving:
                        witnesses["earlier_loss"] = {"alternative": list(different),
                                                     "watch": min(surviving)}
                continue
            remaining = eligible & offered_pairs(alt[1], old)
            if remaining:
                prefix_counts["genuine_final_watch_restored"] += 1
                witnesses.setdefault("prevented", {"alternative": list(different),
                                                    "watch": min(remaining)})
            else:
                prefix_counts["every_common_offered_watch_lost_again"] += 1
            if not two[2] and eligible & lost:
                witnesses.setdefault("bypassed", {"alternative": list(different),
                                                   "watch": min(eligible & lost)})
    assert sum(prefix_counts.values()) == 2 * (len(older) - 2)
    other_last = 12 if origin(first[0]) in (5, 6) else 8
    protected = {origin(third[1])}
    other_group = next(g for g in classes(older)
                       if origin(g[0]) in (other_last - 1, other_last)
                       and origin(g[0]) not in protected and len(g) >= 5)
    different = tuple(other_group[:2])
    one = move(rows, before, different)
    two = move(one[0], one[1], second)
    three = move(two[0], two[1], third)
    assert len(one[1]) == 1 and not two[2]
    old = set.union(*(set(s) for s in two[1]))
    restored = watched & offered_pairs(two[1], old) & offered_pairs(three[1], old)
    assert restored and any(6 in pair for pair in restored)
    witnesses["disjoint_first_restoration"] = {"alternative": different,
                                               "restored": min(pair for pair in restored if 6 in pair),
                                               "any_third_separation": three[2]}
    return witnesses, prefix_counts


def run(bits, pilot, alternatives):
    rows, reserve = closed_arms(bits)
    pre = physical_parts(rows)
    parent, = pre
    t = len(rows)
    w = tuple(row(t, (0, 1)).fresh)
    y = tuple(row(t + 1, (0, 1)).fresh)
    assert len(parent) == 56
    account, counts, kinds, routes = Counter(), Counter(), Counter(), []
    first_cases = list(representatives(pre))
    for i, (_, first, n) in enumerate(first_cases):
        if pilot is not None and i >= pilot:
            break
        counts["first_pairs"] += n
        if reserve.intersection(first):
            continue
        one = move(rows, pre, first)
        if len(one[1]) != 1:
            continue
        serving, = one[1]
        for zs in classes(serving.difference(reserve, w)):
            z = zs[0]
            second = (w[0], z)
            two = move(one[0], one[1], second)
            if not two[2]:
                continue
            alt2 = move(one[0], one[1], (min(reserve), z))
            if alt2[2]:
                continue
            n2 = n * len(w) * len(zs)
            mass2 = Fraction(n2, 1540 * 1770)
            account["B2"] += mass2
            counts["B2_multiplicity"] += n2
            service, = [p for p in two[1] if y[0] in p]
            for qs in classes(service.difference(reserve, y)):
                q = qs[0]
                third = (y[0], q)
                n3 = n2 * len(y) * len(qs)
                mass3 = mass2 * Fraction(2 * len(y) * len(qs), 64 * (len(service) - 1))
                account["third_receipt_older_draw_after_B2"] += mass3
                three = move(two[0], two[1], third)
                rival3 = move(two[0], two[1], (min(reserve), q))
                if rival3 is None:
                    account["third_rival_unavailable"] += mass3
                    continue
                if not three[2] or rival3[2]:
                    continue
                counts["two_uses_multiplicity"] += n3
                account["both_uses"] += mass3
                changed = move(alt2[0], alt2[1], third)
                if changed is None:
                    account["third_after_changed_second_unavailable"] += mass3
                    continue
                mutual = set.union(*(set(p) for p in two[1])) & set.union(*(set(p) for p in alt2[1]))
                mutual.difference_update(third)
                original_loss = retained_pairs(two[1], three[1], mutual)
                common_before = original_loss & offered_pairs(alt2[1], mutual)
                verified = common_before & offered_pairs(changed[1], mutual)
                if not verified:
                    key = "no_common_watch" if not common_before else "all_common_watches_lost_twice"
                    account[key] += mass3
                    continue
                account["linked"] += mass3
                counts["linked_classes"] += 1
                signature = (origin(first[0]), origin(first[1]), origin(z), origin(q), len(service))
                kinds[signature] += mass3
                item = {"payers": [first, second, third], "part_sizes_after_second": sorted(map(len, two[1])),
                        "part_sizes_after_third": sorted(map(len, three[1])),
                        "actual_losses": len(retained_pairs(two[1], three[1], service)),
                        "actual_losses_on_common_names": len(original_loss),
                        "common_watches": len(verified), "example_watch": min(verified), "multiplicity": n3}
                if alternatives:
                    controls, prefix_counts = first_controls(rows, pre, reserve, first, second, third, verified)
                    item["first_controls"] = controls
                    item["first_control_counts"] = prefix_counts
                    for key in controls:
                        account[key] += mass3
                routes.append(item)
    for key in ("B2", "both_uses", "linked", "third_rival_unavailable",
                "third_after_changed_second_unavailable", "no_common_watch",
                "all_common_watches_lost_twice", "bypassed", "prevented"):
        account.setdefault(key, Fraction())
    return {"probabilities": {key: str(value) for key, value in sorted(account.items())},
            "coverage": counts, "origins_and_served_size": {str(key): str(value) for key, value in sorted(kinds.items())},
            "routes": routes}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", type=int)
    parser.add_argument("--bits", nargs="+", default=["00", "01", "10", "11"])
    parser.add_argument("--first-controls", action="store_true")
    args = parser.parse_args()
    print(json.dumps({b: run(b, args.pilot, args.first_controls) for b in args.bits}, indent=2))
