"""Spend the current six completely, then measure the newest receipt."""

from argparse import ArgumentParser
from fractions import Fraction
import json
from pathlib import Path

from study import (
    Replay, Row, fixed_last_plan, names_mask, new_six, pair_weight,
    physical_parts, projected_step, scaling_plan,
)


def check_next(cut, marker, body, first_fresh):
    """Rebuild the physical successor for each available older partner."""
    part = cut.state.part_of(marker[0])
    available = set().union(*(p.names for p in cut.state.parts))
    assert set(marker) <= part.names
    assert body <= available
    fresh = new_six(first_fresh)
    pairs = []
    preserving = []
    for q in sorted(part.names.difference(marker)):
        payers = marker[0], q
        row = Row(*payers, fresh, names_mask(fresh))
        physical = physical_parts(cut.tape + (row,))
        survivors = part.names.difference(payers)
        loss = sum(bool(sub & survivors) for sub in physical) > 1
        _, incremental = projected_step(cut.state, payers, fresh)
        assert incremental == loss
        pairs.append(q)
        if not loss:
            preserving.append(q)
    unit = pair_weight(cut.state, (marker[0], pairs[0])) if pairs else Fraction()
    older_body = body.difference(marker)
    good = set(preserving)
    return {
        "whole_part_sizes": sorted(map(len, cut.state.parts)),
        "marker": marker,
        "older_partners_per_slot": len(pairs),
        "preserving_partners_per_slot": len(preserving),
        "preserving_partners": preserving,
        "inside_V_older_unavailable": sorted(older_body.difference(pairs)),
        "inside_V_older_failing": sorted(older_body.intersection(pairs).difference(good)),
        "outside_V_older_preserving": sorted(good.difference(body)),
        "service_probability": 6 * len(pairs) * unit,
        "service_and_preservation_probability": 6 * len(preserving) * unit,
    }


def rounds(cut, marker, body, next_name, number):
    result = []
    price_so_far = Fraction(1)
    for r in range(1, number + 1):
        round_price = Fraction(1)
        before = marker
        outputs = []
        paid = []
        for step in range(3):
            pair = before[2 * step:2 * step + 2]
            fresh = new_six(next_name)
            weight = pair_weight(cut.state, pair)
            row = Row(*pair, fresh, names_mask(fresh))
            cut = cut.pay(row)
            paid.append({"pair": pair, "output": fresh, "weight": weight,
                         "part_sizes": sorted(map(len, cut.state.parts))})
            round_price *= weight
            next_name += 6
            outputs.extend(fresh)
        marker = fresh
        assert all(cut.state.part_of(n) is None for n in before)
        body = body.difference(before).union(outputs)
        price_so_far *= round_price
        result.append({"round": r, "whole_issue_spent": before, "three_payments": paid,
                       "round_probability": round_price, "prefix_from_cut_probability": price_so_far,
                       "body_size": len(body), **check_next(cut, marker, body, next_name)})
    return result


def run(number, pilot):
    from study import scaling_plan, fixed_last_plan

    tape, pending, bodies, _, next_name = scaling_plan(4)
    base, _ = Replay.start().play(tape)
    original = []
    for i, issue in enumerate(pending[:1] if pilot else pending):
        order = tuple(p for p in pending if p != issue) + (issue,)
        cut, _ = base.play(order)
        body = set().union(*map(set, bodies[i]))
        original.append({"starting_body_size": len(body), "rounds": rounds(cut, issue.fresh, body, next_name, number)})

    prefix, arms, first_fresh = fixed_last_plan((4, 6, 8, 2), True)
    fixed_cut, _ = Replay.start().play(prefix)
    fixed_body = set().union(*map(set, arms[-1]["body"]))
    fixed = {"original_last_pair": (prefix[-1].x, prefix[-1].y), "starting_body_size": len(fixed_body),
             "rounds": rounds(fixed_cut, prefix[-1].fresh, fixed_body, first_fresh, 1)}
    return {"pilot": pilot, "original_scaling": original, "strong_fixed_last_case": fixed}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--rounds", default=3, type=int)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = run(1 if args.pilot else args.rounds, args.pilot)
    text = json.dumps(result, indent=2, default=str) + "\n"
    if args.output is None:
        print(text, end="")
    else:
        with args.output.open("x") as output:
            output.write(text)


if __name__ == "__main__":
    main()
