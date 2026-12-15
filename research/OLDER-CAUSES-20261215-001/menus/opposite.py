"""Watch the old R pair when the guard is first used through its U issue."""

from argparse import ArgumentParser
import json
from math import prod
from pathlib import Path

from replay import Diagram, Replay, Row, SEED, data, factor, literal_play, names_mask
from replay import pair_weight, reverse_payment, word_filter
from retired_guard import check_actual_parts, fixture, native_lost, parity_tests


def r_support(diagram, truth, pair):
    missing = diagram.negate(truth[0])
    projection = diagram.exists(missing, truth[1].difference(pair))
    return tuple(
        (a, b)
        for a in (0, 1)
        for b in (0, 1)
        if diagram.allows(projection, (a << (pair[0] - 1)) | (b << (pair[1] - 1)))
    )


def case_input(retired, ordinary_control):
    base = fixture(False)
    suffix_before_target = base["suffix"][:-1] if retired else base["suffix"][:2]
    if ordinary_control:
        partner = 71
    else:
        partner = base["W_children"][0][0] if retired else base["W"][0]
    first_new = suffix_before_target[-1][1].fresh[-1] + 1
    issue = tuple(range(first_new, first_new + 6))
    f = Row(base["U"][2], partner, issue, names_mask(issue))
    return base, (*suffix_before_target, ("first_U_single", f))


def compare(retired, ordinary_control):
    base, suffix = case_input(retired, ordinary_control)
    prefix, e = base["prefix"], base["source"]
    d = Diagram()
    pre = literal_play(d, d.primitive(SEED), frozenset(SEED), prefix)
    before_e, prepare_price = Replay.start().play(prefix)
    rival = Row(*base["fixed_rival"], e.fresh, e.fresh_mask)
    source_watch, target_watch = base["source_watch"], (61, 69)
    assert d.meet(pre[0], source_watch)
    truth = [literal_play(d, *pre, (row,)) for row in (e, rival)]
    replay = [before_e.pay(row) for row in (e, rival)]
    for source_row, new in zip((e, rival), truth, strict=True):
        reverse_payment(d, pre, new, source_row)
    source_watch_after = [d.meet(t[0], source_watch) for t in truth]
    assert source_watch_after == [False, True]
    source_price = pair_weight(before_e.state, (e.x, e.y))

    prices = []
    for birth, (role, row) in enumerate(suffix, len(prefix) + 2):
        pair = row.x, row.y
        assert all(set(pair).issubset(t[1]) and d.meet(t[0], pair) for t in truth)
        old, old_worlds = truth, replay
        truth = [literal_play(d, *t, (row,)) for t in old]
        replay = [world.pay(row) for world in old_worlds]
        for before, after in zip(old, truth, strict=True):
            reverse_payment(d, before, after, row)
        actual = old_worlds[0].state
        price = pair_weight(actual, pair)
        prices.append({
            "birth": birth, "role": role, "row": data(row), "actor_size": len(actual.part_of(row.x)),
            "total_names": len(old[0][1]), "pair_price": price,
        })
        if role == "redeem_X":
            for t in truth:
                factor(d, t, row.fresh, {2, 4})

    target = suffix[-1][1]
    for t, world in (*zip(old, old_worlds), *zip(truth, replay)):
        check_actual_parts(d, t, world)
    before_watch = [d.meet(t[0], target_watch) for t in old]
    after_watch = [d.meet(t[0], target_watch) for t in truth]
    assert before_watch == [True, True] and after_watch == [False, not ordinary_control]
    lost = native_lost(old_worlds[0], replay[0], target)
    assert target_watch in lost
    factor(d, truth[0], base["R"], {1})
    if ordinary_control:
        factor(d, truth[1], base["R"], {1})
    actual_support, rival_support = (r_support(d, t, base["R"]) for t in truth)
    assert actual_support == ((0, 1), (1, 0))
    assert rival_support == (actual_support if ordinary_control else ((0, 0), (0, 1), (1, 0), (1, 1)))
    still_live_w = tuple(sorted(set(base["W"]).intersection(old[0][1])))
    assert still_live_w == (() if retired else base["W"])

    witnessed_parities = None
    if not ordinary_control:
        w_names = sum(base["W_children"], ()) if retired else base["W"]
        relevant = (*base["U"][3:], *sorted(set(w_names).difference((target.y,))), *target.fresh)
        missing = d.negate(truth[1][0])
        with_equal_r = d.and_(missing, word_filter(d, base["R"], {0, 2}))
        witnessed_parities = tuple(i for i, section in enumerate(parity_tests(d, relevant)) if d.and_(with_equal_r, section))
        assert witnessed_parities == ((1,) if retired else (0,))

    suffix_price = prod(row["pair_price"] for row in prices)
    return {
        "prefix": tuple(map(data, prefix)), "source_birth": len(prefix) + 1,
        "source": data(e), "rival": data(rival), "source_watch": source_watch,
        "source_watch_after_actual_and_rival": source_watch_after,
        "R": base["R"], "U": base["U"], "W": base["W"], "old_W_live_at_target": still_live_w,
        "target": data(target), "target_birth": len(prefix) + len(suffix) + 1,
        "target_watch": target_watch, "target_watch_before_actual_and_rival": before_watch,
        "target_watch_after_actual_and_rival": after_watch, "target_actual_old_losses": len(lost),
        "R_support_actual_and_rival": [actual_support, rival_support],
        "effective_parity_test_on_constant_R_at_rival": witnessed_parities,
        "target_successor_parts_actual_and_rival": [tuple(sorted(map(len, w.state.parts))) for w in replay],
        "actual_family_steps": prices, "named_price_after_source": suffix_price,
        "named_price_from_seed": prepare_price * source_price * suffix_price,
    }


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.pilot:
        result = {"untouched_W_partner": compare(False, False)}
    else:
        result = {
            "untouched_W_partner": compare(False, False),
            "retired_W_child_partner": compare(True, False),
            "outside_partner_with_untouched_W": compare(False, True),
            "outside_partner_with_retired_W": compare(True, True),
        }
    text = json.dumps(result, indent=2, default=str) + "\n"
    if args.output:
        args.output.write_text(text)
    else:
        print(text, end="")


if __name__ == "__main__":
    main()
