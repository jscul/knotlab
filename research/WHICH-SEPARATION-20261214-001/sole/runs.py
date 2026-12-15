"""Literal single-payment replacements on three consecutive J losses."""

import argparse
from collections import Counter
from dataclasses import replace
from fractions import Fraction
from functools import cache
from itertools import combinations_with_replacement
import json
from math import comb, prod
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "ONE-COMMON-LOSS-20261214-001/physical"))
from prepare import Decisions, Payment, State, Tape, apply, degree, exact_factor, issuer_groups, offers, ordinary, parity, seed, six


def build(mode):
    tape = Tape()
    issued = tape.pay("seed", 1, 2)
    for i in range(4):
        tape.pay(f"entry_single_{i + 1}", i + 3, issued[i])
    ready = tape.pay("entry_redeem", *issued[4:])
    watches = {}
    receipt_types = {"entry_redeem": ready}
    rounds = []

    def prepare_exterior(i, a, b):
        a1 = tape.pay(f"A_first_{i}", *a[2:4])
        tape.pay(f"A_second_{i}", *a[4:])
        i1 = tape.pay(f"B_first_{i}", *b[2:4])
        tape.pay(f"B_second_{i}", *b[4:])
        return a1, i1

    for i in (1, 2, 3):
        a = tape.pay(f"prepare_A_{i}", *ready[:2])
        b = tape.pay(f"prepare_B_{i}", *ready[2:4])
        pair = ready[4:]
        j = tape.pay(f"J_{i}", a[0], b[0])
        watches[f"J_{i}"] = (pair[0], a[2])
        rounds.append({"A": a, "B": b, "T": pair, "W": j,
                       "source_rival": (a[0], a[1]), "B_rival": (b[0], b[1]), "rank": len(tape.rows)})
        if i == 3:
            break
        if i == 2:
            old = rounds[0]
            if mode == "25":
                old["retirement_receipts"] = prepare_exterior(1, old["A"], old["B"])
            old_a, old_b = old["retirement_receipts"]
            if mode != "sole":
                tape.pay("expire_B_1", old["B"][1], old_b[0])
            tape.pay("expire_A_1", old["A"][1], old_a[0])
        for k in range(3):
            tape.pay(f"retire_W_{i}_{k + 1}", *j[2 * k:2 * k + 2])
        if mode != "25":
            current = rounds[-1]
            current["retirement_receipts"] = prepare_exterior(i, a, b)
            if mode == "sole":
                tape.pay(f"B2_service_{i}", b[1], current["retirement_receipts"][1][0])
        ready = tape.pay(f"redeem_T_{i}", *pair)
        receipt_types[f"redeem_T_{i}"] = ready
    return tape.rows, watches, receipt_types, rounds


def status(diagram, stage, pair):
    if any(n not in stage.live for n in pair):
        return "missing"
    return "offered" if offers(diagram, stage, pair) else "refused"


def old_losses(before, after, pair):
    old = before.part_of(pair[0]).names.difference(pair)
    return comb(len(old), 2) - sum(comb(len(part.names & old), 2) for part in after.parts)


def baseline(rows, watches, receipt_types, *, omit=None, check_even=True):
    diagram = Decisions()
    stage, native = seed(diagram), State.seed()
    snapshots, priced = [], {}
    stop = None
    for rank, row in enumerate(rows, 1):
        if row.tag == omit:
            continue
        snapshots.append((stage, native))
        paid = status(diagram, stage, row.pair)
        if paid != "offered":
            missing = tuple(n for n in row.pair if n not in stage.live)
            stop = {"rank": rank, "label": row.tag, "kind": paid, "missing": missing, "pair": row.pair}
            break
        size = len(native.part_of(row.pair[0]))
        assert all(degree(diagram, stage, n) == size - 1 for n in row.pair)
        next_native = native.copy()
        next_native.step(*row.pair, row.issue)
        after = apply(diagram, stage, row.pair, row.issue)
        record = {"rank": rank, "pair": row.pair, "issue": row.issue, "whole_size": len(stage.live), "paid_part_size": size,
                  "price": Fraction(2, len(stage.live) * (size - 1)), "losses": old_losses(native, next_native, row.pair)}
        if row.tag in watches:
            pair = watches[row.tag]
            record["watch"] = status(diagram, stage, pair), status(diagram, after, pair)
        if row.tag in receipt_types:
            group = receipt_types[row.tag]
            missing = diagram.negate(after.allowed)
            record["receipt_parities"] = [p for p in (0, 1) if diagram.conjoin(missing, parity(diagram, group, p))]
            if check_even:
                assert exact_factor(diagram, after, group, ordinary(diagram, (group,), 0)) == 30
        priced[row.tag] = record
        stage, native = after, next_native
    return {"stop": stop, "prices": priced, "price": prod(row["price"] for row in priced.values()) if stop is None else 0}, diagram, snapshots


