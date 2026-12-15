"""Partition budgets for a nominee still missing a prerequisite single."""

import argparse
import json
from fractions import Fraction
from functools import cache
from itertools import combinations_with_replacement
from math import prod
from pathlib import Path

from price import clean_hazard, packing, tail_double, value_by_part


@cache
def coupon(total, limit, turn, size, unspent):
    if turn == 4 or size + 4 * (3 - turn) < limit:
        return Fraction()
    still = coupon(total, limit, turn + 1, size, unspent)
    grown = coupon(total, limit, turn + 1, size + 4, unspent)
    whole = total + 4 * (turn - 1)
    touch = Fraction(size, whole)
    allowance = (1 - touch) * still + touch * grown
    crossed = Fraction(2 * unspent * (size - unspent), whole * (size - 1))
    if unspent == 3:
        return allowance + crossed * (1 - grown) if size >= limit else allowance
    advanced = coupon(total, limit, turn + 1, size + 4, unspent - 1)
    assert advanced >= grown
    return allowance + crossed * (advanced - grown)


def savings(total, limit, size, groups):
    used = sum(groups)
    pairs = sum(r * (r - 1) for r in groups if r >= 4)
    numerator = packing(size) - packing(size - used) - pairs
    assert numerator >= 0
    first = Fraction(numerator, total * (size - 1)) if size >= limit - 8 else 0
    second = (Fraction(numerator * (total - size), total * (total + 4) * (size - 1))
              if size >= limit - 4 else 0)
    return first + second


def shared_credit(total, limit, size, groups):
    if groups != (3, 3) or size < limit:
        return Fraction()
    first = Fraction(18, total * (size - 1))
    next_if_unchanged = Fraction(18 * (total - size), total * (total + 4) * (size - 1))
    return first + next_if_unchanged


@cache
def after_joint(total, limit, turn, capacity, r, q):
    if turn == 4 or capacity + 4 * (3 - turn) < limit:
        return Fraction()
    if r == 0:
        return coupon(total, limit, turn, capacity, q) if q else Fraction()
    unique = max(coupon(total, limit, turn, capacity, mark) for mark in (r, q))
    together = (joint_coupon(total, limit, turn, c, r, q)
                for c in range(2, capacity + 1, 2) if c >= r + q)
    divided = (coupon(total, limit, turn, c, r) + coupon(total, limit, turn, capacity - c, q)
               for c in range(2, capacity - 1, 2) if c >= r and capacity - c >= q)
    return max((unique, *together, *divided))


@cache
def joint_coupon(total, limit, turn, size, r, q):
    if turn == 4 or size + 4 * (3 - turn) < limit:
        return Fraction()
    whole = total + 4 * (turn - 1)
    touch = Fraction(size, whole)
    denominator = whole * (size - 1)
    other = size - r - q
    one_r, one_q, both = (Fraction(2 * count, denominator) for count in (r * other, q * other, r * q))

    def used(mark, changed):
        if not changed or (mark == 3 and size < limit):
            return mark
        return mark - 1 if mark > 3 else 0

    def after(changed_r, changed_q):
        remain = sorted((used(r, changed_r), used(q, changed_q)))
        paid = 0 in remain
        return paid + after_joint(total, limit, turn + 1, size + 4, *remain)

    stay = joint_coupon(total, limit, turn + 1, size, r, q)
    return ((1 - touch) * stay + (touch - one_r - one_q - both) * after(False, False)
            + one_r * after(True, False) + one_q * after(False, True) + both * after(True, True))


def cases_at(source, limit, couple, extra):
    total = source + 4
    values, best = value_by_part(source, limit)
    yield "clean", (source, "no nominee", Fraction(), values[2] + best[total - 2])
    yield "exceptional", (source, "no nominee", Fraction(),
                          max(values[c] + best[total - c] for c in range(2, total - 1, 2)))
    for c in range(max(10, limit - 8), total - 1, 2):
        jobs = []
        for r in (3, 4, 5):
            if r + 6 > c:
                continue
            a = coupon(total, limit, 1, c, r)
            if not a:
                continue
            jobs.append((r, a))
            d = values[c] - savings(total, limit, c, (6, r))
            if not extra or c == total - 2:
                yield "clean", (source, ("one and pair", c, r), a, d + values[2] + best[total - c - 2])
            else:
                yield "clean_extra", (source, ("one, pair and more", c, r), a, d + values[2] + best[total - c - 2])
            yield "exceptional", (source, ("one", c, r), a, d + best[total - c])
        for (r, a), (q, b) in combinations_with_replacement(jobs, 2):
            groups = (r, q)
            if 6 + r + q <= c:
                d = values[c] - savings(total, limit, c, (6, *groups))
                credit = (joint_coupon(total, limit, 1, c, *groups) if couple
                          else a + b - shared_credit(total, limit, c, groups))
                rest = values[total - c] if extra else best[total - c]
                yield "exceptional", (source, ("two", c, r, q), credit, d + rest)
                if extra and c < total - 2:
                    yield "exceptional_extra", (source, ("two and more", c, r, q), credit, d + best[total - c])


