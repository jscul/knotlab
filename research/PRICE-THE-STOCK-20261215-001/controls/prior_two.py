"""Literal example with two early uses of each primary issue before retirement."""

import json

from two_triples import Tape, arm_check, causal_check, next_issue, pay, literal_parts, trace, make as other_make


def make():
    tape = Tape()
    a = tape.pay("left_double", 1, 2)
    b = tape.pay("left_branch", 3, a[0])
    c = tape.pay("right_double", 4, 5)
    d = tape.pay("right_branch", 6, c[0])
    original_pairs = (a[4:], c[4:])
    test = {}
    for side, first, second in (("L", a, b), ("R", c, d)):
        f, g = [tape.pay(f"first_two_safe_{side}_{i}", first[i], second[i-1]) for i in (1, 2)]
        h = tape.pay(f"source_{side}", first[3], second[2])
        source = len(tape.rows)
        k = tape.pay(f"first_H_single_{side}", h[0], f[0])
        partner = f if side == "L" else g
        j = tape.pay(f"second_H_single_{side}", h[1], partner[1] if side == "L" else partner[0])
        remaining_f, remaining_g = (f[2:], g) if side == "L" else (f[1:], g[1:])
        test[side] = (source, second[3:], h, k, j, remaining_f, remaining_g)
    groups = {}
    for side, (_, final_b, h, q, helper, f, g) in test.items():
        leftovers = [helper[1:]]
        # Two earlier H uses. Here the special final order is H,Q,Q,H.
        for i, name in enumerate((h[2], q[0], q[1], h[3]), 1):
            helper = tape.pay(f"spent_panel_{side}_{i}", name, helper[0])
            if i < 4:
                leftovers.append(helper[1:])
        tape.pay(f"redeem_H_{side}", *h[4:])
        groups[side] = [final_b, f, g, q[2:], *leftovers, helper]
    return tape, groups, {side: row[0] for side, row in test.items()}, original_pairs


def run():
    tape, groups, sources, pairs = make()
    rank = len(tape.rows)
    d, saved, prices, fail = trace(tape.rows, {rank})
    assert fail is None
    arm_check(d, saved[rank], groups, pairs, spent=True)
    _, earlier_whole_groups, _, _, _ = other_make(spent=True)
    assert all(sorted(map(len, groups[label])) == sorted(map(len, earlier_whole_groups[label])) for label in "LR")
    final = {}
    for label, arm in groups.items():
        pair = (arm[0][0], 7)
        state, status = pay(d, saved[rank], pair, next_issue(tape.rows))
        assert status == "paid"
        sizes = sorted(map(len, literal_parts(d, state)))
        assert sizes == [2, 2, 2, 6, 6, 44, 46]
        final[label] = {"sizes": sizes, "causal_checks": causal_check(tape, groups, sources, pairs, pair, label, True)}
    return {"rows": prices, "sources": sources, "arm_groups": groups, "raw_partner_controls": final}


if __name__ == "__main__":
    print(json.dumps(run(), default=str, separators=(",", ":")))
