"""Exact small replay of the three-old-slot receiver replacement."""

import argparse
import importlib.util
import json
from itertools import product
from pathlib import Path


HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / "WHICH-CHOICE-20261212-001/combination/replay.py"
SPEC = importlib.util.spec_from_file_location("physical_growth", SOURCE)
R = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(R)

A, B, E, F = R.fresh(15), R.fresh(21), (5, 6, 7, 8), (11, 12, 13, 14)
D = R.step("sender double", A[4:], 27)
REPORT = R.step("first report", (A[0], E[0]), 33)
U = R.step("U on old slots two and three", A[1:3], 39)
V = R.step("V on old slot four and U slot one", (A[3], U.output[0]), 45)


def execute(state, births):
    for birth in births:
        state, _ = R.write(state, birth)
    return state


def trial(state, sender, enabled):
    candidate = R.step("send to fixed outside receiver", (sender, B[0]), 120)
    child, receipt = R.attempt(state, candidate)
    assert (child is not None) == enabled, (receipt, enabled)
    assert len(set(candidate.pair) & state.live) == 2
    return receipt


def checked_table(state, groups, clauses, free=()):
    group_names = [letter for group in groups for letter in group]
    assert len(set(group_names) | set(free)) == len(group_names) + len(free) == len(state.live)
    assert set(group_names) | set(free) == state.live
    d, missing = R.missing_diagram(state)
    predicted = d.all([d.parity(state.live, (len(state.roster)-1) % 2),
                       *(d.weight(group, range(1, len(group))) for group in groups), *clauses(d)])
    assert predicted == missing
    return d, missing


def outside(report):
    return (B, E[1:], F, REPORT.output) if report else (B, E, F)


def check_new_table(state, groups, report, sender_names, t_names, sender_offset=0, t_offset=0,
                    extra=lambda d: (), spent_gamma=False):
    def constraints(d):
        even = d.parity(sender_names, sender_offset)
        if report or spent_gamma:
            yield even
        else:
            opposite = d.parity((A[0], *t_names), 1 ^ t_offset)
            yield d.either(even, opposite)
        yield from extra(d)

    d, h = checked_table(state, groups, constraints, () if report or spent_gamma else (A[0],))
    support = []
    for p, t in product((0, 1), repeat=2):
        for gamma in (None,) if report or spent_gamma else (0, 1):
            sector = d.all((h, d.parity(sender_names, p ^ sender_offset), d.parity(t_names, t ^ t_offset)))
            if gamma is not None:
                sector = d.fix(sector, A[0], gamma)
            good = bool(sector)
            assert good == (p == 0 or (gamma is not None and gamma != t))
            support.append({"p_D": p, "t": t, "gamma": gamma, "extensions_exist": good})
    return {"whole_missing_table_equal": True, "available_names": len(state.live), "parity_support": support}


def three_doubles(names, label, first):
    assert len(names) == 6
    return tuple(R.step(f"{label} pair {i+1}", names[2*i:2*i+2], first+6*i) for i in range(3))


def even_child(d, children):
    return d.any(d.parity(child, 0) for child in children)


