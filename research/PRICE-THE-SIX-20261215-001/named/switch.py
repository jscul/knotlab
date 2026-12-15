"""Equal-price redemption orders and an exhaustive earlier-loss replay."""

import argparse
from collections import Counter
from dataclasses import replace
from fractions import Fraction
from itertools import combinations
import gc
import json
from math import prod
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "ONE-HIDDEN-SUM-20261214-001/physical"))
from orders import Decisions, State, Tape, apply, compare_actual, exact_factor, mixed, offers, opening, ordinary, port_root, run, seed


def build(sensitive_first, spend, window):
    tape, original = opening()
    a = tape.pay("source_A", *original[:2])
    b = tape.pay("source_B", *original[2:4])
    c = tape.pay("source_J", a[0], b[0])
    if spend:
        for i in range(3):
            tape.pay(f"source_spend_{i + 1}", *c[2 * i:2 * i + 2])
    sensitive, insensitive = original[4:], (13, 14)
    order = (sensitive, insensitive) if sensitive_first else (insensitive, sensitive)
    new = tuple(tape.pay(f"redeem_{i + 1}", *pair) for i, pair in enumerate(order))
    cut = len(tape.rows)
    watches = {"source_J": (original[4], a[5])}

    def make_j(i, group):
        u = tape.pay(f"test_{i}_A", *group[:2])
        v = tape.pay(f"test_{i}_B", *group[2:4])
        name = f"test_{i}_J"
        issued = tape.pay(name, u[0], v[0])
        watches[name] = group[4], u[1]
        return issued

    make_j(1, new[0])
    if window == "both":
        make_j(2, new[1])
    elif window == "erase":
        group = new[1]
        fresh = tape.pay("erase_double", *group[:2])
        other = group[2]
        for k in range(4):
            other = tape.pay(f"erase_single_{k + 1}", fresh[k], other)[0]
        watches["erase_single_4"] = group[3], fresh[4]
        renewed = tape.pay("erase_redeem", *fresh[4:])
        final_j = make_j(2, renewed)
        tape.pay("final_residue_double_1", *final_j[:2])
        tape.pay("final_residue_double_2", *final_j[2:4])
    return tape.rows, cut, new, c, watches, (a[0], a[4])


def actual_steps(rows, cut, new, watch, equality):
    diagram, native, cuts, ledger, loss = Decisions(), State.seed(), [], [], {}
    stage = seed(diagram)
    for index, row in enumerate(rows):
        cuts.append((stage, native))
        next_native = native.copy()
        expected_old = native.part_of(row.pair[0]).names.difference(row.pair)
        following, one = run(diagram, stage, next_native, (row,), watch, True)
        possible = tuple(combinations(sorted(expected_old), 2))
        clique_lost = tuple(pair for pair in possible if next_native.part_of(pair[0]) is not next_native.part_of(pair[1]))
        assert clique_lost == tuple(pair for pair in possible if not offers(diagram, following, pair))
        ledger.append({**one["rows"][0], "rank": index + 1, "old_losses": len(clique_lost), **one["watches"].get(row.tag, {})})
        loss[row.tag] = clique_lost
        native, stage = next_native, following
        if index + 1 == cut:
            for group in new:
                assert exact_factor(diagram, stage, group, ordinary(diagram, (group,), 0)) == 30
            compare_actual(equality, "matched_cut", diagram, stage)
    compare_actual(equality, "common_future", diagram, stage)
    return diagram, cuts, ledger, loss


def candidate(rows, change_at, alt, end_at, watch, lost_before, lost_after, source, at):
    diagram = Decisions()
    stage = replace(at, allowed=port_root(diagram, source, at.allowed))
    alt_before = tuple(p for p in lost_before if offers(diagram, stage, p))
    for i in range(change_at, end_at + 1):
        row = rows[i]
        pair = alt if i == change_at else row.pair
        missing = set(pair).difference(stage.live)
        if missing:
            assert i > change_at
            return {"stop": (i + 1, row.tag, "missing", sorted(missing)), "own_watch": own_watch, "own_saved": own_saved}
        if not offers(diagram, stage, pair):
            assert i > change_at
            return {"stop": (i + 1, row.tag, "refused", pair), "own_watch": own_watch, "own_saved": own_saved}
        if i == end_at:
            target_before = tuple(p for p in lost_after if offers(diagram, stage, p))
            nominated_before = offers(diagram, stage, watch[row.tag])
        after = apply(diagram, stage, pair, row.issue)
        if i == change_at:
            own_saved = tuple(p for p in alt_before if offers(diagram, after, p))
            earlier_pair = watch.get(row.tag)
            own_watch = (offers(diagram, stage, earlier_pair), offers(diagram, after, earlier_pair)) if earlier_pair else None
        stage = after
    restored = tuple(p for p in target_before if offers(diagram, stage, p))
    return {"stop": None, "own_watch": own_watch, "own_saved": own_saved, "target_watch": (nominated_before, offers(diagram, stage, watch[rows[end_at].tag])),
            "target_saved": restored}


