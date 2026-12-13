"""Exact named replays of three ways to leave a continuing mixed collection."""

import argparse
import importlib.util
import json
from itertools import count, product
from pathlib import Path

from knotlab.knots import check_knot
from knotlab.relations import Relation


HERE = Path(__file__).resolve().parent
PRIOR = HERE.parents[1] / "FREE-CAUSE-20261212-001"
SPEC = importlib.util.spec_from_file_location("preceding_physical_checks", PRIOR / "cube_check/check.py")
CUBE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CUBE)
BASE, R = CUBE.BASE, CUBE.R

OPENING = ((1, 2), (3, 9), (4, 10), (5, 11), (15, 21), (16, 22))
TRIPLE, OTHER_TRIPLE = (6, 7, 8), (12, 13, 14)
G5, SPARE5 = tuple(range(16, 21)), tuple(range(22, 27))
G4, SPARE4 = G5[1:], SPARE5[1:]
ANCHOR, SPARE = R.fresh(27), R.fresh(33)
MIXED_FIVES = (TRIPLE, OTHER_TRIPLE, G5, SPARE5, ANCHOR, SPARE)
MIXED_FOURS = (TRIPLE, OTHER_TRIPLE, G4, SPARE4, ANCHOR, SPARE, R.fresh(39))


def next_births(first):
    names = count(first, 6)

    def birth(role, pair):
        return R.step(role, pair, next(names))

    return birth


def tape(start, births, omit=None):
    if set(ANCHOR) <= start.live:
        assert all(set(ANCHOR).isdisjoint(step.pair) for step in births)
    state = start
    cuts = [state]
    receipts = []
    for step in births:
        if step == omit:
            receipts.append({"omitted_row": step.row})
        else:
            state, receipt = BASE.try_write(state, step)
            receipts.append(receipt)
            if state is None:
                break
            BASE.RAW(state)
        cuts.append(state)
    return cuts, receipts


def check_omission(actual, omitted, step):
    assert actual.roster.count(step.row) == 1
    assert omitted.roster == tuple(row for row in actual.roster if row != step.row)
    assert set(step.output) <= actual.live
    assert set(step.pair) <= omitted.live
    assert not set(step.output) & omitted.live


def check_block(receipt, absent):
    assert receipt["status"] == "unavailable"
    assert receipt["unavailable_names"] == sorted(absent)


def try_pair(state, pair, good):
    receipt = BASE.try_pair(state, pair)
    assert receipt["status"] == ("written" if good else "refused"), receipt
    assert receipt["whole_K1_K2_K3"] == [good, True, True], receipt
    return receipt


def watched(state, group_1, group_2, good):
    candidates = tuple(product(group_1, group_2))
    for pair in candidates:
        try_pair(state, pair, good)
    return {"names": [group_1, group_2], "offers": len(candidates) * good,
            "literal_trials": len(candidates), "K1_K2_K3": [good, True, True]}


def split_reading(state, names, weights, separate):
    showing = set(names)
    assert showing <= state.live
    d, full = R.missing_diagram(state)
    local, projected = R.FIRST.project(d, full, showing)
    rest, outside = R.FIRST.project(d, full, state.live - showing)
    assert projected == local.weight(names, weights), (names, weights, separate)
    independence = d.both(local.copy_to(projected, d), rest.copy_to(outside, d)) == full
    assert independence == separate
    result = {"names": names, "missing_weights": list(weights), "separate_factor": independence,
              "missing_words": local.count(projected, names)}
    if len(names) == 6 and separate:
        relation = Relation(tuple(map(str, names)), frozenset(
            word for word in product((False, True), repeat=len(names))
            if not local.evaluate(projected, dict(zip(names, word)))
        ))
        binding = check_knot(relation, relation.variables[:-1], relation.variables[-1])
        assert binding.is_knot
        result["factor_complement_K1_K2_K3"] = [binding.binding, binding.loss_on_erasure, binding.coexistence]
    return result


def mixed_table(state, groups, residual=(), conditional=()):
    present = tuple(n for group in groups for n in group) + residual
    assert set(present) == state.live and len(present) == len(state.live)
    d, full = R.missing_diagram(state)
    terms = [d.weight(g, range(1, len(g))) for g in groups]
    if residual:
        terms.append(d.either(d.weight(residual, range(1, len(residual))), d.parity(conditional, 0)))
    assert full == d.both(d.all(terms), d.parity(present, (len(state.roster) + 1) % 2))


def open_seed():
    birth = next_births(9)
    steps = [birth("ordinary mixed group opening", pair) for pair in OPENING]
    cuts, receipts = tape(R.POLICY.seed(), steps)
    assert len(cuts) == len(OPENING) + 1
    mixed_table(cuts[5], MIXED_FIVES)
    mixed_table(cuts[6], MIXED_FOURS)
    return cuts[5], cuts[6], receipts


def doubled_table(state, groups, old, residual, child):
    keep = tuple(g for g in groups if g != old)
    mixed_table(state, (*keep, child), residual, child)


