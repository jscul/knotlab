"""Spend both sixes carrying the difference in one further comparison."""

from argparse import ArgumentParser
from fractions import Fraction
import json
from math import prod
from pathlib import Path

from two import ASSIGNMENTS, Diagram, MIXED_WEIGHTS, Replay, Row, SEED
from two import assert_coupled, complete_draw_menu, freeze, literal_play, make_tape
from two import pair_weight, parity_tests, thaw, word_filter
from replay import names_mask
from fresh import verify_factor


def replacement_predicate(diagram, cohort, groups):
    """Mixed words on each issue, with the all-odd triple removed."""
    local = 1
    all_odd = 1
    for group in groups:
        local = diagram.and_(local, word_filter(diagram, group, MIXED_WEIGHTS))
        all_odd = diagram.and_(all_odd, parity_tests(diagram, group)[1])
    return diagram.and_(local, diagram.negate(all_odd)), parity_tests(diagram, cohort)


def run(kind):
    case = make_tape(kind, balance=True, retire="together")
    rank = case["indices"]["retire_sources"]
    rows = list(case["rows"][:rank])
    for source in (1, 4):
        i = case["indices"][f"e{source}"] - 1
        old = rows[i]
        rows[i] = Row(*case["rivals"][source], old.fresh, old.fresh_mask)
    first = rows[-1].fresh[-1] + 1
    w, y = (case["issues"][tag] for tag in ("redeem", "retire_one"))
    derived = {}
    for label, old in (("y", y), ("w", w)):
        made = []
        for i in (0, 2, 4):
            issue = tuple(range(first, first + 6))
            rows.append(Row(*old[i:i + 2], issue, names_mask(issue)))
            made.append(issue)
            first += 6
        derived[label] = tuple(made)

    d = Diagram()
    truth = d.primitive(SEED), frozenset(SEED)
    world, costs = Replay.start(), []
    for i, row in enumerate(rows, 1):
        costs.append(pair_weight(world.state, (row.x, row.y)))
        world = world.pay(row)
        truth = literal_play(d, *truth, (row,))
        if len(d.nodes) > 25000:
            d, truth = thaw(freeze(d, truth))
        if i == rank:
            assert set(w + y) <= truth[1]
            assert set().union(*case["source_groups"]).isdisjoint(truth[1])

    assert set(w + y).isdisjoint(truth[1])
    d, truth = thaw(freeze(d, truth))
    wd, yd = (sum(derived[label], ()) for label in ("w", "y"))
    wm, (w_even, w_odd) = replacement_predicate(d, wd, derived["w"])
    ym, (y_even, _) = replacement_predicate(d, yd, derived["y"])
    if kind == "same":
        parity_condition = d.negate(d.and_(w_even, y_even))
        predicate = d.and_(d.and_(wm, ym), parity_condition)
        assert_coupled(d, truth, world, wd[0], wd + yd, predicate)
    else:
        verify_factor(d, truth, wd, d.and_(wm, w_odd))
        assert_coupled(d, truth, world, yd[0], yd, ym)

    mark = derived["w"][-1]
    menu = complete_draw_menu(d, truth, world, mark, case["tagged_outside"])
    tested = world.state.part_of(mark[0]).names
    old_count = len(tested.difference(wd + yd))
    assert (menu["system_size"], menu["marked_part_size"], old_count) == (
        (316, 266, 230) if kind == "same" else (316, 18, 0)
    )
    state_price = pair_weight(world.state, mark[:2])
    return {"complete_menu": menu, "fresh_w_sixes": derived["w"], "fresh_y_sixes": derived["y"],
            "spend_every_w_and_y": [(row.x, row.y, row.fresh, probability)
                                    for row, probability in zip(rows[rank:], costs[rank:], strict=True)],
            "chance_to_meet_outside_both_new_cohorts": 6 * old_count * state_price,
            "probability_this_six_payment_sequence": prod(costs[rank:]),
            "probability_full_named_history_from_seed": prod(costs),
            "complete_missing_relation_matches_formula": True}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    kinds = ("same",) if args.pilot else ASSIGNMENTS
    report = {kind: run(kind) for kind in kinds}
    encoded = json.dumps(report, default=str, indent=2) + "\n"
    if args.output:
        args.output.write_text(encoded)
    else:
        print(encoded, end="")


if __name__ == "__main__":
    main()