def census_target(rows, cut, watch, source, cuts, loss, target, sample):
    ending = next(i for i, row in enumerate(rows) if row.tag == target)
    result = {}
    for i, row in enumerate(rows[:cut]):
        before = loss[row.tag]
        if not before:
            continue
        at, native = cuts[i]
        menu = native.part_of(row.pair[0]).names
        alts = [p for p in combinations(sorted(menu), 2) if set(p) != set(row.pair)]
        assert len(alts) == len(menu) * (len(menu) - 1) // 2 - 1
        if sample:
            alts = alts[:sample]
        counts, survivors = Counter(), []
        for alt in alts:
            record = candidate(rows, i, alt, ending, watch, before, loss[target], source, at)
            stop = record["stop"]
            if stop:
                counts[stop[2]] += 1
            elif record["target_saved"]:
                counts["restores_any_target_watch"] += 1
                if record["own_saved"]:
                    counts["also_restores_an_own_watch"] += 1
                if record["own_watch"] == (True, True) and record["target_watch"] == (True, True):
                    counts["restores_both_nominated_watches"] += 1
                survivors.append({"pair": alt, "own_saved_count": len(record.pop("own_saved")),
                                  "target_saved_count": len(record.pop("target_saved")), **record})
            else:
                counts["legal_without_restoration"] += 1
        assert sum(counts[k] for k in ("missing", "refused", "restores_any_target_watch", "legal_without_restoration")) == len(alts)
        live_before_target = cuts[ending][0].live
        result[row.tag] = {"rank": i + 1, "actual_pair": row.pair, "original_loss_count": len(before), "part_size": len(menu),
                           "rivals_tested": len(alts), "source_issue_fully_spent": set(row.issue).isdisjoint(live_before_target),
                           "counts": counts, "restoring_rivals": survivors}
        gc.collect()
    return result


def replay_arm(sensitive, spend, window, sample, equality):
    rows, cut, new, c, watches, rival = build(sensitive, spend, window)
    diagram, cuts, ledger, loss = actual_steps(rows, cut, new, watches, equality)
    targets = {row.tag: len(loss[row.tag]) for row in rows[cut:] if loss[row.tag]}
    expected = {"one": {"test_1_J": 20}, "both": {"test_1_J": 20, "test_2_J": 20},
                "erase": {"test_1_J": 20, "erase_single_4": 36, "test_2_J": 20}}
    assert targets == expected[window]
    assert {r.tag for r in rows[:cut] if loss[r.tag]} == {"seed_5", "source_J"}
    for group in ((6, 7, 8), (12, 13, 14)):
        assert diagram.conjoin(diagram.negate(cuts[4][0].allowed), diagram.negate(mixed(diagram, group))) == 0
    for tag in targets:
        assert watches[tag] in loss[tag]
    tested = {tag: census_target(rows, cut, watches, diagram, cuts, loss, tag, sample) for tag in targets}
    if not sample:
        for tag in targets:
            positive = (sensitive and tag == "test_1_J") or (not sensitive and window == "both" and tag == "test_2_J")
            older = tested[tag]
            assert not older["seed_5"]["restoring_rivals"]
            assert bool(older["source_J"]["restoring_rivals"]) == positive
            assert older["source_J"]["source_issue_fully_spent"] == spend
            if positive:
                case = next(p for p in older["source_J"]["restoring_rivals"] if p["pair"] == rival)
                assert case["own_watch"] == case["target_watch"] == (True, True)
    named_rows = [replace(row, pair=rival) if row.tag == "source_J" else row for row in rows]
    comparison_watches = dict(watches)
    if spend:
        comparison_watches["source_spend_3"] = watches["source_J"]
    d = Decisions()
    _, named = run(d, seed(d), State.seed(), named_rows, comparison_watches, True)
    if spend:
        assert named["watches"]["source_spend_3"]["before_after"] == (True, True)
        assert set(c).isdisjoint(cuts[cut][0].live)
    return {"sensitive_redeemed_first": sensitive, "spent": spend, "cut": cut, "window": window, "readout_receipts": new,
            "literal_named_actual": ledger, "competing_pre_cut_losses": tested, "nominated_earlier_watch": watches["source_J"],
            "nominated_rival": rival, "nominated_rival_replay": named,
            "full_seed_to_cut_price": str(prod(Fraction(r["price"]) for r in ledger[:cut])),
            "common_suffix_price": str(prod(Fraction(r["price"]) for r in ledger[cut:]))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--unspent", action="store_true")
    parser.add_argument("--window", choices=("one", "both", "erase"), default="both")
    args = parser.parse_args()
    equality = {}
    arms = []
    for sensitive in (True, False):
        record = replay_arm(sensitive, not args.unspent, args.window, 6 if args.pilot else 0, equality)
        arms.append(record)
        print(json.dumps(record, separators=(",", ":")), flush=True)
    assert arms[0]["full_seed_to_cut_price"] == arms[1]["full_seed_to_cut_price"]
    assert arms[0]["common_suffix_price"] == arms[1]["common_suffix_price"]
    assert [r["paid"] for r in arms[0]["literal_named_actual"][arms[0]["cut"]:]] == [r["paid"] for r in arms[1]["literal_named_actual"][arms[1]["cut"]:]]


if __name__ == "__main__":
    main()