def clone_root(source, root):
    diagram = Decisions()

    @cache
    def copy(n):
        if n < 2:
            return n
        variable, low, high = source.nodes[n]
        return diagram.node(variable, copy(low), copy(high))

    return diagram, copy(root)


def classes(stage, active, fixed):
    for issuer in issuer_groups(stage, active):
        for n in issuer:
            if n in fixed:
                yield (n,)
        siblings = tuple(n for n in issuer if n not in fixed)
        if siblings:
            yield siblings


def same_part_alternatives(row, stage, active, fixed):
    for x, y in combinations_with_replacement(tuple(classes(stage, active, fixed)), 2):
        if x is y:
            if len(x) < 2:
                continue
            pair, weight = x[:2], comb(len(x), 2)
        else:
            pair, weight = (x[0], y[0]), len(x) * len(y)
        if set(pair) != set(row.pair):
            yield pair, weight


def altered_trace(rows, index, alternative, watch, base_prices, diagram, local, tracked):
    result = {tag: row["watch"] for tag, row in base_prices.items() if tag in watch and row["rank"] <= index}
    tracked = set(tracked)

    def watch_status(pair):
        present = tuple(n in tracked for n in pair)
        if all(present):
            return status(diagram, local, pair)
        assert any(present)
        return "missing" if any(n in tracked and n not in local.live for n in pair) else "refused"

    for i in range(index, len(rows)):
        row = rows[i]
        current_pair = alternative if i == index else row.pair
        watched = watch.get(row.tag)
        local_watch = watched and any(n in tracked for n in watched)
        if local_watch:
            before = watch_status(watched)
        if any(n in tracked for n in current_pair):
            assert all(n in tracked for n in current_pair)
            verdict = status(diagram, local, current_pair)
            if verdict != "offered":
                return {"rank": i + 1, "label": row.tag, "kind": verdict, "pair": current_pair,
                        "missing": tuple(n for n in current_pair if n not in local.live)}, result
            local = apply(diagram, local, current_pair, row.issue)
            tracked.update(row.issue)
        if watched:
            result[row.tag] = (before, watch_status(watched)) if local_watch else base_prices[row.tag]["watch"]
    return None, result


def census(rows, watches, actual, source, snapshots, limit):
    classified = {}
    for index, row in enumerate(rows[:-1]):
        stage, native = snapshots[index]
        active = native.part_of(row.pair[0]).names
        fixed = {n for later in rows[index:] for n in later.pair}
        fixed.update(n for later in rows[index:] if later.tag in watches for n in watches[later.tag])
        all_alternatives = tuple(same_part_alternatives(row, stage, active, fixed))
        count = comb(len(active), 2) - 1
        assert sum(weight for _, weight in all_alternatives) == count
        missing = source.negate(stage.allowed)
        projected = source.forget(missing, set(stage.live).difference(active))
        assert source.conjoin(projected, source.forget(missing, active)) == missing
        alternatives = []
        for pair, weight in all_alternatives[:limit] if limit else all_alternatives:
            diagram, node = clone_root(source, projected)
            local = replace(stage, live=tuple(sorted(active)), allowed=diagram.negate(node))
            stop, observed = altered_trace(rows, index, pair, watches, actual["prices"], diagram, local, active)
            replacement = native.copy()
            replacement.step(*pair, row.issue)
            alternatives.append({"pair": pair, "multiplicity": weight, "stop": stop, "watches": observed,
                                 "losses_at_changed_payment": old_losses(native, replacement, pair)})
        classified[row.tag] = {"rank": index + 1, "alternatives": count, "classes": len(all_alternatives),
                               "alt_rows": alternatives}
    return classified


def summary(watches, actual, classified):
    answer = {}
    for name in ("J_2", "J_3"):
        previous = f"J_{int(name[-1]) - 1}"
        target = actual["prices"][name]["rank"]
        counts, kept = Counter(), []
        for changed, alternatives in classified.items():
            if alternatives["rank"] >= target:
                continue
            for row in alternatives["alt_rows"]:
                stop = row["stop"]
                target_watch = row["watches"].get(name)
                if stop and stop["rank"] <= target:
                    label = f"first {stop['kind']} physical inputs"
                elif "missing" in target_watch:
                    label = "missing watch endpoint"
                elif target_watch[0] != "offered":
                    label = "watch refused before test"
                elif target_watch[1] != "offered":
                    label = "watch lost at test"
                else:
                    label = "watch preserved"
                    kept.append({"changed": changed, "actual_changed_payment_losses": actual["prices"][changed]["losses"],
                                 "same_source_watch_preserved": row["watches"].get(previous) == ("offered", "offered"), **row})
                counts[label] += row["multiplicity"]
        answer[name] = {"watch": watches[name], "source": previous, "counts": counts, "kept": kept}
    return answer


