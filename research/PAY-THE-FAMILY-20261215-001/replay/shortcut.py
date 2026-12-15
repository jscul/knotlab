"""Exhaust the older g0 rivals under a single competing sibling payment."""

import argparse
from collections import Counter
from fractions import Fraction
from itertools import combinations
import json
from math import prod
from pathlib import Path

from repeat import plan
from turns import add, ranks
from last import Diagram, checked, pay, row, snapshot, watch_status
from fresh import odds_at_fixed_exterior
from replay import factor, pair_weight
from retired_guard import native_lost


def tape_for(kind, paid_sibling=None):
    base, watches, shapes, _, _, releases = plan("g", 2, False)
    names = {}
    tape = []
    c = dict(base)["g0"].fresh
    sibling = paid_sibling or {"bare": None, "neutral": c[:2], "cutoff": (shapes["g0"][0][1], c[0])}[kind]
    for label, payment in base:
        pair = tuple(names.get(n, n) for n in (payment.x, payment.y))
        fresh = add(tape, label, pair)
        names.update(zip(payment.fresh, fresh, strict=True))
        if label == "g1" and sibling:
            add(tape, "sibling", sibling)
    mapped_watches = {label: tuple(names.get(n, n) for n in pair) for label, pair in watches.items()}
    return tape, mapped_watches, shapes, releases


def replay_rival(d, stage, tape, start, end, rival, watch, losses, named_target):
    source = checked(d, stage, row(start, rival), reverse=True)
    own = tuple(watch_status(d, item, watch) for item in (stage, source))
    compared = source
    through = []
    snapshots = {}
    for label, payment in tape[start:end]:
        old = compared
        compared, failure = pay(d, old, payment, reverse=True)
        if failure:
            return {"source_watch": own, "paid": through, "stop": (label, (payment.x, payment.y), failure),
                    "restored_target_watches": (), "named_target": False}, snapshots
        through.append(label)
        snapshots[label] = compared
    restored = tuple(w for w in losses if all(watch_status(d, step, w) == "offered" for step in (old, compared)))
    return {"source_watch": own, "paid": through, "stop": None, "restored_target_watches": restored,
            "named_target": named_target in restored}, snapshots


def exact_prices(entries, acting_parts, age_source):
    source = entries[age_source]
    family = acting_parts[age_source].difference(source["pair"]).union(source["issue"])
    actual, local = [], []
    for label, info in entries.items():
        if info["rank"] <= source["rank"]:
            continue
        actual.append(info["global_price"])
        if info["pair"][0] not in family:
            assert info["pair"][1] not in family
            continue
        assert set(info["pair"]) <= family
        rate = Fraction(2, len(family) * (info["size"] - 1))
        local.append((label, rate))
        family = family.difference(info["pair"]).union(info["issue"])
    return {"global": prod(actual), "whole_family": prod(p for _, p in local), "family_rows": local}


def test(kind, pilot=False, paid_sibling=None):
    d = Diagram()
    tape, watches, shapes, releases = tape_for(kind, paid_sibling)
    index = ranks(tape)
    stage = snapshot(d)
    states = [stage]
    acting_parts, entries = {}, {}
    losses = {}
    for rank, (label, payment) in enumerate(tape, 1):
        before = stage
        pair = payment.x, payment.y
        acting_parts[label] = frozenset(before[1].state.part_of(pair[0]).names)
        stage = checked(d, before, payment)
        if label in watches:
            assert tuple(watch_status(d, step, watches[label]) for step in (before, stage)) == ("offered", "refused")
            losses[label] = native_lost(before[1], stage[1], payment)
            assert tuple(sorted(watches[label])) in losses[label]
        entries[label] = {"rank": rank, "pair": pair, "issue": payment.fresh, "whole": len(before[0][1]),
                          "size": len(acting_parts[label]), "global_price": pair_weight(before[1].state, pair)}
        states.append(stage)

    cut, next_cut, end = (index[key] for key in ("g0", "g1", "g2"))
    rivals = [pair for pair in combinations(sorted(acting_parts["g0"]), 2) if pair != entries["g0"]["pair"]]
    assert len(rivals) == 90
    t, a, b = shapes["g0"]
    if pilot:
        rivals = [a[:2], (t[0], b[-1]), (t[1], a[0])]
    gate = Counter()
    alternatives = []
    new_r = releases["g1"][0]
    for rival in rivals:
        comparison, snapshots = replay_rival(d, states[cut - 1], tape, cut, end, rival,
                                              watches["g0"], losses["g2"], watches["g2"])
        source_strong = comparison["source_watch"] == ("offered", "offered")
        if "g1" in snapshots:
            gate["legal_through_g1"] += 1
        if "sibling" in snapshots:
            gate["legal_through_sibling"] += 1
        if comparison["stop"]:
            gate[comparison["stop"][2]] += 1
        else:
            gate["legal_through_g2"] += 1
        if comparison["restored_target_watches"]:
            gate["rescues_any_g2_watch"] += 1
            gate["strong_rescues_any_g2_watch"] += source_strong
        if comparison["named_target"]:
            gate["rescues_named_g2_watch"] += 1
            gate["strong_rescues_named_g2_watch"] += source_strong
        checked_even = False
        if b[-1] in rival and "g1" in snapshots:
            factor(d, snapshots["g1"][0], new_r, {2, 4})
            checked_even = True
        isolated_after_cutoff = False
        if kind == "cutoff" and "sibling" in snapshots:
            factor(d, snapshots["sibling"][0], new_r, {2, 4})
            gate["independent_even_release_after_cutoff"] += 1
            isolated_after_cutoff = True
        full_odd = False
        if comparison["restored_target_watches"]:
            last_cut = "sibling" if kind != "bare" else "g1"
            assert odds_at_fixed_exterior(d, snapshots[last_cut][0], new_r)
            gate["full_odd_release_before_g2_preparation"] += 1
            full_odd = True
        elif kind == "bare" and "g1" in snapshots:
            factor(d, snapshots["g1"][0], new_r, {2, 4})
            gate["independent_even_release_at_g1"] += 1
        alternatives.append({"rival": rival, "g1_release_verified_even": checked_even,
                             "even_release_at_cutoff": isolated_after_cutoff, "full_odd_release_before_g2": full_odd,
                             **comparison})

    adjacent = []
    for source, target, start, stop in (("g0", "g1", cut, next_cut), ("g1", "g2", next_cut, end)):
        compare, _ = replay_rival(d, states[start - 1], tape, start, stop, shapes[source][1][:2],
                                  watches[source], losses[target], watches[target])
        assert compare["stop"] is None and compare["named_target"], (kind, source, target, compare)
        assert compare["source_watch"] == ("offered", "offered")
        adjacent.append({"source": source, "target": target, "rival": shapes[source][1][:2],
                         "named_watch": watches[target], **compare})
    if not pilot and paid_sibling is None:
        assert (gate["rescues_any_g2_watch"] == 0) == (kind == "cutoff")
    return {"kind": kind, "counts": gate, "alternatives": alternatives, "named_ledger": entries,
            "actual_source_watches": watches, "all_actual_g2_losses": losses["g2"],
            "adjacent_links": adjacent, "prices_from_g0": exact_prices(entries, acting_parts, "g0"),
            "prices_from_g1": exact_prices(entries, acting_parts, "g1")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    evidence = [test(kind, args.pilot) for kind in ("bare", "neutral", "cutoff")]
    rendered = json.dumps(evidence, default=str, indent=2) + "\n"
    if args.output:
        args.output.write_text(rendered)
    else:
        print(rendered, end="")


if __name__ == "__main__":
    main()
