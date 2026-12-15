"""Literal B460 replays, with observed watches and prices under the complete menus."""

import argparse
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
import gc
from itertools import combinations
import json
from pathlib import Path
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "PASS-THE-ODDS-20261214-001/repeat"))
from replay import Decisions, apply, offers, seed, six


@dataclass(frozen=True)
class Row:
    tag: str
    pair: tuple
    output: tuple


PAIRS = {"seed_double": (1, 2), "open_Z": (3, 9), "open_spare": (4, 15),
         "d1": (5, 6), "f1": (27, 10), "d2": (11, 12), "f2": (39, 28),
         "F1_double_1": (33, 34), "F1_double_2": (35, 36), "F1_double_3": (37, 38),
         "F2_double_1": (45, 46), "F2_double_2": (47, 48), "F2_double_3": (49, 50),
         "d3": (29, 30), "f3": (87, 40)}
BASE = tuple(Row(tag, pair, six(9 + 6 * j)) for j, (tag, pair) in enumerate(PAIRS.items()))
WATCHES = {"f1": (7, 32), "f2": (13, 44), "f3": (31, 92)}
TIMES = ("before_d3", "after_d3", "unspent")
NAMED = {"actual": (None, None), "replace_K1_at_f1": ("f1", (21, 10)),
         "replace_K1_at_f2": ("f2", (39, 21)), "replace_other_at_f1": ("f1", (27, 21)),
         "replace_other_at_f2": ("f2", (21, 28))}


def schedule(timing, change=(None, None), omit=None):
    prefix, retiring, tail = BASE[:7], BASE[7:13], BASE[13:]
    orders = {"before_d3": prefix + retiring + tail, "after_d3": prefix + tail[:1] + retiring + tail[1:],
              "unspent": prefix + tail}
    tag, replacement = change
    return [Row(r.tag, replacement, r.output) if r.tag == tag else r
            for r in orders[timing] if r.tag != omit]


def menu(diagram, stage):
    """Read complete menus from literal missing words, by physical issue symmetry."""
    live = set(stage.live)
    groups = [tuple(n for n in knot.issued if n in live) for knot in stage.knots]
    groups = [g for g in groups if g]
    assert sum(map(len, groups)) == len(live)
    adj = [{i} for i in range(len(groups))]
    for i, group in enumerate(groups):
        if len(group) > 1:
            assert offers(diagram, stage, group[:2])
        for j in range(i):
            if offers(diagram, stage, (group[0], groups[j][0])):
                adj[i].add(j)
                adj[j].add(i)
    assert all(adj[i] == adj[j] for i in range(len(groups)) for j in adj[i])
    groups_of_names = {frozenset(n for j in equivalent for n in groups[j]) for equivalent in adj}
    assert all(len(part) > 1 for part in groups_of_names)
    return {n: part for part in groups_of_names for n in part}


def status(diagram, stage, pair):
    if not set(pair) <= set(stage.live):
        return "missing"
    return "offered" if offers(diagram, stage, pair) else "refused"


def change_in_watches(diagram, before, after):
    return {label: (status(diagram, before, watch), status(diagram, after, watch))
            for label, watch in WATCHES.items()}


def lost_meetings(before_parts, after_parts, pair):
    survivors = before_parts[pair[0]].difference(pair)
    multiplicities = Counter(after_parts[n] for n in survivors)
    return sum(a * b for a, b in combinations(multiplicities.values(), 2))


def final_outcome(steps):
    last = steps[-1]
    if last["status"] != "paid":
        return last["status"] + "_payment"
    assert last["tag"] == "f3"
    before, after = last["watches"]["f3"]
    if before == "missing" or after == "missing":
        return "watch_missing"
    if before != "offered":
        return "watch_already_refused"
    return "fresh_loss" if after == "refused" else "watch_kept"


