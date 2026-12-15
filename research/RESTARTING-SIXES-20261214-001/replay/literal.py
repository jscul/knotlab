"""Named switches on D with single legal alternatives and outside work."""

import argparse
from collections import Counter
from dataclasses import replace
from fractions import Fraction
from functools import cache
import gc
from itertools import combinations
import json
from math import prod
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "CROSSED-RETURN-20261214-001/physical"))
from check import change_pair, fork, make_rows, menu, run
from compare import lost_meetings, status
from onepiece import build_tail, common
from replay import Decisions, apply, reading, seed, six, truth
from triples import pair_classes


def switch_tape(turnover=False):
    prefix, watch, changes = common()
    steps, issues, pair, birth, doubles, switch = build_tail(prefix)
    birth("A", "D", 1, "D", 2)
    birth("B", "D", 3, "D", 4)
    birth("J", "A", 1, "B", 1)
    if turnover:
        doubles("spendJ", "J")
    birth("R", "D", 5, "D", 6)
    watch = {"incoming_cross": watch["incoming_cross"], "e": watch["e"], "e_C": watch["e_C"],
             "X": (89, 97), "J": pair("D", 5, "A", 3)}
    watch["test_cross"], _ = switch("test_", "R", retire=False)
    changes["J_double_A"] = ("J", pair("A", 1, "A", 2))
    changes["J_double_B"] = ("J", pair("B", 1, "B", 2))
    changes["J_double_A_other"] = ("J", pair("A", 1, "A", 4))
    changes["J_double_B_other"] = ("J", pair("B", 1, "B", 3))
    changes["e_cross_same_loss"] = ("e", pair("incoming_redemption", 4, "U", 5))
    return make_rows(steps), issues, watch, changes


def measure(d, stage, names, parity=1):
    return d.conjoin(d.negate(stage.allowed), truth(d, names, range(parity, len(names) + 1, 2)))


def trace(rows, watch, *, start=None, full_price=False):
    if start is None:
        d = Decisions()
        stage = seed(d)
    else:
        d, stage = start
    verdicts, stages, prices = {}, {}, []
    readings, factors = {}, {}
    for row in rows:
        offered = status(d, stage, row.pair)
        if offered != "offered":
            return {"stop": (row.tag, offered, sorted(set(row.pair).difference(stage.live))),
                    "watch": verdicts, "reading": readings, "factors": factors, "prices": prices}, stages
        after = apply(d, stage, row.pair, row.output)
        if row.tag in watch:
            verdicts[row.tag] = (status(d, stage, watch[row.tag]), status(d, after, watch[row.tag]))
        if row.tag == "e":
            verdicts["e_C"] = (status(d, stage, watch["e_C"]), status(d, after, watch["e_C"]))
        if row.tag in ("D", "R", "F"):
            readings[row.tag] = tuple(p for p in (0, 1) if measure(d, after, row.output, p))
            if full_price:
                factors[row.tag] = reading(d, after, row.output)
        if full_price:
            before_menu = menu(d, stage)
            after_menu = menu(d, after)
            n, s = len(stage.live), len(before_menu[row.pair[0]])
            prices.append((row.tag, n, s, Fraction(2, n * (s - 1)), lost_meetings(before_menu, after_menu, row.pair)))
        if row.tag in ("J", "R", "competing"):
            stages[row.tag] = after
        stage = after
    return {"stop": None, "watch": verdicts, "reading": readings, "factors": factors, "prices": prices}, stages


def from_cut(rows, tag):
    cut = next(i for i, row in enumerate(rows) if row.tag == tag)
    _, (diagram, state, _) = run(rows[:cut], watch={}, needed={})
    return diagram, state, rows[cut:]


def named(rows, watch, changes):
    data = {}
    for title, change in changes.items():
        current = change_pair(rows, change)
        result, _ = trace(current, watch, full_price=True)
        prices = result.pop("prices")
        d_index = next(i for i, step in enumerate(prices) if step[0] == "D")
        result["path_after_D"] = prices[d_index + 1:]
        result["price_after_D"] = prod(step[3] for step in result["path_after_D"]) if not result["stop"] else 0
        data[title] = result
        gc.collect()
    for omit in ("incoming_cross", "e", "X", "J"):
        result, _ = trace([row for row in rows if row.tag != omit], watch)
        data[f"omit_{omit}"] = result
        gc.collect()
    return data