def replace_new(board, report):
    # Replace the original D, the five survivors of U, and then the six of V.
    triples_d = three_doubles(D.output, "replace sender D", 51)
    d_children = tuple(b.output for b in triples_d)
    d_names = sum(d_children, ())
    board = execute(board, triples_d)
    assert set(D.output).isdisjoint(board.live)
    first = check_new_table(board, (*outside(report), *d_children, U.output[1:], V.output), report,
                            d_names, U.output[1:] + V.output, sender_offset=1,
                            extra=lambda d: (even_child(d, d_children),))
    first["trial"] = trial(board, d_names[0], not report)

    # Repeat the original three-plus-two preparation on the five-name U remainder.
    u5 = U.output[1:]
    u_double = R.step("replace U5 on its last pair", u5[3:], 69)
    u1 = R.step("replace U5 on its first pair", u5[:2], 75)
    u2 = R.step("spend middle U5 name with U-prime slot one", (u5[2], u1.output[0]), 81)
    board = execute(board, (u_double, u1, u2))
    assert set(u5).isdisjoint(board.live)
    u_new = u1.output[1:] + u2.output
    second = check_new_table(board, (*outside(report), *d_children, u_double.output, u1.output[1:], u2.output, V.output),
                             report, d_names, u_new + V.output, sender_offset=1, t_offset=1,
                             extra=lambda d: (even_child(d, d_children), d.parity(u_double.output, 0)))
    second["trial"] = trial(board, d_names[0], not report)

    triples_v = three_doubles(V.output, "replace V", 87)
    v_children = tuple(b.output for b in triples_v)
    board = execute(board, triples_v)
    assert not (set(A[1:] + D.output + u5 + V.output) & board.live)
    assert (A[0] in board.live) == (not report)
    t_names = u_new + sum(v_children, ())
    groups = (*d_children, u_double.output, u1.output[1:], u2.output, *v_children)

    def child_guards(d):
        return even_child(d, d_children), d.parity(u_double.output, 0), even_child(d, v_children)

    end = check_new_table(board, (*outside(report), *groups), report, d_names, t_names, sender_offset=1,
                          extra=child_guards)
    end["trial"] = trial(board, d_names[0], not report)

    gamma_control = None
    if not report:
        pay_gamma = R.step("spend restored old slot one", (A[0], E[2]), 105)
        spent = execute(board, (pay_gamma,))
        after = check_new_table(spent, (B, (E[0], E[1], E[3]), F, pay_gamma.output, *groups), False,
                                d_names, t_names, sender_offset=1, extra=child_guards, spent_gamma=True)
        after["trial"] = trial(spent, d_names[0], False)
        assert not (set(A) & spent.live)
        unrelated = R.step("cross with both inputs outside the old receiver", (E[2], F[1]), 111)
        ordinary = execute(board, (unrelated,))
        gamma_control = {"gamma_payment": pay_gamma.row, "after_spending_gamma": after,
                         "unrelated_payment": unrelated.row, "after_unrelated_payment": trial(ordinary, d_names[0], True)}

    return board, {"sender_replacements": [b.row for b in triples_d], "after_D_replacement": first,
                   "U_five_replacements": [u_double.row, u1.row, u2.row], "after_U_five_replacement": second,
                   "V_replacements": [b.row for b in triples_v], "after_V_replacement": end,
                   "singleton_control": gamma_control}


def three_slot_route(state, report, pilot):
    after_u = execute(state, (U,))
    before_v = trial(after_u, D.output[0], True)
    board = execute(after_u, (V,))
    reading = check_new_table(board, (*outside(report), D.output, U.output[1:], V.output), report,
                              D.output, U.output[1:] + V.output)
    reading["trial"] = trial(board, D.output[0], not report)
    if pilot:
        return board, {"after_U_V": reading}
    board, replacements = replace_new(board, report)
    return board, {"before_V": before_v, "after_U_V": reading, "replacements": replacements}


def two_cross_route(state, report):
    x = R.step("outside cross on old slot two", (A[1], E[1]), 39)
    y = R.step("outside cross on old slot three", (A[2], F[0]), 45)
    spend_gamma = R.step("spend old slot four against first outside receipt", (A[3], x.output[0]), 51)
    board = execute(state, (x, y))
    eligible = trial(board, D.output[0], not report)
    ended = execute(board, (spend_gamma,))
    e_tail = E[2:] if report else (E[0], E[2], E[3])
    groups = (B, e_tail, F[1:], D.output, x.output[1:], y.output, spend_gamma.output)
    if report:
        groups += (REPORT.output,)
    checked_table(ended, groups, lambda d: (d.parity(D.output, 0),), () if report else (A[0],))
    return ended, {"common_payments": [x.row, y.row, spend_gamma.row], "after_two_crosses": eligible,
                   "after_last_receiver_slot_spent": trial(ended, D.output[0], False),
                   "whole_missing_table_equal_after_last_slot": True}


def run(pilot):
    seed, _ = R.opening(((1, 2), (3, 9), (4, 10)))
    before = execute(seed, (D,))
    paid = execute(before, (REPORT,))
    a, have = three_slot_route(paid, True, pilot)
    b, omitted = three_slot_route(before, False, pilot)
    assert tuple(row for row in a.roster if row != REPORT.row) == b.roster
    result = {"report": REPORT.row, "three_slot_route": {"paid": have, "omitted": omitted}}
    if not pilot:
        a, have = two_cross_route(paid, True)
        b, omitted = two_cross_route(before, False)
        assert tuple(row for row in a.roster if row != REPORT.row) == b.roster
        result["old_two_cross_route"] = {"paid": have, "omitted": omitted}
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.pilot), indent=2))
