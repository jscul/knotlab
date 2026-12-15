"""Attack the no-rescue claim for a cross of two ordinary mixed triples."""

import argparse
from collections import Counter
from itertools import combinations
import json
from math import comb
from pathlib import Path
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "PASS-THE-ODDS-20261214-001/repeat"))
from replay import Decisions, Knot, Stage, apply, offers, six, truth


FIXTURES = ((3, 3, 4), (3, 3, 6), (3, 3, 3, 3), (3, 3, 3))


def ordinary(sizes, parity):
    d = Decisions()
    groups = []
    start = 1
    for size in sizes:
        groups.append(tuple(range(start, start + size)))
        start += size
    live = tuple(range(1, start))
    missing = truth(d, live, range(parity, len(live) + 1, 2))
    for group in groups:
        missing = d.conjoin(missing, truth(d, group, range(1, len(group))))
    stage = Stage(tuple(Knot((), group) for group in groups), live, d.negate(missing))
    return d, stage, groups


def pair_classes(stage, names):
    """One representative per surviving issuer pair with the exact number of pairs."""
    groups = [tuple(n for n in k.issued if n in names) for k in stage.knots]
    groups = [g for g in groups if g]
    assert sum(map(len, groups)) == len(names)
    within = [(g[:2], comb(len(g), 2)) for g in groups if len(g) > 1]
    between = [((a[0], b[0]), len(a) * len(b)) for a, b in combinations(groups, 2)]
    assert sum(m for _, m in within + between) == comb(len(names), 2)
    return within + between


def state(diagram, stage, pair):
    if not set(pair) <= set(stage.live):
        return "missing"
    return "offered" if offers(diagram, stage, pair) else "refused"


def losses(d, previous, current, family):
    watched = pair_classes(current, family)
    return [(w, m) for w, m in watched if offers(d, previous, w) and not offers(d, current, w)]


def check_watches(d, rivals, paid, watched, stats, examples):
    if not watched:
        return
    paid_count = 1
    for _, _, multiplicity in paid:
        paid_count *= multiplicity
    stats["paid_tapes_with_loss"] += paid_count
    stats["lost_watches"] += paid_count * sum(m for _, m in watched)
    for rival_pair, rival_stage in rivals:
        terminal = rival_stage
        status = ""
        for index, (next_pair, fresh, _) in enumerate(paid, 1):
            comparison = state(d, terminal, next_pair)
            if comparison != "offered":
                status = f"step_{index}_input_{comparison}"
                break
            before = terminal
            terminal = apply(d, before, next_pair, fresh)
        if status:
            stats[status] += paid_count * sum(m for _, m in watched)
            continue
        for watch, multiplicity in watched:
            piece = paid_count * multiplicity
            old_status, new_status = state(d, before, watch), state(d, terminal, watch)
            if "missing" in (old_status, new_status):
                status = "watch_missing"
            elif old_status != "offered":
                status = "watch_already_refused"
            elif new_status == "offered":
                status = "rescued"
            else:
                status = "watch_still_lost"
            stats[status] += piece
            if status not in examples:
                examples[status] = {"rival": rival_pair, "later_paid_pairs": [p for p, _, _ in paid],
                                    "watch": watch, "rival_before": old_status, "rival_after": new_status}


def census(sizes, p, pilot):
    d, initial, groups = ordinary(sizes, p)
    actual_inputs = (groups[0][0], groups[1][0])
    fresh = six(len(initial.live) + 1)
    actual = apply(d, initial, actual_inputs, fresh)
    rivals = []
    for pair in combinations(initial.live, 2):
        assert offers(d, initial, pair)
        if pair != actual_inputs:
            rivals.append((pair, apply(d, initial, pair, fresh)))
    family = set(fresh).union(*groups[2:])
    excluded = set(groups[0][1:]) | set(groups[1][1:])
    assert family | excluded == set(actual.live)
    assert family.isdisjoint(excluded)
    assert all(not offers(d, actual, (a, b)) for a in excluded for b in family)
    first_stats, second_stats = Counter(), Counter()
    first_examples, second_examples = {}, {}
    classes = pair_classes(actual, family)
    for first, first_mult in classes[:pilot] if pilot else classes:
        if not offers(d, actual, first):
            continue
        one_fresh = six(len(initial.live) + 7)
        one = apply(d, actual, first, one_fresh)
        family1 = family.difference(first).union(one_fresh)
        first_stats["legal_paid_tapes"] += first_mult
        check_watches(d, rivals, ((first, one_fresh, first_mult),), losses(d, actual, one, family1),
                      first_stats, first_examples)
        for second, second_mult in pair_classes(one, family1):
            if not offers(d, one, second):
                continue
            two_fresh = six(len(initial.live) + 13)
            two = apply(d, one, second, two_fresh)
            family2 = family1.difference(second).union(two_fresh)
            second_stats["legal_paid_tapes"] += first_mult * second_mult
            check_watches(d, rivals, ((first, one_fresh, first_mult), (second, two_fresh, second_mult)),
                          losses(d, one, two, family2), second_stats, second_examples)
    for stats in (first_stats, second_stats):
        assert sum(v for k, v in stats.items() if k.startswith(("step_", "watch_")) or k == "rescued") == (
            len(rivals) * stats["lost_watches"])
    return {"sizes": sizes, "incoming_parity": p, "rivals": len(rivals),
            "algebraic_odd_size_control": sum(sizes) % 2 == 1,
            "one_later_payment": dict(first_stats), "two_later_payments": dict(second_stats),
            "one_payment_examples": first_examples, "two_payment_examples": second_examples,
            "peak_nodes": len(d.nodes)}


def hand_control():
    """A double on the unused six, followed by a real later loss at the four."""
    d, initial, groups = ordinary((3, 3, 4, 6), 0)
    A, B, C, unused = groups
    W, U, X = (six(i) for i in (17, 23, 29))
    actual = apply(d, initial, (A[0], B[0]), W)
    rival = apply(d, initial, unused[:2], W)
    first, second, watch = C[:2], (U[0], W[0]), (C[2], U[1])
    for initial_branch in (actual, rival):
        assert offers(d, initial_branch, first)
        one = apply(d, initial_branch, first, U)
        assert offers(d, one, watch) and offers(d, one, second)
        two = apply(d, one, second, X)
        assert state(d, two, watch) == "refused"
    return {"sizes": (3, 3, 4, 6), "actual": (A[0], B[0]), "rival": unused[:2],
            "same_later_inputs": (first, second), "watch": watch, "both_routes": ("offered", "refused")}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", type=int, default=0)
    args = parser.parse_args()
    for sizes in FIXTURES[:1] if args.pilot else FIXTURES:
        for parity in (0, 1):
            started = perf_counter()
            result = census(sizes, parity, args.pilot)
            result["seconds"] = round(perf_counter() - started, 3)
            print(json.dumps(result, separators=(",", ":")), flush=True)
    print(json.dumps({"hand_control": hand_control()}), flush=True)
