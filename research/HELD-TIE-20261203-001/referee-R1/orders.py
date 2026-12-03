"""Replay the saved order recipes, their probabilities and the two schedules.

Run from the repository root with OMP_NUM_THREADS=1 and .venv/bin/python -B.
Pass --pilot for one complete order and a small prefix of the additions.
"""

import argparse
import itertools
import json
import math
import random
import sys
import time
from fractions import Fraction
from pathlib import Path

from pysat.solvers import Solver

from layers import build_height2


HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out"
FOUNDER = (0, 9, 18)


def crossing(knot):
    a, b, c = (value // 3 % 3 for value in knot)
    return a == b and c in (a, (a + 1) % 3)


def joining(knot):
    return knot[0] // 3 != (knot[1] - 9) // 3


ALL = tuple(itertools.product(range(9), range(9, 18), range(18, 27)))
POOL = {knot for knot in ALL if crossing(knot) or joining(knot)}
PAIRS = {knot: frozenset(itertools.combinations(knot, 2)) for knot in ALL}


def eligible(candidates, held):
    pairs = set().union(*(PAIRS[knot] for knot in held))
    return sorted(knot for knot in candidates - held if PAIRS[knot] & pairs)


def gate(stage):
    """Direct faithful reading specialized to three disjoint groups.

    A whole group can take arbitrary bits when the other groups are given
    opposite constants. This also realizes every word on a triple using two
    groups (fix its singleton's group and give the third group the opposite
    bit). Constants by group realize every unequal word on three groups.
    Complementation leaves just the all-zero word to check on each absent
    triple with one member per group. Testing on unused names is harmless.
    """
    clauses = []
    for knot in stage:
        bits = [x + 1 for x in knot]
        clauses.extend((bits, [-v for v in bits]))
    with Solver(bootstrap_with=clauses) as solver:
        for knot in ALL:
            if knot not in stage and not solver.solve(assumptions=[-x - 1 for x in knot]):
                return False
    return True


def replay(order_target, start, seed):
    held = {start}
    order = [start]
    rng = random.Random(seed)
    while held != order_target:
        choices = eligible(order_target, held)
        if not choices:
            raise ValueError("an order ended before exhausting the target")
        knot = rng.choice(choices)
        order.append(knot)
        held.add(knot)
    return order


def order_checks(target, start, seed, saved_rows):
    order = replay(target, start, seed)
    length = len(order)
    gate_at = {n: gate(set(order[:n])) for n in range(1, length + 1)}
    assert all(gate_at.values())
    for row in saved_rows:
        cadence = row["cadence"]
        recorded = [n for n in gate_at if n % cadence == 0 or n == length]
        assert row["reached"] == length
        assert row["every read prefix passes"] == all(gate_at[n] for n in recorded)
    return {"order": order, "seed": seed, "passing_prefixes": sum(gate_at.values()),
            "saved_cadences": [row["cadence"] for row in saved_rows]}


def probability(target, start, q):
    held = {start}
    chance = Fraction(1)
    while held != target:
        choices = eligible(POOL, held)
        chosen = min(target.intersection(choices))
        same_kind = [k for k in choices if joining(k) == joining(chosen)]
        if len(same_kind) != len(choices):
            chance *= q if joining(chosen) else (1 - q)
        chance /= len(same_kind)
        held.add(chosen)
    return math.log10(chance.numerator) - math.log10(chance.denominator)


def compare_registered(stages):
    """Compare a few boundary cases directly with the registered gate."""
    path = HERE.parents[2] / "experiments" / "KNOTS-ALONE-20261111-001A"
    sys.path.insert(0, str(path / "KNOTS-ALONE-20261111-001A-E001_knots_alone_census"))
    from knots_alone import LAWS, read_law_sat

    comparisons = {}
    for name, stage in stages.items():
        distinctions = sorted({v for knot in stage for v in knot})
        index = {v: i for i, v in enumerate(distinctions)}
        compact = sorted(tuple(index[v] for v in k) for k in stage)
        registered = read_law_sat(len(index), compact, LAWS["NAE"])["faithful"]
        assert registered == gate(stage)
        comparisons[name] = registered
    return comparisons


def check_stage(target, rows, saved_weights, pilot):
    assert target <= POOL and len(target) == 48
    recipes = {}
    for row in rows:
        recipes.setdefault((tuple(row["start"]), row["seed"]), []).append(row)
    if pilot:
        recipes = dict(list(recipes.items())[:1])
    orders = [order_checks(target, start, seed, saved)
              for (start, seed), saved in recipes.items()]
    assert len({tuple(map(tuple, entry["order"])) for entry in orders}) == len(orders)
    weights = {}
    for q, saved in saved_weights.items():
        log_weight = probability(target, min(target), Fraction(q))
        assert round(log_weight, 1) == saved
        weights[q] = log_weight
    return {"contains_founder": FOUNDER in target, "orders": orders,
            "distinct_orders": len(orders), "saved_rows": sum(map(len, recipes.values())),
            "log10_chance_of_specified_order": weights}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    begin = time.monotonic()
    replay_record = json.loads((OUT / "replay.json").read_text())
    founder_record = json.loads((OUT / "parts.json").read_text())
    tied = set(build_height2())
    renamed = set(build_height2("founder"))
    exchange = {0: 2, 2: 0, 9: 11, 11: 9}
    assert renamed == {tuple(exchange.get(x, x) for x in k) for k in tied}
    assert FOUNDER == min(renamed) and FOUNDER not in tied
    results = {
        "original": check_stage(tied, replay_record["orders"],
                                replay_record["log10 weight of one order under W_hp(q)"], args.pilot),
    }
    if not args.pilot:
        results["founder_relabelling"] = check_stage(
            renamed, founder_record["orders from the founder"],
            {"0.1": founder_record["log10 weight from the founder, q = 0.1"]}, False)
    choices = eligible(POOL, renamed)
    tested = choices[:10] if args.pilot else choices
    accepted = [k for k in tested if gate(renamed | {k})]
    assert accepted
    crossing_check = {"founder_stage": renamed}
    if not args.pilot:
        denied = next(k for k in choices if k not in accepted)
        crossing_check.update({"last_single_birth_before_target": renamed - {
            tuple(results["founder_relabelling"]["orders"][0]["order"][-1])},
            "accepted_addition": renamed | {accepted[0]}, "refused_addition": renamed | {denied}})
    results["registered_gate_spot_check"] = compare_registered(crossing_check)
    results["next_birth"] = {"eligible": len(choices), "tested": len(tested),
                             "passing": accepted,
                             "passing_joining": sum(map(joining, accepted)),
                             "eligible_joining": sum(map(joining, choices))}
    results["cadence_2"] = {
        "saved_reads_at_sizes": list(range(2, 49, 2)),
        "complete_batch_sizes_before_target": list(range(3, 48, 2)),
        "target_size": len(renamed), "next_checked_size": len(renamed) + 1,
        "can_end_an_accepted_batch_at_target": False,
        "can_be_first_birth_of_accepted_pair": bool(accepted),
    }
    results["pool"] = {"crossing": sum(map(crossing, POOL)), "joining": sum(map(joining, POOL)),
                       "excluded": len(ALL) - len(POOL)}
    first = eligible(POOL, {FOUNDER})
    results["pool"]["eligible_at_founder"] = len(first)
    results["pool"]["joining_at_founder"] = sum(map(joining, first))
    results["seconds"] = round(time.monotonic() - begin, 3)
    if args.pilot:
        print("Pilot", results["seconds"], "seconds;", len(accepted), "of", len(tested), "additions pass")
    else:
        (HERE / "orders.json").write_text(json.dumps(results, indent=1) + "\n")
        print("Full check", results["seconds"], "seconds;", len(accepted), "of", len(choices), "additions pass")


if __name__ == "__main__":
    main()
