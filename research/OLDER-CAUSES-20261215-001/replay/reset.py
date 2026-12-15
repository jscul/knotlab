"""Seed replays of the four-single reset and a J redemption control."""

import argparse
from collections import Counter
from dataclasses import replace
from fractions import Fraction
from itertools import combinations
import gc
import json
from math import comb, prod
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "ONE-HIDDEN-SUM-20261214-001/physical"))
from orders import Decisions, State, Tape, apply, exact_factor, offers, opening, ordinary, parity, port_root, run, seed


def build(guarded):
    tape, ready = opening()
    protected_family_start = len(tape.rows)
    first = tape.pay("first_double", *ready[:2])
    checks = {}
    if guarded:
        partner = ready[2]
        for i in range(4):
            new = tape.pay(f"single_{i + 1}", first[i], partner)
            partner = new[0]
        old_pair = first[4:]
    else:
        second = tape.pay("second_double", *ready[2:4])
        tape.pay("J_loss", first[0], second[0])
        checks["J_loss"] = ready[4], first[5]
        old_pair = ready[4:]
    returned = tape.pay("redemption", *old_pair)
    cut = len(tape.rows)
    a = tape.pay("probe_A", *returned[:2])
    b = tape.pay("probe_B", *returned[2:4])
    tape.pay("probe_cross", a[0], b[0])
    checks["probe_cross"] = returned[4], a[1]
    return tape.rows, protected_family_start, cut, returned, checks


def fixed_actual(rows, cut, returned, checks):
    diagram, native = Decisions(), State.seed()
    stage = seed(diagram)
    snapshots, prices = [], []
    for index, row in enumerate(rows):
        snapshots.append((stage, native))
        following = native.copy()
        older = native.part_of(row.pair[0]).names.difference(row.pair)
        after, ledger = run(diagram, stage, following, (row,), checks, True)
        expected = tuple(pair for pair in combinations(sorted(older), 2) if following.part_of(pair[0]) is not following.part_of(pair[1]))
        assert expected == tuple(pair for pair in combinations(sorted(older), 2) if not offers(diagram, after, pair))
        prices.append({"rank": index + 1, **ledger["rows"][0], "old_losses": len(expected), **ledger["watches"].get(row.tag, {})})
        if index + 1 == cut:
            assert exact_factor(diagram, after, returned, ordinary(diagram, (returned,), 0)) == 30
        stage, native = after, following
    assert prices[-1]["before_after"] == (True, False)
    return diagram, snapshots, prices


def read_return(diagram, stage, returned):
    missing = diagram.negate(stage.allowed)
    sectors = tuple(q for q in (0, 1) if diagram.conjoin(missing, parity(diagram, returned, q)))
    independent_even = sectors == (0,)
    if independent_even:
        assert exact_factor(diagram, stage, returned, ordinary(diagram, (returned,), 0)) == 30
    return {"parities": sectors, "independent_even_mixed": independent_even}


def variant(rows, cut, returned, watches, prior, index, alt, omit=False):
    source, prefix = prior
    diagram = Decisions()
    stage = replace(prefix, allowed=port_root(diagram, source, prefix.allowed))
    observed, reset, kept_stop = {}, None, None
    for i in range(index, len(rows)):
        row = rows[i]
        if i == index and omit:
            continue
        pair = alt if i == index else row.pair
        missing = set(pair).difference(stage.live)
        if missing or not offers(diagram, stage, pair):
            kept_stop = {"rank": i + 1, "label": row.tag, "why": "missing" if missing else "refused",
                         "missing": sorted(missing), "requested": pair}
            break
        after = apply(diagram, stage, pair, row.issue)
        if row.tag in watches:
            watch = watches[row.tag]
            observed[row.tag] = [("missing" if set(watch).difference(s.live) else offers(diagram, s, watch))
                                 for s in (stage, after)]
        if i + 1 == cut:
            reset = read_return(diagram, after, returned)
        stage = after
    return {"stop": kept_stop, "redemption": reset, "watches": observed}


def census(rows, cut, returned, watches, diagram, snapshots, pilot):
    rivals = {}
    omit = {}
    no_alt_at_cut = snapshots[cut - 1][1].part_of(rows[cut - 1].pair[0])
    assert no_alt_at_cut.names == frozenset(rows[cut - 1].pair)
    for index, row in enumerate(rows[:cut - 1]):
        stage, native = snapshots[index]
        names = native.part_of(row.pair[0]).names
        alts = [pair for pair in combinations(sorted(names), 2) if set(pair) != set(row.pair)]
        assert len(alts) == comb(len(names), 2) - 1
        counts = Counter()
        saved = []
        for alternative in alts[:3] if pilot else alts:
            v = variant(rows, cut, returned, watches, (diagram, stage), index, alternative)
            if v["redemption"] is None:
                key = v["stop"]["why"] + "_before_redemption"
            elif v["redemption"]["independent_even_mixed"]:
                key = "exact_even_redemption"
            else:
                key = "odd_available_at_redemption"
            counts[key] += 1
            if v["redemption"] is not None:
                after = v["watches"].get("probe_cross")
                if v["stop"] is None:
                    counts["probe_paid"] += 1
                if after == [True, True]:
                    counts["later_watch_saved"] += 1
                if v["redemption"]["independent_even_mixed"]:
                    assert v["stop"] is None and after == [True, False]
                if key == "odd_available_at_redemption":
                    saved.append({"replacement": alternative, **v})
        rivals[row.tag] = {"rank": index + 1, "paying_part_size": len(names), "available_rivals": len(alts),
                           "rivals_tested": min(3, len(alts)) if pilot else len(alts), "counts": counts, "odd_rivals": saved}
        omit[row.tag] = variant(rows, cut, returned, watches, (diagram, stage), index, None, omit=True)
        gc.collect()
    return rivals, omit


def study(guarded, pilot=False):
    rows, start, cut, returned, watches = build(guarded)
    diagram, snapshots, prices = fixed_actual(rows, cut, returned, watches)
    rivals, omissions = census(rows, cut, returned, watches, diagram, snapshots, pilot)
    seed_to_cut = prod(Fraction(r["price"]) for r in prices[:cut])
    global_from_six = prod(Fraction(r["price"]) for r in prices[start:cut])
    family_from_six = prod(Fraction(2, (6 + 4 * i) * (row["s"] - 1)) for i, row in enumerate(prices[start:cut]))
    if not pilot:
        if guarded:
            assert not any(v["odd_rivals"] for v in rivals.values())
            assert all(v["redemption"] is None or v["redemption"]["independent_even_mixed"] for v in omissions.values())
        else:
            named = next(x for x in rivals["J_loss"]["odd_rivals"] if x["replacement"] == (45, 49))
            assert named["watches"] == {"J_loss": [True, True], "probe_cross": [True, True]}
    return {"word": "four_singles" if guarded else "J", "origin": start, "redemption_rank": cut, "returned": returned,
            "price_seed_to_redemption": str(seed_to_cut), "price_global_from_E6": str(global_from_six),
            "price_family_from_E6": str(family_from_six), "actual": prices,
            "by_changed_payment": rivals, "literal_omissions": omissions}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    for guarded in (True, False):
        print(json.dumps(study(guarded, args.pilot), separators=(",", ":")), flush=True)


if __name__ == "__main__":
    main()
