"""Enumerate sign patterns and named-pair counts for the four-family split."""

import argparse
import hashlib
import importlib.util
import json
import resource
import sys
import time
from collections import Counter
from fractions import Fraction
from itertools import combinations, product
from math import comb, log2
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
READER_WORDS = (30**2 * 62**2) // 2
SEPARATE_MAX = 22
SEPARATE_GAIN_BOUND = (SEPARATE_MAX+4)//2 - 1


def holders(sizes):
    families = []
    first = 0
    for size in sizes:
        families.append(tuple(range(first, first+size)))
        first += size
    return families


def original_signs(families):
    """Use ordinary integer selection of one leaf in one or three families."""
    one = {1 << i for family in families for i in family}
    three = {sum(1 << i for i in selected)
             for trio in combinations(families, 3) for selected in product(*trio)}
    return one | three


def after_payment(signs, first, second, k):
    """Keep precisely the post-payment signs with both old orientations."""
    same = first == second
    old_flips = (1 << first) | (1 << second)
    fresh = 1 << k
    updated = set()
    if same:
        # Restoring both old letters keeps the old sign of this one issue.
        # An opposed paid pair allows constant words on its four survivors.
        for old in signs:
            for out in (0, 1):
                updated.add(old ^ (old_flips if not out else fresh))
    else:
        # Either payer orientation must be supported at the same survivors
        # and the same fresh issue. The short five in each old issue must mix.
        for old in signs:
            if (old ^ old_flips) in signs:
                updated.add(old ^ (1 << second))
                updated.add(old | fresh)
    assert updated
    return updated


def adjacency(signs, n_groups):
    """Rebuild legal offers from signs, without using the predicted split."""
    adjacent = [set() for _ in range(n_groups)]
    for a, b in combinations(range(n_groups), 2):
        flip = (1 << a) | (1 << b)
        if any((sign ^ flip) in signs for sign in signs):
            adjacent[a].add(b)
            adjacent[b].add(a)
    return adjacent


def components(adj):
    pending = set(range(len(adj)))
    result = []
    while pending:
        initial = min(pending)
        component = {initial}
        reached = [initial]
        for member in reached:
            added = adj[member] - component
            component.update(added)
            reached.extend(added)
        pending.difference_update(component)
        result.append(sorted(component))
    return result


def mixed_count(size, parity):
    even = (1 << (size-1)) - 1 - (size % 2 == 0)
    odd = (1 << (size-1)) - (size % 2 == 1)
    return odd if parity else even


def actual_words(signs, sizes, double_holder=None):
    """Measure complete named words, including allowed constant fours."""
    masks = {s: sum(1 << i for i, t in enumerate(sizes) if t == s) for s in set(sizes)}
    distribution = Counter(tuple((row & mask).bit_count() for mask in masks.values()) for row in signs)
    ways = {
        size: [mixed_count(size, 0)**(size_mask.bit_count()-odd) * mixed_count(size, 1)**odd
               for odd in range(size_mask.bit_count()+1)]
        for size, size_mask in masks.items()
    }
    def weight(counts):
        result = 1
        for size, odds in zip(masks, counts):
            result *= ways[size][odds]
        return result
    total = sum(amount*weight(counts) for counts, amount in distribution.items())
    if double_holder is not None:
        # The last bit is the new six's sign. At even fresh sign both constants
        # on the four can be restored with an opposed old pair.
        constant_fours = [row for row in signs if not (row >> double_holder & 1) and not (row >> (len(sizes)-1))]
        sixes = masks[6]
        helper = ways[6]
        total += 2*sum(helper[(row & sixes).bit_count()] for row in constant_fours)
    return total


def type_rows(families):
    for i, family in enumerate(families):
        m = len(family)
        yield "double", i, i, family[0], family[0], 15*m
        if m > 1:
            yield "same family cross", i, i, family[0], family[1], 36*comb(m, 2)
        for j, other in enumerate(families[i+1:], i+1):
            yield "different family cross", i, j, family[0], other[0], 36*m*len(other)


