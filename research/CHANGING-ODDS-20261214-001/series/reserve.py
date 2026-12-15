"""A fresh-payer loss after an undivided birth, against the same older payer."""
import argparse
from fractions import Fraction
import gc
from itertools import product
import json
from math import comb
import sys
from time import monotonic

from physical import children, closed_prepare, issue, pair_classes, refined_desc, world_at
from literal import Decisions, fork, literal_birth, seed


def one_menu(d, stage, names, desc):
    """Check one partner of an anchor per surviving role, and a second in its role."""
    h = d.negate(stage.allowed)
    representatives = [[n for n in group if n in names] for _,_,_,group in desc]
    representatives = [g for g in representatives if g]
    anchor = representatives[0][0]
    others = [g[0] for g in representatives[1:]] + representatives[0][1:2]
    return all(d.shares_word_after_flip(h, (anchor, n)) for n in others)


def census(bits, do_literal, pilot):
    tape, desc, _, _ = closed_prepare(bits)
    reserve = issue(4)  # the third of the three originally issued sixes
    desc.append(("reserve", 0, "common", reserve))
    first_fresh = issue(len(tape)+1)
    next_fresh = issue(len(tape)+2)
    world = world_at(tape)
    n = len(world.where)
    assert n == 56 and set(world.where) == set(n for _,_,_,group in desc for n in group)
    assert len(world.parts) == 1
    classes = pair_classes(world, desc)
    if do_literal:
        d = Decisions()
        pre = seed(d)
        for p in tape:
            assert d.shares_word_after_flip(d.negate(pre.allowed), p)
            pre = literal_birth(d, pre, tuple(sorted(p)))
        assert one_menu(d, pre, set(pre.live), desc)
    wins = Fraction(0)
    surviving_first = 0
    compared_second = 0
    first_classes = 0
    for first, weight in classes:
        if any(n0 in reserve for n0 in first):
            continue
        first_classes += 1
        if pilot and first_classes > pilot:
            first_classes -= 1
            break
        middle, _ = children(world, first, first_fresh)
        middle_desc = refined_desc(desc, first, first_fresh)
        indivisible = len(middle.parts) == 1
        if do_literal:
            q = fork(d)
            after = literal_birth(q, pre, tuple(sorted(first)))
            assert one_menu(q, after, set(after.live), middle_desc) == indivisible
        if not indivisible:
            continue
        surviving_first += 1
        for p2, weight2 in pair_classes(middle, middle_desc):
            if len(set(p2).intersection(first_fresh)) != 1 or set(p2).intersection(reserve):
                continue
            z = next(n0 for n0 in p2 if n0 not in first_fresh)
            rival = (reserve[0], z)
            _, kept = children(middle, p2, next_fresh)
            _, rival_kept = children(middle, rival, next_fresh)
            split = sum(bool(g) for g in kept) >= 2
            rival_split = sum(bool(g) for g in rival_kept) >= 2
            if do_literal:
                for pair, expected in ((p2, split), (rival, rival_split)):
                    query = fork(q)
                    assert query.shares_word_after_flip(query.negate(after.allowed), pair)
                    end = literal_birth(query, after, tuple(sorted(pair)))
                    older = set(after.live).difference(pair)
                    assert one_menu(query, end, older, middle_desc) == (not expected)
                    del query
                if compared_second % 20 == 0:
                    gc.collect()
            wins += weight * weight2 * (split and not rival_split)
            compared_second += 1
    count = wins * comb(n, 2)*comb(n+4, 2)
    assert count.denominator == 1
    return {"settings": "".join(map(str, bits)), "starting_names": n,
            "unnormalized_wins": int(count), "probability": str(wins),
            "all_first_classes": len(classes), "first_avoiding_reserve_checked": first_classes,
            "undivided_first_classes": surviving_first,
            "fresh_older_second_classes": compared_second}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--bits", nargs="+", default=["".join(map(str,b)) for b in product((0,1), repeat=2)])
    parser.add_argument("--literal", action="store_true")
    parser.add_argument("--pilot", type=int, default=0)
    a = parser.parse_args()
    rows = []
    for w in a.bits:
        started = monotonic()
        row = census(tuple(map(int,w)), a.literal, a.pilot)
        rows.append(row)
        print(w, "%.3fs"%(monotonic()-started), row["first_avoiding_reserve_checked"],
              row["fresh_older_second_classes"],file=sys.stderr,flush=True)
    data = {"rows":rows, "literal_check": a.literal}
    if len(rows)==4 and not a.pilot:
        diff = sum((-1)**r["settings"].count("0")*r["unnormalized_wins"] for r in rows)
        denominator = comb(56,2)*comb(60,2)
        assert diff == 2*378
        data.update({"total_difference":diff, "fixed_order_difference":diff//2,
                     "probability_difference":str(Fraction(diff,denominator))})
    print(json.dumps(data,indent=2))
