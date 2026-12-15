"""Literal delayed returns after e and single-pair replacements."""

import argparse
from collections import Counter
from dataclasses import replace
from fractions import Fraction
import gc
from itertools import combinations
import json
from time import perf_counter

from check import PREPARATION, change_pair, fork, make_rows, menu, outcome, run, window_price
from compare import Row, status
from replay import apply, reading, six, truth


def build_tail(prefix):
    steps = list(prefix)
    issues = {row.tag: row.output for row in make_rows(steps)}

    def pair(a, i, b, j):
        return issues[a][i - 1], issues[b][j - 1]

    def birth(tag, a, i, b, j):
        steps.append((tag, pair(a, i, b, j)))
        issues[tag] = six(3 + 6 * len(steps))

    def doubles(tag, issue):
        for i in (1, 2, 3):
            birth(f"{tag}{i}", issue, 2 * i - 1, issue, 2 * i)

    def switch(stem, origin, retire):
        a, b, cross, renewed = (stem + t for t in ("a", "b", "cross", "r"))
        birth(a, origin, 1, origin, 2)
        birth(b, origin, 3, origin, 4)
        birth(cross, a, 1, b, 1)
        watch = pair(origin, 5, a, 3)
        if retire:
            doubles(stem + "spend", cross)
            birth(renewed, origin, 5, origin, 6)
        return watch, renewed

    return steps, issues, pair, birth, doubles, switch


def common():
    steps, _, pair, birth, doubles, _ = build_tail(PREPARATION)
    birth("U", "incoming_redemption", 1, "incoming_redemption", 2)
    birth("C", "incoming_redemption", 3, "U", 1)
    birth("e", "incoming_redemption", 4, "U", 2)
    birth("E", "incoming_redemption", 5, "incoming_redemption", 6)
    birth("S", "C", 1, "C", 2)
    birth("T", "C", 3, "C", 4)
    birth("H", "S", 1, "T", 1)
    doubles("spendW", "e")
    birth("X", "U", 6, "H", 1)
    birth("D", "U", 3, "U", 4)
    watch = {"incoming_cross": (43, 47), "e": pair("incoming_redemption", 5, "U", 5),
             "e_C": pair("incoming_redemption", 5, "C", 5),
             "X": pair("U", 3, "H", 2), "X_U5": pair("U", 5, "H", 2),
             "X_U3_U5": pair("U", 3, "U", 5)}
    changes = {"actual": None, "early_odd": ("incoming_cross", (45, 46)),
               "e_double_C": ("e", pair("C", 5, "C", 6)),
               "e_double_U": ("e", pair("U", 2, "U", 5)),
               "X_double_W_descendant": ("X", pair("spendW2", 1, "spendW2", 2))}
    return steps, watch, changes


def early_watches():
    return {"incoming_cross": ("incoming_cross",), "e": ("e", "e_C"),
            "X": ("X", "X_U5", "X_U3_U5")}


def serial():
    prefix, watch, changes = common()
    steps, issues, pair, _, _, switch = build_tail(prefix)
    watch["first_cross"], renewed = switch("first_", "D", retire=True)
    watch["second_cross"], _ = switch("second_", renewed, retire=True)
    needed = {**early_watches(), "first_cross": ("first_cross",), "second_cross": ("second_cross",)}
    changes["first_cross_double"] = ("first_cross", pair("first_a", 1, "first_a", 2))
    return make_rows(steps), watch, needed, changes, issues


def branches():
    prefix, watch, changes = common()
    steps, _, _, birth, _, switch = build_tail(prefix)
    for label, first_slot in (("A", 1), ("B", 3), ("L", 5)):
        birth(label, "D", first_slot, "D", first_slot + 1)
    birth("P", "L", 1, "L", 2)
    birth("K", "L", 3, "L", 4)
    birth("I", "P", 1, "K", 1)
    birth("V", "L", 5, "P", 2)
    for label in ("A", "B"):
        watch[label + "_cross"], _ = switch(label + "_", label, retire=False)
    needed = {**early_watches(), "A_cross": ("A_cross",), "B_cross": ("B_cross",)}
    return make_rows(steps), watch, needed, changes