class Bounds:
    def __init__(self):
        self.lower = None
        self.upper = None
        self.fixed = {r: None for r in (Fraction(1), Fraction(6, 5), Fraction(5, 4), Fraction(13, 10),
                                         Fraction(41, 30), Fraction(11, 8), Fraction(7, 5), Fraction(10, 7),
                                         Fraction(3, 2))}
        self.by_class = {}
        self.count = 0
        self.no_price = None

    def add(self, side, row):
        s, role, a, d = row
        self.count += 1
        if side.startswith("exceptional"):
            multiplier = 2 if side.endswith("_extra") else 1
            if d >= multiplier:
                self.no_price = row
            else:
                bound = a / (multiplier - d)
                if not self.lower or bound > self.lower[0]:
                    self.lower = (bound, s, role, a, d)
        else:
            multiplier = 1 if side.endswith("_extra") else 0
            if d > multiplier:
                bound = (1 - a) / (d - multiplier)
                if not self.upper or bound < self.upper[0]:
                    self.upper = (bound, s, role, a, d)
        for y, best in self.fixed.items():
            weight = {"clean": 1, "clean_extra": 1+y, "exceptional": y, "exceptional_extra": 2*y}[side]
            ratio = (a + y * d) / weight
            if not best or ratio > best[0]:
                self.fixed[y] = (ratio, side, s, role, a, d)
            if y == Fraction(41, 30) and (side not in self.by_class or ratio > self.by_class[side][0]):
                self.by_class[side] = (ratio, s, role, a, d)

    def record(self):
        return {"passes": self.no_price is None and max(1, self.lower[0]) < self.upper[0],
                "minimum_open_lower": self.lower, "maximum_open_upper": self.upper,
                "double_at_least_one": self.no_price, "cases": self.count,
                "maxima_at_fixed_weights": {str(y): row for y, row in self.fixed.items()},
                "classes_at_41/30": dict(self.by_class)}


def check(limit, end, couple, extra):
    bounds = Bounds()
    for s in range(limit, end + 1, 2):
        total = s + 4
        for j in (1, 2, 3):
            for r in (3, 4, 5):
                values = tuple(coupon(total, limit, j, c, r)
                               for c in range(6, total + 4*(j - 1) - 1, 2))
                assert tuple(sorted(values)) == values
        for side, row in cases_at(s, limit, couple, extra):
            bounds.add(side, row)
    finite = bounds.record()
    tail = end + 2
    d = tail_double(limit, tail)
    a = 1 - prod(1 - clean_hazard(tail + 4 * j, tail + 4 * j - 2) for j in range(1, 4))
    bounds.add("clean", (tail, "tail", a, d))
    bounds.add("exceptional", (tail, "tail", 2*a, d))
    return {"finite_only": finite, "with_tail": bounds.record()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--joint", action="store_true")
    parser.add_argument("--extra-parts", action="store_true")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    end = 48 if args.pilot else 144
    limits = (18, 20) if args.pilot else range(12, 23, 2)
    report = {"finite_through": end, "joint_nominees": args.joint, "extra_part_weight": args.extra_parts,
              "limits": {k: check(k, end, args.joint, args.extra_parts) for k in limits}}
    if args.joint and args.extra_parts and not args.pilot:
        maxima = report["limits"][20]["with_tail"]["classes_at_41/30"]
        assert max(row[0] for row in maxima.values()) < Fraction(249, 250)
    args.output.write_text(json.dumps(report, default=str, indent=2) + "\n")


if __name__ == "__main__":
    main()