def outcome(signs, k, first, second):
    new = after_payment(signs, first, second, k)
    groups = [6]*k + [6]
    if first == second:
        groups[first] = 4
    else:
        groups[first] = groups[second] = 5
    adj = adjacency(new, len(groups))
    parts = components(adj)
    assert all(all(adj[i] == (set(part) - {i}) for i in part) for part in parts)
    return {
        "holders": groups, "sign_lists": len(new), "components": parts,
        "part_sizes": sorted(sum(groups[i] for i in part) for part in parts),
        "increase": len(parts)-1,
        "missing_words": actual_words(new, groups, double_holder=first if first == second else None),
        "offered_pairs": sum(comb(sum(groups[i] for i in part), 2) for part in parts),
    }


def spectator_counts(k):
    returns = k-4
    readers = 3*returns
    opposed = 2+2*returns
    return {"returns": returns, "reader_parts": readers, "opposed_pairs": opposed,
            "names": 22*readers+2*opposed, "offered_pairs": 231*readers+opposed,
            "missing_words": READER_WORDS**readers*2**opposed}


def comparison(sizes, threshold):
    assert threshold > SEPARATE_GAIN_BOUND
    families = holders(sizes)
    signs = original_signs(families)
    k = sum(sizes)
    initial_adj = adjacency(signs, k)
    assert all(len(row)==k-1 for row in initial_adj)
    spectators = spectator_counts(k)
    eligible = 6*k + spectators["names"]
    terminal_count = actual_words(signs, [6]*k)
    terminal_reference = (62**k - (-2)**k)//2
    joint_odd = set()
    for mask in signs:
        if mask.bit_count()==3:
            odd = tuple(i for i in range(k) if mask >> i & 1)
            joint_odd.update(combinations(odd, 2))
    price = Fraction(2, eligible*(6*k-1))
    rows = []
    distribution = Counter()
    for kind, i, j, first, second, times in type_rows(families):
        expected = (0 if kind=="double" else
                    sizes[i]-1 if kind=="same family cross" else sizes[i]+sizes[j]-2)
        stats = outcome(signs, k, first, second)
        distribution[stats["increase"]] += times
        rows.append({
            "kind": kind, "families": [i, j], "representative_holders": [first, second],
            "actual_pairs_of_type": times, "type_price": str(times*price),
            "anticipated_increase": expected, **stats,
        })
    assert sum(distribution.values()) == comb(6*k, 2)
    winning_pairs = sum(pairs for increase, pairs in distribution.items() if increase >= threshold)
    return {
        "families": sizes, "terminals": k, "threshold": threshold,
        "eligible": eligible, "spectators": spectators, "main_part_size": 6*k,
        "all_offered_pairs": comb(6*k, 2)+spectators["offered_pairs"],
        "sign_lists_by_weight": dict(sorted(Counter(s.bit_count() for s in signs).items())),
        "joint_odd_holder_pairs": len(joint_odd), "terminal_missing_words": terminal_count,
        "whole_missing_words": terminal_count*spectators["missing_words"],
        "terminal_odd_reference_words": terminal_reference,
        "terminal_deficit_bits": log2(terminal_reference)-log2(terminal_count),
        "each_named_terminal_pair_price": str(price),
        "all_terminal_pairs_price": str(price*comb(6*k, 2)),
        "small_part_gain_bound": SEPARATE_GAIN_BOUND,
        "terminal_pairs_by_gain": sorted(distribution.items()), "winning_pairs": winning_pairs,
        "winning_price": str(winning_pairs*price), "types": rows,
    }


def permutation_audit(result):
    order = (2, 0, 3, 1)
    permuted = comparison(tuple(result["families"][i] for i in order), result["threshold"])
    invariant = ("eligible", "all_offered_pairs", "sign_lists_by_weight", "joint_odd_holder_pairs",
                 "whole_missing_words", "winning_price", "terminal_pairs_by_gain")
    assert all(permuted[key] == result[key] for key in invariant)
    observed = {(r["kind"], *r["families"]): r for r in result["types"]}
    for alt in permuted["types"]:
        roles = sorted(order[i] for i in alt["families"])
        original = observed[alt["kind"], *roles]
        for field in ("part_sizes", "increase", "actual_pairs_of_type", "missing_words"):
            assert alt[field] == original[field]
    return {"family_order": order, "asserted_identical": invariant,
            "permuted_winning_price": permuted["winning_price"]}


