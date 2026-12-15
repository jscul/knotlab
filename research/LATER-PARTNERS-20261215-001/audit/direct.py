"""Price a direct J successor at the original two expiry rates."""

import argparse
import json
from fractions import Fraction as F
from math import comb, lcm
from pathlib import Path
from sys import path

RETURNS = Path(__file__).resolve().parents[2] / "AFTER-THE-DOUBLE-20261215-001" / "returns"
path.insert(0, str(RETURNS))
from fiveprice import SCALE, first


def first_touch_fees():
    # Stop following the original survivors on the first use of a nontagged one.
    # The specific survivor's entire old standalone value is then allowed.
    guard = dict.fromkeys((1, 2, 3), F(1))
    pure = F(3, 7)
    stages = {}
    for h in (14, 10, 6):
        inside = comb(h, 2) * F(h + 2, h)
        for k in (2, 3):
            c = (h + k) % 2
            numerator = inside * guard[k] + (k - 1) * c + comb(k - 1, 2)
            denominator = comb(h + k, 2) + (h + k) * c
            guard[k] = max(numerator / denominator, F(k - 1, h + k))
        pure = (3 + inside * pure) / (comb(h + 3, 2) + h + 3)
        stages[h] = tuple(str(v) for v in (guard[2], guard[3], pure))

    six, coupled = F(9, 25), F(43, 100)
    fees = [k * guard[k] * six for k in (1, 2, 3)]
    extras = six * (F(1, 3) + pure + F(5, 22)) + coupled / 2
    fees[-1] += extras
    return fees, extras, stages


def compute(cap, horizon):
    fees, extras, stages = first_touch_fees()
    units = lcm(*(fee.denominator for fee in fees))
    rewards = (0, 0, 0, *(int(units * fee) for fee in fees))
    single_five = F(first(cap, horizon, rewards), units * SCALE)
    exterior_pair = 10 * F(678125405, 10**10) * F(3, 8) * F(1, 5)
    all_direct = 2 * single_five + exterior_pair
    # A check using the earlier separate first-double and size-five prices.
    first_only = max(fees[0], fees[1], fees[2] - extras)
    old_chances = 2 * (first_only * F(32578841, 10**8)
                       + extras * F(20762549, 10**8)) + exterior_pair
    return {
        "cap": cap, "horizon": horizon, "stages_h_two_three_pure": stages,
        "r3_r4_r5": [str(fee) for fee in fees], "fee_units": units,
        "one_five": str(single_five), "sixteen": str(2 * single_five),
        "pair": str(exterior_pair), "combined": str(all_direct),
        "combined_decimal": float(all_direct),
        "separate_old_chances": str(old_chances),
        "separate_old_chances_decimal": float(old_chances),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("cap", type=int)
    parser.add_argument("horizon", type=int)
    args = parser.parse_args()
    print(json.dumps(compute(args.cap, args.horizon), indent=2))