def all_j_rivals(rows, watch, pilot=0):
    d, pre, suffix = from_cut(rows, "J")
    actual, *after = suffix
    pre_menu = menu(d, pre)
    serving = pre_menu[actual.pair[0]]
    rivals = [pair for pair in combinations(sorted(serving), 2) if set(pair) != set(actual.pair)]
    data = []
    for pair in rivals[:pilot] if pilot else rivals:
        other = replace_row(suffix[0], pair)
        d_trial = fork(d)
        replay, states = trace([other, *after], watch, start=(d_trial, pre))
        split = lost_meetings(pre_menu, menu(d_trial, states["J"]), pair)
        data.append({"pair": pair, "early_split_count": split, "early_watch": replay["watch"].get("J"),
                     "stop": replay["stop"], "R_parities": replay["reading"].get("R"),
                     "next_watch": replay["watch"].get("test_cross")})
        del d_trial, states
        gc.collect()
    return {"number": len(rivals), "census": data, "global_weight_each": Fraction(2, len(pre.live) * (len(serving) - 1))}


def replace_row(row, pair):
    return type(row)(row.tag, pair, row.output)


def truth_bits(d, root, names):
    ordered = tuple(sorted(names))
    index = {n: i for i, n in enumerate(ordered)}
    on = (1 << (1 << len(ordered))) - 1
    stripes = []
    for i in range(len(ordered)):
        width = 1 << i
        stripes.append((((1 << width) - 1) << width) * (on // ((1 << (2 * width)) - 1)))

    @cache
    def read(node):
        if node < 2:
            return on if node else 0
        name, lo, hi = d.nodes[node]
        select = stripes[index[name]]
        return (read(lo) & (on ^ select)) | (read(hi) & select)

    return read(root)


def projection(d, stage, source, names):
    keep = frozenset(names)
    return d.forget(source, set(stage.live).difference(keep))


def match_sixteen(rows, issues, changes):
    just_after_j = next(i + 1 for i, row in enumerate(rows) if row.tag == "J")
    prefix = rows[:just_after_j]
    sixteen = (*issues["A"][1:], *issues["B"][1:], *issues["J"])
    t = issues["D"][4:]
    results = {}
    for title in ("actual", "e_double_C", "e_double_U", "X_double_W_descendant"):
        _, (d, state, _) = run(change_pair(prefix, changes[title]), watch={}, needed={})
        missing = d.negate(state.allowed)
        rows_t, factor_t = {}, {}
        for w in ((0, 0), (0, 1), (1, 0), (1, 1)):
            reduced = missing
            for n, value in zip(t, w, strict=True):
                reduced = d.conjoin(reduced, truth(d, (n,), (value,)))
            if reduced:
                sliced = projection(d, state, reduced, sixteen)
                rows_t["".join(map(str, w))] = truth_bits(d, sliced, sixteen)
                factor_t["".join(map(str, w))] = (d.conjoin(sliced, d.forget(reduced, sixteen)) == reduced)
        if title == "actual":
            baseline = rows_t["01"]
        results[title] = {"T_words": tuple(rows_t), "same_sixteen_words_as_actual":
                          [key for key, value in rows_t.items() if value == baseline],
                          "product_on_sixteen": factor_t,
                          "sixteen_word_counts": {key: bits.bit_count() for key, bits in rows_t.items()}}
    return results


def first_sixteen_draw(rows, issues, watch, changes, pilot=0):
    """Test every first pair in the sixteen, then the unchanged R watch."""
    crossed = next(i + 1 for i, row in enumerate(rows) if row.tag == "J")
    sixteen = (*issues["A"][1:], *issues["B"][1:], *issues["J"])
    choices = tuple(combinations(sixteen, 2))
    data = {}
    comparisons = ("J_double_A", "J_double_B", "J_double_A_other", "J_double_B_other")
    for title in ("actual", "e_double_C", *comparisons):
        prefix = change_pair(rows[:crossed], changes[title])
        _, (d, at_cut, _) = run(prefix, watch={}, needed={})
        observed = []
        # Within each issue, surviving names with the same availability on the
        # compared state are symmetric. The later test uses no sixteen names.
        outcomes = {}
        for pair in choices[:pilot] if pilot else choices:
            role = tuple(sorted((name in at_cut.live,
                                 next(i for i, group in enumerate((issues["A"], issues["B"], issues["J"]))
                                      if name in group)) for name in pair))
            if role not in outcomes:
                d_trial = fork(d)
                competing = type(rows[0])("competing", pair, six(369))
                result, _ = trace([competing, *rows[crossed:]], watch, start=(d_trial, at_cut))
                outcomes[role] = (result["stop"], result["reading"].get("R"), result["watch"].get("test_cross"))
                del d_trial
            observed.append((pair, *outcomes[role]))
        data[title] = {"checked_classes": len(outcomes), "pairs": observed}
        gc.collect()
    if not pilot:
        survivors = {tuple(pair) for title in comparisons for pair, stop, _, watched in data[title]["pairs"]
                     if stop is None and watched == ("offered", "offered")}
        killed = set(choices).difference(survivors)
        assert killed == {(a, b) for a in issues["A"][1:] for b in issues["B"][1:]}
    return data


def first_sixteen_returns(rows, issues):
    cut = next(i for i, row in enumerate(rows) if row.tag == "J") + 1
    _, (d, physical, _) = run(rows[:cut], watch={}, needed={})
    part = menu(d, physical)[issues["J"][0]]
    missing = projection(d, physical, d.negate(physical.allowed), part)
    state = replace(physical, allowed=d.negate(missing), live=tuple(sorted(part)))
    trials, releases = Counter(), Counter()
    representatives = Counter()
    first, second = six(609), six(615)
    for p, weight in pair_classes(state, set(part)):
        one = apply(d, state, p, first)
        trials[1] += weight
        representatives[1] += 1
        earlier = (issues["J"], first)
        releases[1] += weight * separate_count(d, one, earlier)
        for other, multiple in pair_classes(one, set(one.live)):
            if status(d, one, other) != "offered":
                continue
            two = apply(d, one, other, second)
            trials[2] += weight * multiple
            representatives[2] += 1
            releases[2] += weight * multiple * separate_count(d, two, (*earlier, second))
    return {"legal_paths": trials, "tested_classes": representatives, "unused_separate_even_sixes": releases}


def separate_count(d, stage, whole_issues):
    current = menu(d, stage)
    return sum(1 for group in whole_issues if current.get(group[0]) == frozenset(group)
               and not measure(d, stage, group))


def two_families(first, turnover, kill_older=False):
    original, _, watch, changes = switch_tape()
    cut = next(i for i, row in enumerate(original) if row.tag == "J") + 1
    prefix = [(row.tag, row.pair) for row in original[:cut]]
    if kill_older:
        prefix.append(("outside_91", (91, 112)))
    steps, issues, _, birth, doubles, switch = build_tail(prefix)
    if turnover:
        doubles("spendJ", "J")
    for family in (first, "F" if first == "R" else "R"):
        if family == "R":
            birth("R", "D", 5, "D", 6)
        else:
            birth("cross_16_first", "A", 2, "B", 2)
            birth("cross_16_second", "A", 3, "B", 3)
            birth("F", "A", 4, "A", 5)
        watch[f"{family}_test_cross"], _ = switch(f"{family}_test_", family, retire=False)
    rows = make_rows(steps)
    actual, e_c, e_u, x_rival = (changes[t] for t in ("actual", "e_double_C", "e_double_U", "X_double_W_descendant"))
    options = {"actual": actual, "e_double_C": e_c, "e_double_U": e_u, "X_rival": x_rival,
               "J_double_A6": ("J", (issues["A"][0], issues["A"][5])),
               "J_double_B6": ("J", (issues["B"][0], issues["B"][5]))}
    return {"order": first, "retire_J": turnover, "outside_91": kill_older, "watches": watch,
            "names": {t: issues[t] for t in ("J", "R", "F")}, "named": named(rows, watch, options)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", type=int, default=0)
    parser.add_argument("--families", action="store_true")
    args = parser.parse_args()
    if args.families:
        for first, turnover, kill_older in (("R", False, False), ("F", False, False), ("R", True, False),
                                            ("F", True, False), ("R", True, True)):
            print(json.dumps(two_families(first, turnover, kill_older), default=str, separators=(",", ":")), flush=True)
            if args.pilot:
                break
        return
    for turnover in (False, True):
        rows, issues, watch, changes = switch_tape(turnover)
        payload = {"turnover": turnover, "named": named(rows, watch, changes),
                   "watches": watch, "rivals": all_j_rivals(rows, watch, args.pilot)}
        if not turnover:
            payload["sixteen"] = match_sixteen(rows, issues, changes)
            payload["first_sixteen_draw"] = first_sixteen_draw(rows, issues, watch, changes, args.pilot)
            if not args.pilot:
                payload["first_sixteen_returns"] = first_sixteen_returns(rows, issues)
        print(json.dumps(payload, default=str, separators=(",", ":")), flush=True)
        if args.pilot:
            break


if __name__ == "__main__":
    main()
