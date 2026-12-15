"""Exhaust earlier legal changes for the particular moving guard watch."""

import argparse
import json
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations
from math import prod
from pathlib import Path

from guards import SEED_TO_EVEN, law, meets, part, pay


def prepare():
    tape = list(SEED_TO_EVEN)

    def add(pair):
        tape.append(tuple(pair))
        return law.six(len(tape))

    start = law.six(6)
    a = add(start[:2])
    b = add((start[2], a[0]))
    pool = [add((a[1], b[0])), add((a[2], b[1]))]
    while len(pool) < 4:
        l,r = pool[:2]
        pool = pool[2:]+[add((l[i], r[i])) for i in range(3)]
    guards = []
    for _ in range(2):
        l,r = pool[:2]
        future = [add((l[i], r[i])) for i in range(2)]
        for group in (l, r):
            u = add(group[2:4])
            guards.append((group[4:], u, len(tape)))
        pool = [*future, *pool[2:]]
    watches, uses = {}, []
    prior = None
    for guard, helper in zip(guards[:3], pool[:3], strict=True):
        r,u,_ = guard
        issued = add((r[0], helper[0]))
        uses.append(len(tape))
        watches[len(tape)] = (u[2], prior[0] if prior else b[2])
        prior = issued
    spare = (pool[3][0], b[3])
    return tape, guards, uses, watches, spare


def replay(stage, tape, source, target, alternative, watch):
    assert meets(stage, alternative)
    state = pay(stage, alternative, source)
    for rank in range(source+1, target+1):
        paid = tape[rank-1]
        if any(part(state, n) is None for n in paid):
            return "missing payer", rank
        if not meets(state, paid):
            return "refused payment", rank
        before = state
        state = pay(state, paid, rank)
    if any(part(state, n) is None for n in watch):
        return "missing watch", target
    if not meets(before, watch):
        return "watch already refused", target
    return ("preserved" if meets(state, watch) else "lost again"), target


def census(stage, tape, source, target, watch, actual_own_watch):
    payer = tape[source-1]
    h = part(stage, payer[0])
    fixed = {n for t in tape[source-1:target] for n in t}.union(watch, actual_own_watch)
    cases = defaultdict(list)
    for pair in combinations(sorted(h.names), 2):
        if set(pair) == set(payer):
            continue
        assert meets(stage, pair)
        key = tuple(sorted((law.origin(n), n if n in fixed else 0) for n in pair))
        cases[key].append(pair)
    counts = Counter()
    examples = {}
    strong = 0
    for pairs in cases.values():
        alt = pairs[0]
        result, rank = replay(stage, tape, source, target, alt, watch)
        counts[result] += len(pairs)
        examples.setdefault(result, (alt, rank))
        if result == "preserved" and meets(pay(stage, alt, source), actual_own_watch):
            strong += len(pairs)
    return {"rank": source, "target": target, "role_classes": len(cases), "all_pairs": sum(counts.values()),
            "counts": dict(counts), "strong_preserved": strong, "example": examples}


def check(pilot):
    tape, guards, uses, watches, spare = prepare()
    states = [(law.seed_part(),)]
    physical_losses, ledger = {}, []
    for rank, paid in enumerate(tape, 1):
        before = states[-1]
        p = part(before, paid[0])
        after = pay(before, paid, rank)
        states.append(after)
        missing = tuple(pair for pair in combinations(sorted(set(p.names)-set(paid)), 2) if not meets(after, pair))
        if missing:
            physical_losses[rank] = missing
        ledger.append({"rank": rank, "paid": paid, "size": len(p.names),
                       "global_price": F(2,(8+4*(rank-1))*(len(p.names)-1)), "loss_count": len(missing)})
        if rank in watches:
            assert meets(before, watches[rank]) and tuple(sorted(watches[rank])) in missing
    assert [i for i in physical_losses if i >= uses[0]] == uses
    family = set(part(states[uses[0]-1], tape[uses[0]-1][0]).names)
    family_prices = []
    for rank in uses:
        assert set(tape[rank-1]) <= family
        family_prices.append(F(2,len(family)*(ledger[rank-1]["size"]-1)))
        family = family.difference(tape[rank-1]).union(law.six(rank))

    first, immediate, target = uses
    r,u,creation = guards[2]
    tested = {
        "earlier_U_double": replay(states[first-1], tape, first, target, u[:2], watches[target]),
        "earlier_R_and_U": replay(states[first-1], tape, first, target, (r[1],u[0]), watches[target]),
        "immediate_U_double": replay(states[immediate-1], tape, immediate, target, u[:2], watches[target]),
        "earlier_nonloss_guard_creation": replay(states[creation-1], tape, creation, target, spare, watches[target]),
    }
    assert tuple(tested.values()) == (("lost again", target), ("refused payment", target),
                                      ("preserved", target), ("preserved", target)), tested
    assert creation not in physical_losses
    checks = []
    if not pilot:
        for finish in uses[1:]:
            nearest = max(x for x in uses if x < finish)
            for source, losses in physical_losses.items():
                if source >= finish:
                    continue
                own = watches.get(source, losses[0])
                result = census(states[source-1], tape, source, finish, watches[finish], own)
                if source == nearest:
                    assert result["strong_preserved"] > 0
                else:
                    assert result["counts"].get("preserved", 0) == 0, result
                checks.append(result)
    # Check the decisive payers against literal words independently of law3.
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "OLDER-CAUSES-20261215-001" / "menus"))
    from replay import Diagram, Row, SEED, literal_play, names_mask
    d = Diagram()
    root = (d.primitive(SEED), frozenset(SEED))

    def extend(before, pair, rank):
        issued = law.six(rank)
        return literal_play(d, *before, (Row(*pair, issued, names_mask(issued)),))

    literal_states = [root]
    for i, p in enumerate(tape, 1):
        literal_states.append(extend(literal_states[-1], p, i))
    for label, source, alternative in (("earlier_U_double", first, u[:2]),
                                       ("earlier_R_and_U", first, (r[1],u[0])),
                                       ("immediate_U_double", immediate, u[:2]),
                                       ("earlier_nonloss_guard_creation", creation, spare)):
        branch = extend(literal_states[source-1], alternative, source)
        for rank in range(source+1, target+1):
            paid = tape[rank-1]
            if not d.meet(branch[0], paid):
                assert tested[label] == ("refused payment", rank)
                break
            before = branch
            branch = extend(branch, paid, rank)
        else:
            assert d.meet(before[0], watches[target])
            assert d.meet(branch[0], watches[target]) == (tested[label][0] == "preserved")
    return {"pilot": pilot, "role_births": uses, "old_actual_loss_births": sorted(physical_losses),
            "named_tape": ledger, "watches": watches, "guard_creation_nonloss": creation,
            "nonloss_rival": spare, "decisive_physical_and_literal_controls": tested, "all_loss_rivals": checks,
            "guard_use_family_prices": family_prices, "combined_named_guard_uses": prod(family_prices)}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pilot", action="store_true")
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    args.output.write_text(json.dumps(check(args.pilot), default=str, indent=2)+"\n")


if __name__ == "__main__":
    main()
