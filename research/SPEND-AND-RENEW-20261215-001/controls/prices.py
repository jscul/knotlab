"""Relative-role count including the first root collapse in a spent chain."""

from collections import defaultdict
from fractions import Fraction
import json

from renew import same_side_pairs


def combine(groups):
    return [a + b for a, b in zip(*groups)]


def loss(profiles, n, s, partner_size):
    for side, counts in enumerate(profiles):
        count = counts[partner_size - 3]
        if not count:
            continue
        groups = [list(row) for row in profiles]
        groups[0][0] -= 1
        groups[side][partner_size - 3] -= 1
        groups[side][partner_size - 4] += 1
        groups[0][3] += 1
        collapsed = side == 1
        if collapsed:
            groups = [combine(groups)]
        probability = Fraction(6 * partner_size * count, n * (s - 1))
        yield groups, n + 4, s + 2 - 2 * collapsed, collapsed, probability


def spending(profiles, n, s):
    for side, profile in enumerate(profiles):
        old_six_count = profile[3] - (side == 0)
        if not old_six_count:
            continue
        groups = [list(row) for row in profiles]
        collapsed = side == 1
        if collapsed:
            groups = [combine(groups)]
        p = Fraction(72 * old_six_count, n * (s - 1))
        current_n, current_s = n + 4, s + 4 - 2 * collapsed
        for slots, gain in ((30, 4), (24, 4), (18, 2)):
            p *= Fraction(2 * slots, current_n * (current_s - 1))
            current_n += 4
            current_s += gain
        p *= Fraction(2, current_n)
        groups[0][2] += 4
        groups[0][3] -= 1
        yield groups, current_n + 4, current_s, collapsed, p


def D(profiles, n, s):
    if len(profiles) == 1:
        triples = 3 * profiles[0][0]
        receivers = same_side_pairs(s, triples, s)
    else:
        a, b = (sum(size * count for size, count in enumerate(row, 3)) for row in profiles)
        k, l = (3 * row[0] for row in profiles)
        receivers = same_side_pairs(a, k, s) + same_side_pairs(b, l, s)
        receivers += [(s + 2, (a - k) * (b - l)), (s, k * (b - l) + l * (a - k)), (s - 2, k * l),
                      (a + 5, 2 * (a - k)), (a + 3, 2 * k), (b + 5, 2 * (b - l)), (b + 3, 2 * l), (6, 1)]
    p = Fraction(5 + (len(profiles) == 1), 5) + Fraction(4, 3)
    p += sum(Fraction(v, (s - 1) * (k - 1)) for k, v in receivers)
    return Fraction(60, n * (n + 4)) * p


def complete(side):
    u, v = [1, 4, 4, 2], [1, 3, 6, 1]
    opening = [u, v] if side == "U" else [v, u]
    states = [(opening, 120, 104, "never", Fraction(1))]
    stages = (("f", lambda groups, n, s: loss(groups, n, s, 4)), ("f_helper", spending),
              ("g", lambda groups, n, s: loss(groups, n, s, 4)), ("g_helper", spending))
    for phase, law in stages:
        states = [(after, to_n, to_s, phase if at else old, price * prob)
                  for groups, n, s, old, price in states for after, to_n, to_s, at, prob in law(groups, n, s)]
    total = defaultdict(Fraction)
    by_phase = defaultdict(Fraction)
    odds_joint = defaultdict(Fraction)
    for partner_size in (4, 5, 6):
        for groups, n, s, old, price in states:
            for after, to_n, to_s, at, prob in loss(groups, n, s, partner_size):
                phase = "t" if at else old
                assert to_n == 172 and to_s == (138 if phase == "never" else 136)
                by_phase[f"{partner_size}:{phase}"] += price * prob
                total[partner_size] += price * prob
                odds_joint[partner_size] += price * prob * D(after, to_n, to_s)
    return {"weights_by_partner_and_collapse_stage": dict(by_phase), "weights_by_partner": dict(total),
            "P_D_by_partner": {k: odds_joint[k]/total[k] for k in total},
            "P_D_all_qualified": sum(odds_joint.values())/sum(total.values()), "P_qualified": sum(total.values())}


if __name__ == "__main__":
    u, v = complete("U"), complete("V")
    print(json.dumps({"U": u, "V": v, "exact_weight_U_over_V": u["P_qualified"]/v["P_qualified"],
                      "P_D_U_minus_V": u["P_D_all_qualified"] - v["P_D_all_qualified"]}, default=str, separators=(",", ":")))