def inner_test(birth, entrance):
    a = birth("inner double on first pair", entrance[:2])
    b = birth("inner double on second pair", entrance[2:4])
    f = birth("inner loss on cross of the two outputs", (a.output[0], b.output[0]))
    return (a, b, f), entrance[4:], a.output[1:]


def interior(cuts, step_index, event, watch_a, watch_b, restored):
    """Read the same later loss and change either member to a current fresh name."""
    before, after = cuts[step_index - 1:step_index + 1]
    return {"before_f": watched(before, watch_a, watch_b, True),
            "after_f": watched(after, watch_a, watch_b, restored),
            "fresh_trial_with_old_output": try_pair(after, (event.output[0], watch_b[0]), True),
            "fresh_trial_with_old_entrance": try_pair(after, (watch_a[0], event.output[0]), restored)}


def divide_trial(state_before, state_after, outside, releasing_group):
    return {"before": watched(state_before, releasing_group, outside, True),
            "after": watched(state_after, releasing_group, outside, False)}


def loses_no_old_offer(before, after):
    before_menu, _ = BASE.complete_menu(before)
    after_menu, _ = BASE.complete_menu(after)
    return not any(set(pair) <= after.live for pair in before_menu - after_menu)


def triple_four(start, pilot):
    birth = next_births(45)
    e = birth("e on ordinary triple and four", (TRIPLE[0], G4[0]))
    divide = birth("release U by doubling the remaining G triple", G4[1:3])
    suffix, u_pair, a_tail = inner_test(birth, divide.output)
    insert = birth("redeem the first triple's remaining pair", TRIPLE[1:])

    steps = (e, divide, *suffix)
    actual, actual_receipts = tape(start, steps)
    held, held_receipts = tape(start, steps, omit=e)
    blocked, blocked_receipts = tape(start, steps, omit=divide)
    assert len(actual) == len(held) == 6 and len(blocked) == 3
    check_omission(actual[-1], held[-1], e)
    check_block(blocked_receipts[-1], suffix[0].pair)
    assert loses_no_old_offer(actual[1], actual[2])
    results = {
        "actual_writes": actual_receipts, "one_e_omission": held_receipts,
        "release_omission_first_block": blocked_receipts[-1],
        "first_loss": divide_trial(start, actual[1], ANCHOR[:1], TRIPLE[1:]),
        "separating_double_removes_no_offer_on_surviving_old_names": True,
        "opposite_pair_after_e": split_reading(actual[1], TRIPLE[1:], (1,), True),
        "U_after_release": split_reading(actual[2], divide.output, (2, 4), True),
        "U_with_e_omitted": split_reading(held[2], divide.output, range(1, 6), False),
        "actual_later_loss": interior(actual, 5, suffix[-1], u_pair, a_tail, False),
        "e_omitted_later_loss": interior(held, 5, suffix[-1], u_pair, a_tail, True),
    }
    if not pilot:
        inserted = (e, insert, divide, *suffix)
        actual_insert, receipts = tape(start, inserted)
        held_insert, held_receipts = tape(start, inserted, omit=e)
        assert len(actual_insert) == len(held_insert) == 7
        check_omission(actual_insert[-1], held_insert[-1], e)
        results["redeeming_the_first_pair_before_release"] = {
            "actual_writes": receipts, "e_omitted_writes": held_receipts,
            "new_six_on_actual_tape": split_reading(actual_insert[2], insert.output, (2, 4), True),
            "same_new_six_on_omitted_tape": split_reading(held_insert[2], insert.output, (2, 4), True),
            "later_actual": interior(actual_insert, 6, suffix[-1], u_pair, a_tail, False),
            "later_e_omitted": interior(held_insert, 6, suffix[-1], u_pair, a_tail, True),
        }
    return results


def rival_releases(start):
    birth = next_births(45)
    double = birth("double on the mixed four", G4[:2])
    s, u = G4[2:], double.output
    on_s = birth("cross on S and an ordinary spare", (s[0], SPARE4[0]))
    on_u = birth("cross on U and a different ordinary spare", (u[0], SPARE[0]))
    redeem = birth("redeem the opposite S pair", s)
    prepared, _ = tape(start, (double,))
    doubled = prepared[1]
    doubled_table(doubled, MIXED_FOURS, G4, s, u)
    result = {"doubled_four_full_table_verified": True,
              "two_rival_crosses_in_both_orders": CUBE.both_orders(doubled, on_s, on_u, False)}

    for label, cross, prelude, source, separate_names in (
        ("release_U", on_s, (), u, u),
        ("release_S_and_redeem", on_u, (redeem,), redeem.output, s),
    ):
        suffix, pair, a_tail = inner_test(birth, source)
        steps = (double, cross, *prelude, *suffix)
        actual, receipts = tape(start, steps)
        held, held_receipts = tape(start, steps, omit=cross)
        blocked, blocked_receipts = tape(start, steps, omit=double)
        assert len(actual) == len(held) == len(steps) + 1
        check_omission(actual[-1], held[-1], cross)
        expected_absent = cross.pair[:1] if label == "release_S_and_redeem" else suffix[0].pair
        check_block(blocked_receipts[-1], expected_absent)
        factor_weights = (2, 4) if len(separate_names) == 6 else (1,)
        result[label] = {
            "actual_writes": receipts, "cross_omitted_writes": held_receipts,
            "first_block_when_double_omitted": blocked_receipts[-1],
            "actual_division_loss": divide_trial(doubled, actual[2], ANCHOR[:1], separate_names),
            "released_factor": split_reading(actual[2], separate_names, factor_weights, True),
            "internal_entrance_actual": split_reading(actual[2 + len(prelude)], source, (2, 4), True),
            "internal_entrance_cross_omitted": split_reading(held[2 + len(prelude)], source, range(1, 6), False),
            "actual_later_loss": interior(actual, len(steps), suffix[-1], pair, a_tail, False),
            "cross_omitted_later_loss": interior(held, len(steps), suffix[-1], pair, a_tail, True),
        }
        if prelude:
            _, no_redeem = tape(start, steps, omit=redeem)
            check_block(no_redeem[-1], suffix[0].pair)
            result[label]["first_block_when_redemption_omitted"] = no_redeem[-1]
    return result