def sixth_case(g, k):
    steps, _, pair, birth, doubles, switch = build_tail(PREPARATION)
    birth("U", "incoming_redemption", 1, "incoming_redemption", 2)
    birth("C", "incoming_redemption", 3, "U", 1)
    birth("W", "incoming_redemption", 4, "C", 1)
    birth("B", "U", 2, "C", 2)
    birth("F", "U", 3, "C", 3)
    birth("Y", "C", 4, g, 1)
    doubles("spendY", "Y")
    birth("X", g, 2, k, 1)
    birth("Z", g, 3, g, 4)
    birth("R", "Z", 1, k, 2)
    doubles("spendR", "R")
    birth("D", g, 5, g, 6)
    next_watch, _ = switch("next_", "D", retire=False)
    watch = {"Y": pair("C", 5, g, 5), "R": pair(g, 5, "Z", 2), "next_cross": next_watch}
    needed = {tag: (tag,) for tag in watch}
    changes = {"actual": None, "Y_double_W": ("Y", pair("W", 1, "W", 2)),
               "R_double_K": ("R", pair(k, 2, k, 3))}
    rows = make_rows(steps)
    replays = named(rows, watch, needed, changes, "next_cross", price_start="Y")
    return {"watches": watch, "named": replays, "omissions": dropped(rows, watch, needed, ("Y", "R")),
            "payments": [(r.tag, r.pair, r.output) for r in rows[13:]], "rivals": changes}


def summary(trace, needed):
    observations = {tag: {w: trace["watched"].get(tag, {}).get(w) for w in watches}
                    for tag, watches in needed.items()}
    last = trace["steps"][-1]
    return {"paid_all": trace["all_paid"], "last": (last["tag"], last["status"], last.get("missing")),
            "watches": observations}


def named(rows, watch, needed, changes, last, price_start="e"):
    out = {}
    for label, change in changes.items():
        trace, terminal = run(change_pair(rows, change), priced=True, watch=watch, needed=needed,
                       extra_output=("E", "D", "first_r", "second_r", "A", "B", "L"))
        result = summary(trace, needed)
        result["readings_at_issue"] = trace["outputs"]
        result["old_losses"] = {s["tag"]: s["old_losses"] for s in trace["steps"] if "old_losses" in s
                                and s["tag"] in (*needed, "D", "V")}
        result["conditional_named_price"] = window_price(trace["steps"], price_start, last)
        result["named_price_from_seed"] = trace["named_price"]
        priced_start = next(row.output[0] for row in rows if row.tag == price_start)
        result["per_step_price"] = [(s["tag"], s["weight"]) for s in trace["steps"]
                                    if "weight" in s and s["issue"][0] >= priced_start]
        out[label] = result
        del terminal
        gc.collect()
    return out


def dropped(rows, watch, needed, tags):
    out = {}
    for tag in tags:
        trace, _ = run([row for row in rows if row.tag != tag], watch=watch, needed=needed)
        out[tag] = summary(trace, needed)
    return out


def rival_census(rows, watch, needed, varied, pilot, *, last):
    cut = next(i for i, row in enumerate(rows) if row.tag == varied)
    _, (diagram, stage, _) = run(rows[:cut], watch=watch, needed=needed)
    prior = menu(diagram, stage)
    actual = rows[cut]
    serving = prior[actual.pair[0]]
    assert serving == prior[actual.pair[1]]
    candidates = [p for p in combinations(sorted(serving), 2) if set(p) != set(actual.pair)]
    totals, examples, no_split_pairs = Counter(), {}, []
    for pair in candidates[:pilot] if pilot else candidates:
        rival = Row(varied, pair, actual.output)
        trace, terminal = run([rival, *rows[cut + 1:]], counted=varied, watch=watch, needed=needed,
                       prefix=(fork(diagram), stage, prior))
        own_watches = tuple(outcome(trace, varied, w) for w in needed[varied])
        result = summary(trace, needed)
        new_targets = tuple(outcome(trace, target) for target in last)
        no_split = trace["steps"][0]["old_losses"] == 0
        key = ("no_split" if no_split else "split", own_watches, new_targets,
               "paid_all" if result["paid_all"] else result["last"][:2])
        totals[key] += 1
        if len(examples.setdefault(key, [])) < 2:
            examples[key].append(pair)
        if no_split:
            no_split_pairs.append((pair, own_watches, new_targets, result["last"]))
        del terminal
        gc.collect()
    return {"candidates": len(candidates), "checked": sum(totals.values()),
            "whole_eligible": len(stage.live), "serving": len(serving),
            "first_draw_weight_each": Fraction(2, len(stage.live) * (len(serving) - 1)),
            "classes": [{"result": key, "count": count, "examples": examples[key]}
                        for key, count in sorted(totals.items(), key=lambda item: str(item[0]))],
            "no_split_comparisons": no_split_pairs}


def parity_sectors(diagram, stage, active):
    missing = diagram.negate(stage.allowed)
    result = []
    for a in (0, 1):
        for b in (0, 1):
            with_a = diagram.conjoin(missing, truth(diagram, active[0], range(a, 7, 2)))
            if diagram.conjoin(with_a, truth(diagram, active[1], range(b, 7, 2))):
                result.append((a, b))
    return result


