"""Check all permissions and tape prices independently using the physical incidences."""

import argparse
from collections import defaultdict
from fractions import Fraction
import json
from pathlib import Path

from openings import RESEARCH, loss, offered, parts, pay, where
from insert import origin


SOURCE = RESEARCH / "THREE-INPUTS-20261214-001/referee-R2/literal_replay.json"


def names(tape):
    return {n for p in parts(tape) for n in p}


def price(tape, pair):
    if offered(tape, pair) != "yes":
        return Fraction()
    return Fraction(2, len(names(tape)) * (len(where(tape, pair[0])) - 1))


def follow(tape, chain):
    total = Fraction(1)
    for pair in chain:
        p = price(tape, pair)
        assert p
        total *= p
        tape = pay(tape, pair)
    return tape, total


def fresh(tape):
    return 9 + 6 * len(tape)


def adjacent(lo, hi):
    return [(n, n + 1) for n in range(lo, hi, 2)]


def compare(tape, pair, q, hidden):
    p = price(tape, pair)
    if not p:
        return {"offer": "0"}
    new = pay(tape, pair)
    r = fresh(tape)
    offers = sorted(where(new, r) - set(range(r, r + 6)))
    return {"offer": str(p), "separates": loss(tape, new, pair[0]),
            "new_can_meet_q": str(price(new, (r, q))) if q not in pair else None,
            "new_can_meet_hidden": sorted(set(offers) & hidden), "all_other_new_part_members": offers}


def use_next(tape, previous, full):
    if not price(tape, previous):
        return None
    one = pay(tape, previous)
    y = fresh(tape)
    others = where(one, y) - set(range(y,y+6))
    groups = defaultdict(list)
    for n in sorted(others):
        groups[origin(n)].append(n)
    pairs, mass = 0, Fraction()
    for group in groups.values():
        pair = y,group[0]
        if loss(one,pay(one,pair),y):
            pairs += len(group)*6
            mass += price(one,pair)*len(group)*6
    ans = {"number_separating_fresh_older":pairs, "mass":str(mass)}
    if full:
        watch=(316,327)
        for pair in ((339,321),(322,321),(335,321)):
            entry={"status":offered(one,pair),"watch_before":offered(one,watch)}
            if entry["status"]=="yes":
                post=pay(one,pair)
                entry.update(watch_after=offered(post,watch),separates=loss(one,post,pair[0]),
                             price=str(price(one,pair)))
            ans[str(pair)]=entry
    return ans


def check(row, pilot):
    initial, prep_price = follow((), [tuple(x["pair"]) for x in row["payments_in_order"]])
    assert len(names(initial)) == 76 and len(initial) == 17
    swaps = {k: v for a,b in row["physical_to_baseline_swaps"] for k,v in ((a,b),(b,a))}
    private = adjacent(27, 50)
    joins = [(64,65),(66,67),(70,71),(72,73),(68,74),*adjacent(75,80),*adjacent(81,86)]
    whole = [*private,*joins,*[(a+24,b+24) for a,b in joins],*adjacent(3,8)]
    results = {}
    for phase, sequence in [("original", []), ("private",private), ("whole",whole)]:
        if pilot and phase != "original":
            break
        sequence = [tuple(swaps.get(n,n) for n in pair) for pair in sequence]
        mid, cleanup_price = follow(initial, sequence)
        s = 315 if phase == "whole" else 3
        alt = (321,322) if phase == "whole" else (5,6)
        A, R = pay(mid, (13,14)), pay(mid, alt)
        x = fresh(mid)
        g = set(range(3,9)) | {13,14}
        hidden = (names(initial)-g) & names(mid)
        j = 18 + len(sequence) - 3 * (phase == "whole")
        hidden.update(range(111, 9 + 6 * (j - 1)))
        assert hidden <= names(mid)
        member = price(A, (x,s))
        assert (not (names(initial) & names(A))) == (phase == "whole")
        results[phase] = {"original_watch_13_3": str(price(initial, (13,3))),
                          "start_price": str(prep_price), "cleanup_price": str(cleanup_price),
                          "pre_gate_13_s": str(price(mid, (13,s))),"n_hidden": len(hidden),
                          "gate_price": str(price(mid,(13,14))), "gate_probe": str(member),
                          "rival_gate_price": str(price(mid,alt)), "rival_probe": str(price(R, (x,s))),
                          "older": str(price(A, (s+1,s))),
                          "named_price_from_seed": str(prep_price*cleanup_price*price(mid,(13,14))*member),
                          "use": compare(A, (x,s),s,hidden), "same": compare(A,(x,x+1),s,hidden),
                          "other": compare(A,alt,s,hidden), "older_use": compare(A,(s+1,s),s,hidden),
                          "next_actual": use_next(A,(x,s),phase=="whole"),
                          "next_changed_middle": use_next(A,(x,x+1),phase=="whole")}
    return results


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--pilot", action="store_true")
    args = p.parse_args()
    records = json.loads(SOURCE.read_text())["cases"][0]["histories"]
    print(json.dumps({r["history"]: check(r, args.pilot) for r in (records[:1] if args.pilot else records)}, indent=2))