def residual_triple(start):
    birth = next_births(39)
    double = birth("double on the mixed five", G5[:2])
    s, u = G5[2:], double.output
    e = birth("earlier loss by crossing U and an ordinary triple", (u[0], TRIPLE[0]))
    divide = birth("later division by shortening the residual S triple", (s[0], SPARE5[0]))
    redeem = birth("redeem the S pair", s[1:])
    suffix, pair, a_tail = inner_test(birth, redeem.output)
    steps = (double, e, divide, redeem, *suffix)

    actual, receipts = tape(start, steps)
    held_e, held_e_receipts = tape(start, steps, omit=e)
    held_divide, held_divide_receipts = tape(start, steps, omit=divide)
    blocked, blocked_receipts = tape(start, steps, omit=double)
    _, no_redeem = tape(start, steps, omit=redeem)
    assert len(actual) == len(held_e) == len(held_divide) == len(steps) + 1
    assert len(blocked) == 2
    check_omission(actual[-1], held_e[-1], e)
    check_omission(actual[-1], held_divide[-1], divide)
    check_block(blocked_receipts[-1], (u[0],))
    check_block(no_redeem[-1], suffix[0].pair)
    doubled_table(actual[1], MIXED_FIVES, G5, s, u)

    return {"actual_writes": receipts, "e_omitted_writes": held_e_receipts,
            "division_omitted_writes": held_divide_receipts,
            "double_omitted_first_block": blocked_receipts[-1],
            "redemption_omitted_first_block": no_redeem[-1],
            "first_loss": divide_trial(actual[1], actual[2], ANCHOR[:1], TRIPLE[1:]),
            "later_division_loss": divide_trial(actual[2], actual[3], ANCHOR[:1], s[1:]),
            "earlier_omission_restores_the_division_loss_too": watched(held_e[3], s[1:], ANCHOR[:1], True),
            "released_S_pair": split_reading(actual[3], s[1:], (1,), True),
            "redeemed_six_actual": split_reading(actual[4], redeem.output, (2, 4), True),
            "redeemed_six_e_omitted": split_reading(held_e[4], redeem.output, range(1, 6), False),
            "redeemed_six_division_omitted": split_reading(held_divide[4], redeem.output, (2, 4), True),
            "actual_later_loss": interior(actual, 7, suffix[-1], pair, a_tail, False),
            "e_omitted_later_loss": interior(held_e, 7, suffix[-1], pair, a_tail, True),
            "division_omitted_later_loss": interior(held_divide, 7, suffix[-1], pair, a_tail, False)}


def ordinary_control(start):
    birth = next_births(45)
    e = birth("earlier loss on other triple", (TRIPLE[0], G4[0]))
    divide = birth("shorten an ordinary mixed triple", (G4[1], SPARE4[0]))
    redeem = birth("redeem the remaining names of the ordinary triple", G4[2:])
    suffix, pair, a_tail = inner_test(birth, redeem.output)
    steps = (e, divide, redeem, *suffix)
    result = {}
    for label, omitted in (("actual", None), ("e_omitted", e), ("divide_omitted", divide)):
        cuts, receipts = tape(start, steps, omit=omitted)
        assert len(cuts) == len(steps) + 1
        if omitted is None:
            actual = cuts[-1]
        else:
            check_omission(actual, cuts[-1], omitted)
        result[label] = {"writes": receipts,
                         "redeemed_six": split_reading(cuts[3], redeem.output, (2, 4), True),
                         "final_read": interior(cuts, 6, suffix[-1], pair, a_tail, False)}
    return result


def run(pilot):
    fives, fours, opening = open_seed()
    result = {"opening_from_seed": opening, "ordinary_triple_then_double": triple_four(fours, pilot)}
    if not pilot:
        result.update(doubled_four_rivals=rival_releases(fours), doubled_five_residual=residual_triple(fives),
                      ordinary_shortening_control=ordinary_control(fours))
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true", help="check the ordinary triple then double path")
    args = parser.parse_args()
    print(json.dumps(run(args.pilot), indent=2))