def branch_piece_checks(rows, watch, needed, changes):
    cut = next(i for i, row in enumerate(rows) if row.tag == "V")
    d_index = next(i for i, row in enumerate(rows) if row.tag == "D")
    results = {}
    for title in ("actual", "e_double_C", "e_double_U"):
        selected = change_pair(rows, changes[title])
        trace, (diagram, stage, _) = run(selected[:cut], watch=watch, needed=needed)
        assert trace["all_paid"]
        pair = selected[cut].pair
        result = {"L_test": status(diagram, stage, pair)}
        if result["L_test"] == "offered":
            stage = apply(diagram, stage, pair, selected[cut].output)
            active = [next(r.output for r in selected if r.tag == tag) for tag in ("A", "B")]
            result["A_and_B_after_L_test"] = [reading(diagram, stage, group) for group in active]
            result["joint_sectors"] = parity_sectors(diagram, stage, active)
            _, (d_input, d_stage, _) = run(selected[:d_index + 1], watch=watch, needed=needed)
            d_names = selected[d_index].output
            d_missing = d_input.negate(d_stage.allowed)
            exterior = []
            for parity in (0, 1):
                section = d_input.conjoin(d_missing, truth(d_input, d_names, range(parity, 7, 2)))
                exterior.append(d_input.forget(section, d_names))
                if section:
                    limited = replace(d_stage, allowed=d_input.negate(section))
                    local, (d_part, terminal, _) = run(selected[d_index + 1:cut + 1], watch=watch,
                                                       needed={}, prefix=(fork(d_input), limited, None))
                    assert local["all_paid"]
                    result[f"joint_sectors_at_D_parity_{parity}"] = parity_sectors(d_part, terminal, active)
            result["D_parities_share_no_exterior"] = d_input.conjoin(*exterior) == 0
            for index, name in enumerate(("A_cross", "B_cross")):
                first, second = (name, "B_cross" if name == "A_cross" else "A_cross")
                trace, (d_end, end, _) = run(selected[cut + 1:], watch=watch, needed=needed,
                                             prefix=(fork(diagram), stage, None))
                assert trace["all_paid"]
                first_status = status(d_end, end, watch[first])
                second_status = None
                if first_status == "offered":
                    following = apply(d_end, end, watch[first], six(selected[-1].output[-1] + 1))
                    second_status = status(d_end, following, watch[second])
                result[f"joint_watch_order_{index + 1}"] = (first, first_status, second, second_status)
        results[title] = result
    return results


def x_loss_check(rows, watch, needed):
    cut = next(i for i, row in enumerate(rows) if row.tag == "X")
    _, (diagram, stage, _) = run(rows[:cut], watch=watch, needed=needed)
    row = rows[cut]
    after = apply(diagram, stage, row.pair, row.output)
    prior = menu(diagram, stage)
    subsequent = menu(diagram, after)
    lost = [pair for pair in combinations(sorted(prior[row.pair[0]].difference(row.pair)), 2)
            if subsequent[pair[0]] != subsequent[pair[1]]]
    c_tail = {97, 98}
    assert all(set(pair) & c_tail for pair in lost)
    return {"number": len(lost), "all_include_C5_or_C6": True, "examples": lost[:3]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", type=int, default=0)
    parser.add_argument("--sixth-only", action="store_true")
    args = parser.parse_args()
    if args.sixth_only:
        cases = (("B", "F"),) if args.pilot else (("B", "F"), ("F", "B"))
        for g, k in cases:
            print(json.dumps({g: sixth_case(g, k)}, default=str, separators=(",", ":")), flush=True)
        return
    rows, watch, needed, changes, issues = serial()
    branch_rows, branch_watch, branch_needed, branch_changes = branches()
    actual = named(rows, watch, needed, changes, "second_r")
    branch_result = named(branch_rows, branch_watch, branch_needed, branch_changes, "B_cross")
    print(json.dumps({"serial": actual, "serial_watches": watch, "issued_from_U": tuple(issues.items())[13:],
                      "omissions": dropped(rows, watch, needed, ("incoming_cross", "e", "X", "first_cross")),
                      "branches": branch_result, "branch_watches": branch_watch,
                      "actual_losses_at_X": x_loss_check(rows, watch, needed),
                      "branches_after_L": branch_piece_checks(branch_rows, branch_watch, branch_needed, branch_changes)},
                     default=str, separators=(",", ":")), flush=True)
    for tag, later in (("e", ("X", "first_cross", "second_cross")),
                       ("first_cross", ("second_cross",))):
        start = perf_counter()
        result = rival_census(rows, watch, needed, tag, args.pilot, last=later)
        result["seconds"] = round(perf_counter() - start, 3)
        print(json.dumps({tag: result}, default=str, separators=(",", ":")), flush=True)


if __name__ == "__main__":
    main()
