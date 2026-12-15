"""Rebuild all held-input controls by reducing the full physical tape from seed."""

import argparse
from collections import Counter
from fractions import Fraction
from itertools import combinations
import json
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "TOUCH-THE-CHANGE-20261214-001/review"))
from insert import closed_arms, loss, offered, parts, pay, where

INTERVENE = ((41, 51), (42, 52), (46, 53), (47, 54), (48, 82))
ACTUAL = (35, 36)
SECOND, OTHER_SECOND = (18, 81), (18, 27)
FINAL, OTHER_FINAL, WATCH = (75, 87), (27, 75), (6, 19)
RESERVE = set(range(27, 33))


def advance(tape, pair, price=None):
    if offered(tape, pair) != "yes":
        return None
    if price is not None:
        n = sum(map(len, parts(tape)))
        price.append(str(Fraction(2, n * (len(where(tape, pair[0])) - 1))))
    return pay(tape, pair)


def suffix(one, second, price=None):
    two = advance(one, second, price)
    if two is None:
        return {"prefix": "second_" + offered(one, second)}
    ans = {"second_splits": loss(one, two, second[0])}
    mid = two
    for idx, ins in enumerate(INTERVENE, 1):
        new = advance(mid, ins, price)
        if new is None:
            return {**ans, "prefix": f"I{idx}_" + offered(mid, ins)}
        mid = new
    end = advance(mid, FINAL, price)
    if end is None:
        return {**ans, "prefix": "last_" + offered(mid, FINAL)}
    ans.update(prefix="complete", watch_before=offered(mid, WATCH), watch_after=offered(end, WATCH))
    rival = advance(mid, OTHER_FINAL)
    ans["older"] = "separates" if rival and loss(mid, rival, OTHER_FINAL[0]) else (
        "no_separation" if rival else offered(mid, OTHER_FINAL))
    return ans


def classify(a, b, whole, touches_reserve):
    if not whole:
        return "first_divides"
    if a.get("second_splits"):
        return "second_divides"
    if a["prefix"] != "complete":
        return a["prefix"]
    if a["watch_before"] != "yes":
        return "old_watch_" + a["watch_before"]
    if a["watch_after"] != "refused":
        return "old_watch_remains"
    if touches_reserve:
        return "reserve_spent"
    if a["older"] != "no_separation":
        return "older_" + a["older"]
    if b["prefix"] != "complete":
        return "changed_" + b["prefix"]
    if b["second_splits"]:
        return "changed_second_divides"
    if b["watch_before"] != "yes":
        return "changed_watch_before_" + b["watch_before"]
    if b["watch_after"] != "yes":
        return "changed_watch_after_" + b["watch_after"]
    return "full_bypass"


def test(limit):
    start, _ = closed_arms("00")
    pool, = parts(start)
    grouped, first_exits, late, loose = Counter(), Counter(), Counter(), Counter()
    witnesses = {}
    actual_new_losses = []
    for i, first in enumerate(combinations(sorted(pool), 2)):
        if limit is not None and i >= limit:
            break
        price = [] if first == ACTUAL else None
        one = advance(start, first, price)
        whole = len(parts(one)) == 1
        changed_price = price.copy() if price is not None else None
        a, b = suffix(one, SECOND, price), suffix(one, OTHER_SECOND, changed_price)
        bucket = classify(a, b, whole, bool(set(first) & RESERVE))
        grouped[bucket] += 1
        first_exits[a["prefix"]] += 1
        if a["prefix"] == "complete":
            late[str((a["watch_before"], a["watch_after"]))] += 1
            if a["watch_before"] == "yes" and a["watch_after"] == "refused":
                actual_new_losses.append({"first": first, "actual": a, "changed": b})
        if a.get("second_splits") is False and a.get("watch_before") == "yes" and a["watch_after"] == "refused":
            loose[str((whole, bool(set(first) & RESERVE)))] += 1
            witnesses.setdefault("weak", {"first": first, "actual": a, "changed": b})
        if bucket == "full_bypass":
            witnesses.setdefault("full", {"first": first, "actual": a, "changed": b})
        if first == ACTUAL:
            total = Fraction(1)
            for x in price:
                total *= Fraction(x)
            other_total = Fraction(1)
            for x in changed_price:
                other_total *= Fraction(x)
            witnesses["original"] = {"actual": a, "changed": b, "draws": price, "price": str(total),
                                     "changed_draws":changed_price, "changed_price":str(other_total)}
    return {"bins": dict(grouped), "all_held_tapes": dict(first_exits),
            "on_all_complete_actual_tapes": dict(late), "weak_bypasses_by_whole_and_reserve_spent": dict(loose),
            "tested": sum(grouped.values()), "witnesses": witnesses, "actual_new_losses": actual_new_losses}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--limit", type=int)
    print(json.dumps(test(p.parse_args().limit), indent=2))