def before_marks(rounds, snapshots, mode):
    inventories = {}
    for i in (1, 2):
        earlier = rounds[i - 1]
        live = set(snapshots[rounds[i]["rank"] - 1][0].live)
        old_sixteen = set((*earlier["A"][1:], *earlier["B"][1:], *earlier["W"]))
        survivors = old_sixteen & live
        expected = {"sole": {earlier["A"][1]}, "25": set((*earlier["A"][1:], *earlier["B"][1:])),
                    "two": {earlier["A"][1], earlier["B"][1]}}
        assert survivors == expected[mode]
        if i == 2:
            first = rounds[0]
            assert live.isdisjoint((*first["A"][1:], *first["B"][1:], *first["W"]))
        inventories[f"J_{i + 1}"] = sorted(survivors)
    return inventories


def named_controls(rows, watches, receipt_types, rounds):
    def play(tape):
        outcome, _, _ = baseline(tape, watches, receipt_types, check_even=False)
        return outcome

    def revise(tape, tag, pair):
        return [replace(row, pair=pair) if row.tag == tag else row for row in tape]

    results = {}
    for i in (2, 3):
        prior, current = rounds[i - 2:i]
        previous_j, target = f"J_{i - 1}", f"J_{i}"
        word = rows[:current["rank"]]
        source = revise(word, previous_j, prior["source_rival"])
        early_shortcut = revise(word, f"prepare_B_{i - 1}", (prior["A"][1], prior["A"][3]))
        late_shortcut = revise(word, f"prepare_B_{i}", (current["A"][1], current["A"][3]))
        outside_word = list(word)
        outside_word.insert(6, Payment("outside_redeem", (7, 8), six(601)))
        outside_word.insert(prior["rank"] + 1, Payment("outside_double", (601, 602), six(607)))
        cases = {"actual": play(word), "source_rival": play(source), "source_second_double": play(early_shortcut),
                 "target_second_double": play(late_shortcut), "outside_actual": play(outside_word),
                 "outside_source_rival": play(revise(outside_word, previous_j, prior["source_rival"]))}
        assert cases["source_rival"]["prices"][previous_j]["watch"] == ("offered", "offered")
        assert cases["source_rival"]["prices"][target]["watch"] == ("offered", "offered")
        redemption = f"redeem_T_{i - 1}"
        assert cases["actual"]["prices"][redemption]["receipt_parities"] == [0]
        assert cases["source_rival"]["prices"][redemption]["receipt_parities"] == [0, 1]
        assert cases["target_second_double"]["prices"][previous_j]["watch"] == ("offered", "refused")
        assert cases["target_second_double"]["prices"][target]["watch"] == ("offered", "offered")
        assert cases["target_second_double"]["price"] == cases["actual"]["price"]
        for a, b in (("actual", "outside_actual"), ("source_rival", "outside_source_rival")):
            assert all(cases[a]["prices"][j]["watch"] == cases[b]["prices"][j]["watch"] for j in (previous_j, target))
        results[target] = cases
    return results


def run(mode, limit=0, quick=False, controls=False):
    rows, watches, receipt_types, rounds = build(mode)
    actual, diagram, snapshots = baseline(rows, watches, receipt_types)
    result = {"mode": mode, "rounds": rounds, "watch_pairs": watches, "actual": actual}
    if actual["stop"]:
        return result
    assert all(actual["prices"][label]["watch"] == ("offered", "refused") for label in watches)
    result["old_sixteen_survivors"] = before_marks(rounds, snapshots, mode)
    if quick:
        return result
    if controls:
        return {"mode": mode, "controls": named_controls(rows, watches, receipt_types, rounds)}
    out = census(rows, watches, actual, diagram, snapshots, limit)
    results = summary(watches, actual, out)
    omitted = {name: baseline(rows, watches, {}, omit=name)[0]["stop"] for name in ("J_1", "J_2")}
    return {**result, "per_change": out, "by_target": results, "literal_omissions": omitted, "classes_per_cut_cap": limit}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("25", "two", "sole"), nargs="+", default=("25", "sole"))
    parser.add_argument("--quick", action="store_true")
    parser.add_argument("--controls", action="store_true")
    parser.add_argument("--pilot", type=int, default=0)
    args = parser.parse_args()
    for name in args.mode:
        result = run(name, args.pilot, args.quick, args.controls)
        print(json.dumps(result, default=str, separators=(",", ":")), flush=True)


if __name__ == "__main__":
    main()