def literal_pilot():
    """Cross-check the reduced monitor on a real seed and one completed return."""
    path = ROOT / "replay/run.py"
    spec = importlib.util.spec_from_file_location("split_check_previous_replay", path)
    old = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(old)
    from literal import count, demand, live_menu, parts, seed, words

    state, initial, _ = seed()
    steps = []
    four = [demand(state, (3+i, initial[i]), steps, "seed cross") for i in range(4)]
    entry = state.copy()
    _, literal, trace = old.relay(state, four[0])
    assert trace["fourth"]["pays"]
    children = [trace["siblings"]["C"], trace["fourth"]["issue"]]
    names = [*children, *four[1:]]
    small = comparison((2, 1, 1, 1), SEPARATE_GAIN_BOUND+1)
    whole = count(literal.root)
    assert small["whole_missing_words"] == whole
    assert small["all_offered_pairs"] == live_menu(literal.root)["pairs"]
    assert sorted(map(len, parts(literal.root))) == [2, 2, 2, 2, 22, 22, 22, 30]
    assert count(entry.root) == comparison((1, 1, 1, 1), 13)["whole_missing_words"]
    active = set(n for issue in names for n in issue)
    checked = []
    for row in small["types"]:
        a, b = row["representative_holders"]
        payer = (names[a][0], names[b][0 if a != b else 1])
        trial = literal.copy()
        moves = []
        issued = demand(trial, payer, moves, "pilot literal payment")
        enlarged = (active - set(payer)).union(issued)
        local = [p for p in parts(trial.root) if p <= enlarged]
        assert set.union(*local) == enlarged
        assert sorted(map(len, local)) == row["part_sizes"]
        literal_words = count(trial.root)
        assert literal_words == row["missing_words"]*small["spectators"]["missing_words"]
        offers = words.menu(trial.root)[0]
        local_pairs = sum(offers[name].bit_count() for name in enlarged)//2
        assert local_pairs == row["offered_pairs"]
        assert moves[0]["price"] == small["each_named_terminal_pair_price"]
        checked.append({"kind": row["kind"], "pair": payer, "part_sizes": row["part_sizes"],
                        "literal_whole_missing_words": literal_words, "local_offered_pairs": local_pairs,
                        "price": moves[0]["price"]})
    return {"four_terminal_missing_words": count(entry.root), "five_terminal_missing_words": whole,
            "named_types_checked": checked,
            "seed_to_return_steps": len(steps)+1+len(old.relay_prefix(trace)),
            "literal_helper_sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


def run():
    report = {"primary": [], "secondary": []}
    for u in (1, 2):
        rows = [comparison(tuple(u*i for i in basis), 18*u-2)
                for basis in ((11, 1, 6, 6), (10, 2, 9, 3))]
        report["primary"].append({"u": u, "rows": rows, "permutations": [permutation_audit(row) for row in rows]})
    for k in (20, 24):
        sizes = (k-3, 1, 1, 1), (k//4,)*4
        rows = [comparison(size, k-5) for size in sizes]
        report["secondary"].append({"k": k, "rows": rows, "permutations": [permutation_audit(row) for row in rows]})
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    stages = parser.add_mutually_exclusive_group()
    stages.add_argument("--pilot", action="store_true")
    stages.add_argument("--scaling", action="store_true")
    args = parser.parse_args()
    began = time.monotonic()
    if args.pilot:
        report = literal_pilot()
    elif args.scaling:
        report = comparison((11, 1, 6, 6), 16)
    else:
        report = run()
    report["resources"] = {
        "wall_seconds": round(time.monotonic() - began, 4),
        "max_rss_kib_linux": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    }
    print(json.dumps(report, separators=(",", ":")))


if __name__ == "__main__":
    main()
