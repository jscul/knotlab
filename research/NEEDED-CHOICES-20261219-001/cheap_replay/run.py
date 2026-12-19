"""Literal replay of the bounded-cost matched choices, at one and two switches."""

import argparse
import hashlib
import json
import resource
import sys
import time
from fractions import Fraction
from itertools import combinations, product
from math import log2
from pathlib import Path


REPLAY_DIR = Path(__file__).resolve().parents[1] / "replay"
sys.path.insert(0, str(REPLAY_DIR))
from replay import (
    State, WORDS_SHA256, check_twelve, compare, d_projection, demand, live_menu,
    measure, named_price, parity_counts, words,
)


def grow_side(state, original, units, steps):
    p = demand(state, original[:2], steps, "side double")
    w = demand(state, (original[2], p[0]), steps, "side cross")
    groups = [p[1:], w]
    while len(groups) < 2 * units:
        left, right = groups[-2:]
        assert min(len(left), len(right)) >= 4
        fresh = demand(state, (left[0], right[0]), steps, "widen side")
        groups[-2:] = [left[1:], right[1:], fresh]
    return original[3:], groups


def prepare(units):
    state = State(words.seed(), 9)
    steps = []
    e = demand(state, (1, 2), steps, "seed")
    check = check_twelve(state.root)
    a, b, d = [demand(state, pair, steps, "triple double")
               for pair in ((3, 4), (5, 6), (7, 8))]
    r_a, groups_a = grow_side(state, a, units, steps)
    r_b, groups_b = grow_side(state, b, units, steps)
    return state, (d, e), (r_a, r_b), (groups_a, groups_b), {
        "steps": steps, "price": named_price(steps), "twelve_name_check": check,
    }


def pay_choices(opening, side_groups, modes, slot):
    state = opening.copy()
    left, right = side_groups
    assert all(len(group) >= 4 for group in left + right)
    steps, issued = [], []
    all_payers = set()
    for i, match in enumerate(modes):
        a, b = (group[slot] for group in left[2*i:2*i+2])
        c, d = (group[slot] for group in right[2*i:2*i+2])
        assert len({a, b, c, d}) == 4 and not all_payers.intersection((a, b, c, d))
        if match == "-":
            continue
        pairs = {"W": ((a, b), (c, d)), "X": ((a, c), (b, d)), "Y": ((a, d), (b, c))}
        for pair in pairs[match]:
            issued.append(demand(state, pair, steps, "matched choice"))
            all_payers.update(pair)
    remainders = [tuple(n for n in group if n not in all_payers) for group in left + right]
    return state, remainders + issued, {
        "slot": slot, "steps": steps, "price": named_price(steps), "spent": sorted(all_payers),
    }


def constant_support(root, group):
    names = sorted(group, reverse=True)
    return [bool(words.fixes(root, tuple((name, value) for name in names)))
            for value in (0, 1)]


def fixed_total_reference(root, free_groups, mixed_groups):
    named = [name for group in (*free_groups, *mixed_groups) for name in group]
    assert len(named) == len(set(named)) and set(named) == set(words.labels(root))
    even, odd = 1, 0
    for group in free_groups:
        half = 2**(len(group)-1)
        even, odd = (even + odd) * half, (even + odd) * half
    for group in mixed_groups:
        assert not any(constant_support(root, group))
        half = 2**(len(group)-1)
        group_even = half - 1 - (len(group) % 2 == 0)
        group_odd = half - (len(group) % 2 == 1)
        even, odd = even*group_even + odd*group_odd, even*group_odd + odd*group_even
    missing_by_parity = parity_counts(root)
    assert sum(n > 0 for n in missing_by_parity) == 1
    sign = int(missing_by_parity[1] > 0)
    reference = (even, odd)[sign]
    missing = missing_by_parity[sign]
    assert 0 < missing <= reference
    return {
        "total": sign,
        "free": free_groups,
        "mixed": mixed_groups,
        "constant_support_on_free": [constant_support(root, group) for group in free_groups],
        "words": reference,
        "surviving_share": str(Fraction(missing, reference)),
        "deficit_bits": log2(reference / missing),
    }