def replay(rows, priced=True, counted_return=None, diagram=None, prefix=None):
    if prefix is None:
        diagram = Decisions() if diagram is None else diagram
        stage = seed(diagram)
        steps = []
        cached_parts = menu(diagram, stage) if priced else None
    else:
        stage, cached_parts = prefix
        steps = []
    weight = Fraction(1)
    before_f3 = None
    for row in rows:
        if row.tag == "f3":
            before_f3 = stage
        assert len(set(row.pair)) == 2
        permitted = status(diagram, stage, row.pair)
        step = {"tag": row.tag, "pair": row.pair, "issued": row.output}
        if permitted != "offered":
            step.update(status=permitted, missing=sorted(set(row.pair) - set(stage.live)))
            steps.append(step)
            break
        after = apply(diagram, stage, row.pair, row.output)
        assert after.allowed not in (0, 1)
        step["status"] = "paid"
        if priced or row.tag in WATCHES:
            step["watches"] = change_in_watches(diagram, stage, after)
        if priced or row.tag == counted_return:
            before_parts = cached_parts if cached_parts is not None else menu(diagram, stage)
            after_parts = menu(diagram, after)
            step["old_losses"] = lost_meetings(before_parts, after_parts, row.pair)
            if priced:
                part = before_parts[row.pair[0]]
                assert before_parts[row.pair[1]] == part
                n, s = len(stage.live), len(part)
                price = Fraction(2, n * (s - 1))
                step.update(eligible=n, serving=s, named_price=price,
                            parts_after=sorted(map(len, set(after_parts.values()))))
                weight *= price
                cached_parts = after_parts
            else:
                cached_parts = None
        else:
            cached_parts = None
        stage = after
        steps.append(step)
    result = {"outcome": final_outcome(steps), "steps": steps}
    if priced:
        result["paid_prefix_price"] = weight
        result["named_price"] = weight if steps[-1]["status"] == "paid" else Fraction(0)
    return result, before_f3, stage


def named_replays():
    results = {}
    for scenario, change in NAMED.items():
        diagram = Decisions()
        trials = {}
        end_states = {}
        for timing in TIMES:
            trial, before, after = replay(schedule(timing, change), diagram=diagram)
            trials[timing] = trial
            end_states[timing] = (before, after)
            if before is not None:
                receipts = set(range(33, 39)).union(range(45, 51))
                if timing == "unspent":
                    assert receipts <= set(before.live)
                else:
                    assert receipts.isdisjoint(before.live)
        a, b = (end_states[t][0] for t in ("before_d3", "after_d3"))
        if a is not None and b is not None:
            assert set(a.live) == set(b.live) and a.allowed == b.allowed
        if all(trials[t]["steps"][-1]["status"] == "paid" for t in ("before_d3", "after_d3")):
            a, b = (end_states[t][1] for t in ("before_d3", "after_d3"))
            assert set(a.live) == set(b.live) and a.allowed == b.allowed
        results[scenario] = trials
        gc.collect()
    for timing in TIMES:
        assert results["actual"][timing]["outcome"] == "fresh_loss"
        assert results["replace_K1_at_f1"][timing]["outcome"] == "watch_kept"
        assert results["replace_K1_at_f2"][timing]["outcome"] == "watch_kept"
    return results


def omissions():
    output = {}
    for tag, receipt in (("f1", (33, 34)), ("f2", (45, 46))):
        trials = {}
        for timing in TIMES:
            trial, _, _ = replay(schedule(timing, omit=tag))
            if timing == "unspent":
                assert trial["outcome"] == "watch_kept"
            else:
                failed = trial["steps"][-1]
                assert failed["status"] == "missing" and tuple(failed["missing"]) == receipt
            trials[timing] = trial
        output[tag] = trials
    return output


def rival_case(tag, pair, original, diagram, stage, preparts, suffix):
    variables = [Row(tag, pair, suffix[0].output), *suffix[1:]]
    trace, _, _ = replay(variables, priced=False, counted_return=tag,
                         diagram=diagram, prefix=(stage, preparts))
    varied = trace["steps"][0]
    assert varied["status"] == "paid"
    watch_before, watch_after = varied["watches"][tag]
    assert watch_before == "offered"
    earlier = {"refused": "watch_lost", "offered": "watch_kept", "missing": "watch_missing"}[watch_after]
    return {"pair": pair, "shares_an_original_payer": bool(set(pair) & set(original)),
            "earlier_old_losses": varied["old_losses"], "earlier_own_watch": earlier,
            "outcome": trace["outcome"], "last_tested": trace["steps"][-1]["tag"]}


