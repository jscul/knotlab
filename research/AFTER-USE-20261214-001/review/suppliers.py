"""All physical alternatives on the two earlier births, with named outputs fixed."""

import argparse
from collections import Counter
from fractions import Fraction
from itertools import combinations
import json
from pathlib import Path
import sys

RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "TOUCH-THE-CHANGE-20261214-001/review"))
from insert import loss, offered, parts, row, where


PAIRS = [(1, 2), (3, 9), (4, 15), (5, 6), (27, 10), (11, 12),
         (39, 28), (33, 34), (35, 36), (37, 38), (45, 46), (47, 48),
         (49, 50), (29, 30), (87, 40)]
WATCHES = {4: (7, 32), 6: (13, 44), 14: (31, 92)}
FULL = list(range(len(PAIRS)))


def payment_price(tape, pair):
    holding = where(tape, pair[0])
    return Fraction(2, sum(map(len, parts(tape))) * (len(holding) - 1))


def replay(order, changes=None):
    changes = changes or {}
    tape = ()
    p = Fraction(1)
    observed = {}
    for i in order:
        pair = changes.get(i, PAIRS[i])
        status = offered(tape, pair)
        if status != "yes":
            return {"first_failure": [i + 1, list(pair), status], "watches": observed}
        p *= payment_price(tape, pair)
        next_tape = tape + (row(i, pair),)
        if i in WATCHES:
            w = WATCHES[i]
            observed[i + 1] = {
                "watch": [offered(tape, w), offered(next_tape, w)],
                "some_old_separation": loss(tape, next_tape, pair[0])
            }
        tape = next_tape
    return {"price": str(p), "watches": observed}


def census(index, limit):
    tape = tuple(row(i, p) for i, p in enumerate(PAIRS[:index]))
    candidates = [p for part in parts(tape) for p in combinations(sorted(part), 2)]
    classes = Counter()
    examples = {}
    for p in candidates[:limit]:
        r = replay(FULL, {index: p})
        key = ("failed at " + str(r["first_failure"][0]) + " " + r["first_failure"][2]
               if "first_failure" in r else
               f"earlier separation {int(r['watches'][index+1]['some_old_separation'])}, "
               f"last {'/'.join(r['watches'][15]['watch'])}")
        classes[key] += 1
        if key not in examples:
            examples[key] = {"pair": list(p), **r}
    return {"offered": len(candidates), "tested": sum(classes.values()),
            "classes": dict(sorted(classes.items())), "representatives": examples}


def run(pilot=False):
    changes = {"actual": {}, "changed fifth": {4: (21, 10)}, "other fifth": {4: (27, 21)},
               "changed seventh": {6: (39, 21)}, "other seventh": {6: (21, 28)}}
    orders = {"all spent first": FULL, "still intact": [*range(7), 13, 14],
              "spent after third double": [*range(7), 13, *range(7, 13), 14]}
    results = {s: {q: replay(order, change) for q, change in changes.items()}
               for s, order in orders.items()}
    results["literal omissions"] = {
        str(i+1): replay([j for j in FULL if j != i]) for i in (4, 6)}
    results["all alternatives"] = {str(i+1): census(i, 12 if pilot else None) for i in (4, 6)}
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.pilot), indent=2))
