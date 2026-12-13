"""Independent rational certificate for the two-deadline accounting bound."""

import argparse
import json
from fractions import Fraction
from itertools import combinations
from math import comb, isqrt, lcm


F = Fraction
SCALE = 10**24
R = (F(1), F(1), F(1, 5), F(0), F(0), F(0), F(0))


def ceil_fraction(value):
    return -(-value.numerator // value.denominator)


def sections(words, inputs):
    low, high = (1 << n for n in inputs)
    mask = low | high
    return tuple({word & ~mask for word in words if word & mask == selector and word ^ mask in words}
                 for selector in (0, low))


def grow(words, inputs, next_name):
    even, odd = sections(words, inputs)
    return {prefix | (suffix << next_name) for suffix in range(1, 63)
            for prefix in (even if suffix.bit_count() % 2 else odd)}


def pair_flip(words, pair):
    flip = (1 << pair[0]) | (1 << pair[1])
    return any(word ^ flip in words for word in words)


def third_draw():
    """Check every third pair after one representative of each second type."""
    initial = {word for word in range(1, 63) if word.bit_count() % 2 == 0}
    first = grow(initial, (0, 1), 6)
    ext = set(range(2, 12))
    assert all(pair_flip(first, p) for p in combinations(sorted(ext), 2))
    cases = []
    for second, multiplicity in (((2, 3), 6), ((6, 7), 15), ((2, 6), 24)):
        next_names = sorted((ext - set(second)) | set(range(12, 18)))
        words = grow(first, second, 12)
        assert all(pair_flip(words, p) for p in combinations(next_names, 2))
        losses, root_depleted, all_depleted = 0, 0, 0
        for paid in combinations(next_names, 2):
            rest = sorted(set(next_names) - set(paid))
            even, odd = sections(words, paid)
            assert even or odd
            if any(not pair_flip(even, p) and not pair_flip(odd, p) for p in combinations(rest, 2)):
                losses += 1
            root_depleted += int(sum(n < 6 for n in rest) <= 2)
            all_depleted += sum(sum(n//6 == supplier for n in rest) <= 2 for supplier in range(3))
        cases.append((multiplicity, losses, root_depleted, all_depleted))
    loss_probability = F(sum(w*k for w, k, _, _ in cases), 45*91)
    root_probability = F(sum(w*k for w, _, k, _ in cases), 45*91)
    expected_depletions = F(sum(w*k for w, _, _, k in cases), 45*91)
    assert (loss_probability, root_probability, expected_depletions) == (F(128, 455), F(100, 273), F(106, 273))
    return cases, loss_probability, root_probability, expected_depletions


def charges():
    v = [F(1), F(1)]
    for r in range(2, 7):
        # The test is affine in d after putting all terms over the same denominator.
        v.append(max((8*R[r] + (2*r-2*d)*v[r-1] + d*v[r-2]) / (8+2*r-d)
                     for d in (0, 2*(r//2))))
    assert v == [F(1), F(1), F(7, 15), F(11, 45), F(7, 45), F(29, 315), F(1, 15)]
    g = F(0)
    gains = []
    for k in range(1, 513):
        next_g = (8*k*g + min(1, F(k, 15))) / (8*k-4)
        gains.append(next_g-g)
        if k <= 15:
            assert next_g == F(k, 60)
        else:
            assert (next_g+F(1, 4))**2 <= F(k, 60)
        g = next_g
    assert all(a >= b for a, b in zip(gains, gains[1:]))
    return v


def root_at_three(payoffs):
    """First two draws leave 2, 4, or 3 original letters respectively."""
    return F(sum(weight * sum(comb(r, hit)*comb(14-r, 2-hit)*payoffs[r-hit] for hit in range(3))
                 for weight, r in ((6, 2), (15, 4), (24, 3))), 45*91)


def prefix_bounds(j, third):
    if j == 3:
        return third, third
    horizon = [1, 1, 1, 0, 0, 0, 0]
    denominator, accrual, root = 1, 0, None
    for i in reversed(range(j)):
        if i == 2:
            root = root_at_three(horizon) / denominator
        m = 6 + 4*i
        next_horizon = [m*denominator]*3
        for r in range(3, 7):
            next_horizon.append(max(d*horizon[r-2] + (2*r-2*d)*horizon[r-1] + (m-2*r+d)*horizon[r]
                                    for d in (max(0, 2*r-m), 2*(r//2))))
        accrual = m*accrual + next_horizon[6]
        denominator *= m
        horizon = next_horizon
    return min(F(j//2), F(accrual, denominator)), root


def old_fee_tables(v, tighten):
    """Direct integer maximization over the deficits at the stopped cut."""
    out = {j: [] for j in range(3, 90)}
    for k in range(16):
        rates = tuple(min(F(1), k*x) for x in v) if k else R
        if not tighten:
            slope = max((rates[r] - rates[6]) / (6-r) for r in range(6))
            for j, row in out.items():
                row.append(min(j+1, (j+1)*rates[6] + 2*j*slope))
            continue
        den = lcm(*(x.denominator for x in rates))
        # Spending d of a supplier's six leaves its reward at rates[6-d].
        rewards = tuple(int(x*den) for x in reversed(rates))
        table = [0]
        for born in range(1, 91):
            table = [max(rewards[d] + table[spent-d] for d in range(max(0, spent-len(table)+1), min(6, spent)+1))
                     for spent in range(min(178, 6*born)+1)]
            if born >= 4:
                j = born-1
                out[j].append(F(table[2*j], den))
    return out


def majorant(j, old):
    if j < 90:
        old_slope = F(7*j, 100) + F(1, 15)
        old_intercept = max(fee-k*old_slope for k, fee in enumerate(old[j][:j//2+1]))
        # All existing charges are saturated at k=15. Larger k cannot attain the maximum.
        assert j//2 < 15 or old[j][15] == j+1
    else:
        old_intercept, old_slope = F(j+1), F(0)
    tangent = max(F(1), F(isqrt((16*j)//150), 4))
    factor = 4*j+2
    return old_intercept + factor*(tangent-1)/4, old_slope + factor/(60*tangent)


def tail(n, tighten):
    assert n >= 512
    z = n-1
    if not tighten:
        # Same integrable majorant as the original certificate.
        return F(15, 2) * (F(1, z) + F(1, z*z) + F(41, 5*isqrt(120*z)))
    assert n >= 1024
    # A slot i has survival <= (4i*i-1)/(4j*j-1) <= (i/j)**2.
    # At most floor(j/2) distinct slots issue records, one at each slot.
    # Their largest possible weighted sum is at the latest such slots;
    # the upper rectangle-integral correction is at most j*j.
    # Thus E[k | K=j] <= 7*j/24+1, and the tangent to the square root
    # gives an expected cost <= 1/2+(4*j+2)*sqrt((7*j/24+1)/60).
    assert (4+F(2, n))**2 * (F(7, 24)+F(1, n)) / 60 <= F(7, 25)**2
    sqrt_lower = F(isqrt(z*10**12), 10**6)
    return F(15, 2) * (F(1, 4*z*z) + F(14, 25)/sqrt_lower)


def finite_bound(n, rank_limit, bounds, old, tightened_tail):
    a = b = later = tilted = 0
    for j in reversed(range(3, n)):
        hazard_weight = F(60, (2*j+3)*(2*j+5)*(2*j+7))
        intercept, slope = majorant(j, old)
        rank, opening = bounds[j] if j <= rank_limit else (F(j//2), F(1))
        a += ceil_fraction(SCALE*hazard_weight*intercept*opening)
        # Upper-round the terms of the suffix sum before applying the closed survival product.
        square = 4*j*j-1
        tilted += ceil_fraction(SCALE*hazard_weight*slope/square)
        nonincreasing = max(later, tilted*square)
        b += ceil_fraction((nonincreasing-later)*rank)
        later = nonincreasing
    parts = [F(a, SCALE), F(b, SCALE), tail(n, tightened_tail)]
    return {"cutoff": n, "rank_cutoff": rank_limit, "intercept_upper_millionths": ceil_fraction(parts[0]*10**6),
            "live_records_upper_millionths": ceil_fraction(parts[1]*10**6),
            "tail_upper_millionths": ceil_fraction(parts[2]*10**6),
            "total_upper_millionths": ceil_fraction(sum(parts)*10**6)}


def run(pilot):
    cases, third, root, depleted = third_draw()
    assert root_at_three([1, 1, 1, 0, 0, 0, 0]) == root
    v = charges()
    old = old_fee_tables(v, False)
    improved = old_fee_tables(v, True)
    assert all(a <= b for j in old for a, b in zip(improved[j], old[j], strict=True))
    rank_limit = 32 if pilot else 512
    bounds = {j: prefix_bounds(j, third) for j in range(3, rank_limit+1)}
    reported = finite_bound(512 if pilot else 16384, rank_limit, bounds, old, False)
    smaller = finite_bound(1024 if pilot else 4096, rank_limit, bounds, improved, True)
    if not pilot:
        assert reported["total_upper_millionths"] == 958115, reported
    return {"third_draw_cases_multiplicity_losses_root_depletions_all_supplier_depletions": cases,
            "third_loss_probability": str(third), "third_root_depletion_probability": str(root),
            "third_expected_number_of_depleted_suppliers": str(depleted),
            "supplier_charges": [str(x) for x in v], "independent_original_cutoffs": reported,
            "smaller_cutoff_exact_supplier_optimization": smaller}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.pilot), indent=2))
