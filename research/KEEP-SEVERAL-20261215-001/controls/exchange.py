"""All first triple-touch prices and matched second services from a seed panel."""

from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction
from itertools import combinations_with_replacement
import json
from math import comb, prod
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "KEEP-THE-BLOCK-20261215-001/paired"))
from physical import Tape, raw
from paired import conjunction, issue_groups, literal_parts, parity, pay, rename


def weight_at(value):
    weights = [Fraction(0)]
    for size in range(3, 7):
        weights.append(size * (1 + 2 * weights[-1]) / (value + 2 * size))
    return dict(zip(range(2, 7), weights))


def interval():
    def polynomial(t):
        return (((t + 30) * t + 272) * t + 288) * t - 5760

    lo, hi = Fraction("3.49528"), Fraction("3.49530")
    assert polynomial(lo) < 0 < polynomial(hi)
    upper, lower = weight_at(lo), weight_at(hi)
    gap = (lower[4] + lower[5] - upper[3] - 1, upper[4] + upper[5] - lower[3] - 1)
    assert Fraction("0.04316") < gap[0] < gap[1] < Fraction("0.04319")
    return {"lambda_bracket": [lo, hi], "Z_minus_X_weight_bracket": gap}


def opener():
    t = Tape()
    for p in ((1, 2), (3, 9), (4, 10), (5, 15)):
        t.spend(*p)
    groups = ((6, 7, 8), (11, 12, 13, 14), (16, 17, 18, 19, 20), tuple(range(21, 27)), tuple(range(27, 33)))
    assert t.d.negate(t.state[0]) == raw(t.d, t.state[1], groups, 0)
    return t, groups


def split_price(d, s, second_issue):
    parts = literal_parts(d, s)
    by_name = {name: part for part in parts for name in part}
    names = len(s[1])
    mass = loss_mass = Fraction(0)
    total, loss_count = 0, 0
    groups = issue_groups(s[1])
    for i, j in combinations_with_replacement(range(len(groups)), 2):
        a, b = groups[i], groups[j]
        if i == j and len(a) < 2:
            continue
        pair, multiplicity = (a[:2], comb(len(a), 2)) if i == j else ((a[0], b[0]), len(a) * len(b))
        part = by_name[pair[0]]
        if by_name[pair[1]] != part:
            assert not d.meet(s[0], pair)
            continue
        child, status = pay(d, s, pair, second_issue)
        assert status == "paid"
        next_parts = literal_parts(d, child)
        old = part - set(pair)
        separated = sum(bool(old & p) for p in next_parts) > 1
        price = Fraction(2 * multiplicity, names * (len(part) - 1))
        mass += price
        total += multiplicity
        if separated:
            loss_mass += price
            loss_count += multiplicity
    assert mass == 1
    return {"all_legal_second_pairs": total, "separating_old_second_pairs": loss_count, "priced_mass": mass,
            "chance_of_old_separation": loss_mass}


def matched(d, x, z, common, special, replacement):
    assert x[1] - z[1] == {replacement} and z[1] - x[1] == {special}
    remapping = {special: replacement}
    left = set(literal_parts(d, x))
    right = {frozenset(remapping.get(name, name) for name in p) for p in literal_parts(d, z)}
    assert left == right
    assert rename(d, z[0], remapping) != x[0]
    return {"Z_to_X_map": remapping, "same_menus": True, "old_pair": common, "same_complete_relation": False}


def run(pilot):
    tape, groups = opener()
    d, opening = tape.d, tape.state
    if pilot:
        return {"start_birth": len(tape.rows), "groups": groups, "brackets": interval()}
    fresh = tuple(range(33, 39))
    next_fresh = tuple(range(39, 45))
    triple, four, five, six, other_six = groups
    cases = []
    split = {}
    for j, partner in enumerate(groups):
        pair = triple[:2] if j == 0 else (triple[0], partner[0])
        multiplicity = comb(3, 2) if j == 0 else 3 * len(partner)
        child, status = pay(d, opening, pair, fresh)
        assert status == "paid"
        sizes = sorted(map(len, literal_parts(d, child)))
        if j == 0:
            expected = conjunction(d, [raw(d, fresh, (fresh,), 0), raw(d, child[1] - set(fresh), groups[1:], 1)])
            assert sizes == [6, 22]
        else:
            remaining_groups = list(groups[1:])
            remaining_groups[j - 1] = partner[1:]
            expected = conjunction(d, [parity(d, triple[1:], 1),
                                        raw(d, child[1] - set(triple[1:]), [*remaining_groups, fresh], 0)])
            assert sizes == [2, 26]
            if j in (1, 3):
                split[j] = child
        assert d.negate(child[0]) == expected
        cases.append({"paid_representative": pair, "multiplicity": multiplicity,
                      "whole_draw_price": Fraction(multiplicity, 276), "post_sizes": sizes})
    x, z = split[1], split[3]
    controls = {"at_first_use": matched(d, x, z, triple[1:], four[0], six[0]),
                "second_on_X": split_price(d, x, next_fresh), "second_on_Z": split_price(d, z, next_fresh)}
    for label, pair in (("pair_redemption", triple[1:]), ("other_common_stock_cross", (five[0], other_six[0]))):
        xx, x_status = pay(d, x, pair, next_fresh)
        zz, z_status = pay(d, z, pair, next_fresh)
        assert x_status == z_status == "paid"
        controls[label] = matched(d, xx, zz, triple[1:], four[0], six[0])
        controls[label]["paid"] = pair
        controls[label]["whole_next_price_each"] = Fraction(1, 14 if label == "pair_redemption" else 350)
    assert controls["second_on_X"]["chance_of_old_separation"] == Fraction(69, 350)
    assert controls["second_on_Z"]["chance_of_old_separation"] == 0
    return {"preparation": tape.rows, "seed_to_cut_price": prod(row["global_price"] for row in tape.rows),
            "opening_groups": groups, "choices_touching_triple": cases, "sum_triple_touch_mass": Fraction(66, 276),
            "comparison_controls": controls, "brackets": interval()}


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.pilot), indent=2, default=str))