def rival_census(tag, pilot):
    prefix = BASE[:next(i for i, row in enumerate(BASE) if row.tag == tag)]
    suffix = BASE[len(prefix):]
    assert suffix[0].tag == tag
    original = suffix[0].pair
    prefix_diagram = Decisions()
    stage = seed(prefix_diagram)
    for row in prefix:
        assert status(prefix_diagram, stage, row.pair) == "offered"
        stage = apply(prefix_diagram, stage, row.pair, row.output)
    preparts = menu(prefix_diagram, stage)
    part = preparts[original[0]]
    assert part == preparts[original[1]]
    all_pairs = [p for p in combinations(sorted(part), 2) if set(p) != set(original)]
    if pilot:
        all_pairs = all_pairs[:pilot]
    measured = []
    for j, pair in enumerate(all_pairs, 1):
        diagram = Decisions()
        diagram.nodes = prefix_diagram.nodes.copy()
        diagram.unique = prefix_diagram.unique.copy()
        diagram.negations = prefix_diagram.negations.copy()
        diagram.conjunctions = prefix_diagram.conjunctions.copy()
        measured.append(rival_case(tag, pair, original, diagram, stage, preparts, suffix))
        if j % 16 == 0:
            gc.collect()
    outcomes, breakdown, representatives = Counter(), Counter(), {}
    for case in measured:
        final = case["outcome"]
        if final in ("missing_payment", "refused_payment"):
            final += "_at_" + case["last_tested"]
        kind = ("shared_payer" if case["shares_an_original_payer"] else "disjoint_pair",
                "some_earlier_loss" if case["earlier_old_losses"] else "no_earlier_loss",
                case["earlier_own_watch"], final)
        outcomes[final] += 1
        breakdown[kind] += 1
        representatives.setdefault(kind, case)
    counts = []
    for kind, count in sorted(breakdown.items()):
        case = representatives[kind]
        sample = dict(case)
        if case["outcome"] == "fresh_loss" or (case["outcome"] == "watch_kept" and not case["earlier_old_losses"]):
            trace, _, _ = replay(schedule("before_d3", (tag, case["pair"])))
            assert trace["outcome"] == case["outcome"]
            sample["named_price"] = trace["named_price"]
            sample["prices_each_draw"] = [step["named_price"] for step in trace["steps"]]
        counts.append({"classification": kind, "count": count, "example": sample})
    return {"return": tag, "eligible_before": len(stage.live), "acting_part": len(part),
            "all_pairs_in_part": len(part) * (len(part) - 1) // 2, "alternatives_checked": len(measured),
            "outcomes": outcomes, "joint_breakdown": counts,
            "no_any_earlier_split_final_loss": sum(c["earlier_old_losses"] == 0 and c["outcome"] == "fresh_loss"
                                                   for c in measured),
            "own_earlier_watch_kept_final_loss": sum(c["earlier_own_watch"] == "watch_kept" and c["outcome"] == "fresh_loss"
                                                      for c in measured)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", type=int, default=0, help="Number of alternatives at each return")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    started = perf_counter()
    named = named_replays()
    omitted = omissions()
    print(f"Named timing and omissions: {perf_counter() - started:.3f} s", flush=True)
    results = []
    for key in ("f1", "f2"):
        start = perf_counter()
        census = rival_census(key, args.pilot)
        results.append(census)
        print(key, census["alternatives_checked"], dict(census["outcomes"]),
              census["no_any_earlier_split_final_loss"], census["own_earlier_watch_kept_final_loss"],
              f"{perf_counter() - start:.3f} s", flush=True)
    data = {"pilot": args.pilot, "watches": WATCHES, "named_replays": named,
            "omissions": omitted, "rival_census": results}
    if args.output:
        args.output.write_text(json.dumps(data, default=str, separators=(",", ":")) + "\n")
