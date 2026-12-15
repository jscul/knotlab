"""Exact first-double charge and tree-code arithmetic."""

import argparse
from fractions import Fraction
import json


def even_ceiling(n):
    return n + n % 2


def supremum(a, b, c, d, least):
    """Supremum of (a*s+b)/(c*s+d) over the even sizes s >= least."""
    assert c > 0 and least % 2 == 0 and c * least + d > 0
    finite = (a * least + b) / (c * least + d)
    infinite = a / c
    return max(finite, infinite)


def upper_bounds(offset=Fraction(0), use_receipt=True):
    """Charge s-offset at an early double and zero at a four-single return."""
    next_hit_bound = Fraction(0)
    results = []
    for r in (3, 4, 5, 6):
        slope = 2 * next_hit_bound + r - 1
        intercept = -2 * r * next_hit_bound - (r - 1) * offset
        fallback = supremum(slope, intercept, 2, -r - 1, even_ceiling(r))
        # Conditional union touch weights the same objective by a_r(s).
        helper_slope = r * slope + 12 * fallback
        helper_intercept = r * (intercept + (r + 1) * fallback) - (r + 6) * (r + 7) * fallback
        helper = supremum(helper_slope, helper_intercept, 2 * (r + 6), -(r + 6) * (r + 7),
                          even_ceiling(r + 6))
        results.append((r, fallback, helper))
        next_hit_bound = helper if use_receipt else fallback
    return results


def direct_check(offset, bounds, finite_boundary):
    """Evaluate the uncombined rational expressions on representative sizes."""
    previous = Fraction(0)
    for r, fallback, helper in bounds:
        for s in range(even_ceiling(r), finite_boundary + 1, 2):
            p = Fraction(r - 1, 2 * s - r - 1)
            plain = p * (s - offset) + (1 - p) * previous
            assert plain <= fallback
            if s >= r + 6:
                a = Fraction(r * (2 * s - r - 1), (r + 6) * (2 * s - r - 7))
                assert a * plain + (1 - a) * fallback <= helper
        previous = helper


def tree_counts(boundary):
    count = [0, 2]
    for n in range(2, boundary):
        convolution = sum(count[i] * count[n - i] for i in range(1, n))
        count.append(5 * convolution - 2 * count[-1])
    assert count[:4] == [0, 2, 16, 288]
    return count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bound", type=int, default=64)
    args = parser.parse_args()
    assert args.bound >= 10
    raw = upper_bounds(use_receipt=False)
    plain = upper_bounds()
    entropy = upper_bounds(Fraction(3, 2))
    prefix = upper_bounds(Fraction(25, 16))
    assert [b for _, b, _ in raw] == [2, 4, 6, Fraction(17, 2)]
    assert plain[-1][1] == Fraction(49, 6)
    assert entropy[-1][1] == Fraction(43, 6)
    assert prefix[-1][1] == Fraction(343, 48)
    for offset, bounds in ((Fraction(0), plain), (Fraction(3, 2), entropy), (Fraction(25, 16), prefix)):
        direct_check(offset, bounds, args.bound)

    x = Fraction(1, 36)
    root = Fraction(1, 10)
    assert 2 * x + 4 * root * root / (1 - root) == root
    assert root - 2 * x - 16 * x * x == Fraction(13, 405)
    weight = sum(c * x**n for n, c in enumerate(tree_counts(args.bound)))
    assert weight < root
    assert 36**9 * 4**16 < 31**16  # 36^(9/16) < 31/4, bounds the Kraft sum.
    assert Fraction(1, 2) + 2 * Fraction(31, 4) * Fraction(13, 405) < 1
    assert 36**17 < 2**88 and 1 + Fraction(343, 48) * Fraction(88, 17) < 38
    assert 36**5 < 2**26 and 135**2 < 2 * 109**2
    assert Fraction(1, 2) + Fraction(43, 6) * Fraction(26, 5) < 38
    output = {"finite_sizes_checked_through": args.bound, "rows_r_unassisted_assisted": {
        "initial_8.5": raw, "zero_offset": plain, "entropy_offset_3/2": entropy,
        "prefix_offset_25/16": prefix}, "tree_mass_bound": root,
        "prefix_kraft_bound": Fraction(1, 2) + 2 * Fraction(31, 4) * Fraction(13, 405)}
    print(json.dumps(output, default=str, separators=(",", ":")))


if __name__ == "__main__":
    main()