def read(state, issue, key, menus, roots):
    steps = []
    a = demand(state, issue[:2], steps, f"{key} double")
    b = demand(state, issue[2:4], steps, f"{key} double")
    demand(state, (issue[4], a[0]), steps, f"{key} third")
    stage = f"{key} trial"
    roots[stage] = state.root
    menus[stage] = live_menu(state.root)
    pays = bool(state.birth((issue[5], b[0]), steps, stage))
    return {"pays": pays, "steps": steps, "price": named_price(steps)}


def branch(opening, tests, free, sides, modes, slot):
    state, mixed, choices = pay_choices(opening, sides, modes, slot)
    roots = {"cut": state.root}
    menus = {"cut": live_menu(state.root)}
    cut = measure(state.root)
    cut["reference"] = fixed_total_reference(state.root, free, [*mixed, *tests])
    cut["D_E"] = d_projection(state.root, tests)
    outcomes = {"D": read(state, tests[0], "D", menus, roots)}
    if outcomes["D"]["pays"]:
        roots["E start"] = state.root
        menus["E start"] = live_menu(state.root)
        outcomes["E"] = read(state, tests[1], "E", menus, roots)
    return {
        "modes": modes, "slot": slot, "choices": choices, "cut": cut,
        "menus": menus, "readers": outcomes,
    }, roots


def offer_difference(left, right):
    l_adj = words.menu(left)[0]
    r_adj = words.menu(right)[0]
    if l_adj.keys() != r_adj.keys():
        return {"same_names": False}
    left_only, right_only = [], []
    for a in sorted(l_adj):
        left_only.extend((a, b) for b in words.positions(l_adj[a] & ~r_adj[a]) if a < b)
        right_only.extend((a, b) for b in words.positions(r_adj[a] & ~l_adj[a]) if a < b)
    return {
        "same_names": True,
        "same_menu": not (left_only or right_only),
        "only_left": len(left_only), "only_right": len(right_only),
        "examples_left": left_only[:4], "examples_right": right_only[:4],
    }


def run(units, pilot):
    opening, tests, free, sides, initial = prepare(units)
    modes = ["X"*units] if pilot else ["".join(bits) for bits in product("WXY", repeat=units)]
    cases = [(mode, 0) for mode in modes]
    if not pilot:
        cases.extend([("W"*units, -1), ("X"*units, -1)])
        for i in range(units):
            for other in ("WX" if units > 1 else "W"):
                cases.append((other*i + "-" + other*(units-i-1), 0))
    rows, roots = [], []
    for pairings, slot in cases:
        print(f"switches={units} modes={pairings} slot={slot}", file=sys.stderr, flush=True)
        row, branch_roots = branch(opening, tests, free, sides, pairings, slot)
        rows.append(row)
        roots.append(branch_roots)
    comparisons = []
    for i, j in combinations(range(len(rows)), 2):
        left, right = roots[i], roots[j]
        comparisons.append({
            "left": i,
            "right": j,
            "cut": compare(State(left["cut"], 0), State(right["cut"], 0)),
            "menus": {stage: offer_difference(left[stage], right[stage])
                      for stage in left if stage in right},
        })
    return {
        "switches": units, "pilot": pilot, "preparation": initial,
        "tests": {"D": tests[0], "E": tests[1]}, "groups": sides,
        "rows": rows, "comparisons": comparisons,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("switches", type=int, choices=(1, 2))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    start = time.monotonic()
    output = run(args.switches, args.pilot)
    output["resources"] = {
        "wall_seconds": round(time.monotonic() - start, 4),
        "max_rss_kib_linux": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "word_nodes": len(words.nodes),
        "words_sha256": WORDS_SHA256,
        "replay_helpers_sha256": hashlib.sha256((REPLAY_DIR / "replay.py").read_bytes()).hexdigest(),
    }
    print(json.dumps(output, separators=(",", ":")))


if __name__ == "__main__":
    main()
