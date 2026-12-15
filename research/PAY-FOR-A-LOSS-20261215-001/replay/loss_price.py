"""Price first doubles only if a physical loss can follow before turn four."""

import argparse
import json
import sys
from fractions import Fraction as F
from functools import cache
from itertools import combinations, combinations_with_replacement
from math import comb, prod
from pathlib import Path


PRIOR = Path(__file__).resolve().parents[2] / "PRICE-THE-PARTS-20261215-001" / "replay"
sys.path.insert(0, str(PRIOR))
from nominees import Bounds, coupon, joint_coupon
from price import clean_hazard, packing, whole_partition


def late_coefficients(total, gate, turn, size, physical):
    enlarged = size + 4
    final = total + 8
    if turn == 2:
        return F(0), F(enlarged, final) if enlarged >= gate else F(0)
    second = total + 4
    before = F(enlarged, second)
    late = F(enlarged + 4, final) if enlarged + 4 >= gate else F(0)
    if late and physical:
        late -= F(30, final * (enlarged + 3))
    direct = before * (1 - late) + (1 - before) * F(enlarged, final)
    return before * late, direct if enlarged >= gate else F(0)


def share_pairs(groups):
    return sum(a * b for a, b in combinations(groups, 2))


@cache
def marked_exclusions(marks):
    large = tuple(g for g in marks if g >= 4)
    old_pairs = share_pairs(large)
    credit = 0
    for i, paid in enumerate(large):
        others = large[:i] + large[i+1:]
        safe = share_pairs(others)
        if paid == 6:
            safe += 10 * sum(others)
        elif paid == 5:
            safe += 6 * sum(others)
        credit += paid * (paid - 1) * safe
    return old_pairs, credit


@cache
def double_paid(total, gate, turn, size, marks, physical, ignored=0):
    """Unconditional useful-double price from one current part."""
    if size <= 2:
        return F(0)
    const, slope = late_coefficients(total, gate, turn, size, physical)
    if not const and not slope:
        return F(0)
    whole = total + 4 * (turn - 1)
    fixed = sum(g * (g - 1) for g in marks if g >= 4)
    unknown_slots = size - sum(marks) - ignored
    assert unknown_slots >= 0
    ceiling = packing(unknown_slots)
    if not physical:
        return (const + slope) * (fixed + ceiling) / (whole * (size - 1))
    if size == 4:
        return F(0)

    six = F(0)
    if size == 6:
        # When a full original group is itself the entire part. At turn two
        # its first double would leave at most one further local service.
        if turn == 1 and gate <= 14 and (marks == (6,) or not marks):
            six = F(6 * 10 * 14, total * (total + 4) * (total + 8)) * F(128, 455)
        if marks == (6,):
            return six
        ceiling = min(ceiling, 20)
    if not slope:
        return (const * (fixed + ceiling) / (whole * (size - 1))) if size != 6 else max(
            six, const * (fixed + ceiling) / (whole * (size - 1)))

    next_pairs = comb(size + 4, 2)
    # Here u counts directed paying pairs among the unmarked groups. Any
    # such profile has at least 5 max(0,u-4*unknown_slots) in groups of six.
    transition = 4 * unknown_slots
    common = 8 + 3 * marks.count(3)
    extra_unknown, extra_known = marked_exclusions(marks)
    extra_known += 22 * 30 * marks.count(6) + 2 * 12 * marks.count(4)

    def objective(u):
        directed = fixed + u
        total_safe = F(directed * directed, 2) + common * directed + extra_unknown * u + extra_known
        total_safe += 110 * max(0, u - transition)
        return (const + slope) * directed - slope * total_safe / next_pairs

    best = F(0)
    for lo, hi, extra_slope in ((0, min(ceiling, transition), 0), (transition, ceiling, 110)):
        if hi < lo:
            continue
        location = next_pairs * (1 + const / slope) - fixed - common - extra_unknown - extra_slope
        at = location.numerator // location.denominator
        candidates = {lo, hi, min(hi, max(lo, at)), min(hi, max(lo, at + 1))}
        best = max(best, *(objective(u) for u in candidates))
    return max(six, best / (whole * (size - 1)))


class DoubleBudget:
    def __init__(self, total, gate, mode):
        self.total, self.gate, self.mode = total, gate, mode
        self.second = {c: self.pay(2, c) for c in range(2, total + 3, 2)}
        self.daughters = whole_partition(self.second, total + 2)
        self.first = {c: self.initial(c) for c in range(2, total - 1, 2)}
        self.rest = whole_partition(self.first, total - 2)

    def pay(self, turn, c, marks=()):
        return double_paid(self.total, self.gate, turn, c, marks, self.mode != "service")

    def reserved_children(self, capacity, marks):
        if not marks:
            return self.daughters[capacity]
        base = sum(marks)
        kept = max(self.pay(2, c, marks) + self.daughters[capacity - c]
                   for c in range(base + base % 2, capacity + 1, 2))
        assert kept <= self.daughters[capacity]
        return kept

    def update_marks(self, c, marks):
        if c == 6 and marks == (6,):
            return F(0)
        capacity = c + 4
        outside = c - sum(marks)
        rows = [(comb(outside, 2), capacity, marks)]
        actual_double = F(0)
        for i, m in enumerate(marks):
            others = marks[:i] + marks[i+1:]
            if m == 3:
                rows.append((comb(m, 2), capacity-6, others))
                rows.append((m*outside, capacity-2, tuple(sorted((*others, 6)))))
            else:
                surviving = others or (6,)
                following = double_paid(self.total, self.gate, 2, capacity, surviving, True, m-2)
                actual_double += comb(m, 2) * following
                rows.append((m*outside, capacity, tuple(sorted((*others, m-1, 6)))))
            for j in range(i+1, len(marks)):
                q = marks[j]
                left = [n for n in (m-1, q-1) if n >= 3]
                followers = tuple(sorted((*marks[:i], *marks[i+1:j], *marks[j+1:], *left, 6)))
                retained = capacity - 2 * (2 - len(left))
                rows.append((m*q, retained, followers))
        row_count = sum(n for n, _, _ in rows) + sum(comb(m, 2) for m in marks if m > 3)
        assert row_count == comb(c, 2)
        rest = sum(n * self.reserved_children(cap, remaining) for n, cap, remaining in rows if n)
        return (actual_double + rest) / comb(c, 2)

    def initial(self, c, marks=()):
        if self.mode == "walk" and c <= 4:
            return F(0)
        part_hit = F(c, self.total)
        daughters = self.daughters[c + 4]
        if self.mode == "keep" and marks:
            marked_size = sum(marks)
            if c - marked_size >= 2:
                no_mark = F((c - marked_size) * (c - marked_size - 1), c * (c - 1))
                kept = self.reserved_children(c + 4, marks)
                daughters = (1 - no_mark) * daughters + no_mark * kept
        if self.mode == "walk" and marks:
            daughters = self.update_marks(c, marks)
        return self.pay(1, c, marks) + (1 - part_hit) * self.pay(2, c, marks) + part_hit * daughters


def cases(source, gate, mode):
    total = source + 4
    b = DoubleBudget(total, gate, mode)
    for c in range(6, total - 1, 2):
        d = b.initial(c, (6,))
        free = total - c
        yield "clean", (source, ("no nominee, issue and pair", c), F(0), d + b.first[2] + b.rest[free - 2])
        yield "exceptional", (source, ("no nominee, issue", c), F(0), d + b.rest[free])
        seen = []
        for r in (3, 4, 5):
            if 6+r > c:
                continue
            a = coupon(total, gate, 1, c, r)
            if not a:
                continue
            seen.append(r)
            d = b.initial(c, (r, 6))
            kind = "clean" if free == 2 else "clean_extra"
            yield kind, (source, ("one and pair", c, r), a, d + b.first[2] + b.rest[free - 2])
            yield "exceptional", (source, ("one", c, r), a, d + b.rest[free])
        for r, q in combinations_with_replacement(seen, 2):
            if 6+r+q <= c:
                a = joint_coupon(total, gate, 1, c, r, q)
                d = b.initial(c, (r, q, 6))
                yield "exceptional", (source, ("two", c, r, q), a, d + b.first[free])
                if free >= 4:
                    yield "exceptional_extra", (source, ("two and more", c, r, q), a, d + b.rest[free])


class Prices(Bounds):
    def __init__(self):
        super().__init__()
        self.fixed[F(27, 20)] = None
        self.fixed[F(35, 24)] = None
        self.target_weight_classes = {}

    def add(self, side, row):
        super().add(side, row)
        y = F(27, 20)
        s, role, a, d = row
        weight = {"clean": 1, "exceptional": y, "clean_extra": 1+y, "exceptional_extra": 2*y}[side]
        ratio = (a + y*d) / weight
        if side not in self.target_weight_classes or ratio > self.target_weight_classes[side][0]:
            self.target_weight_classes[side] = (ratio, s, role, a, d)

    def record(self):
        return {**super().record(), "classes_at_27/20": dict(self.target_weight_classes)}


def run(gate, end, mode):
    result = Prices()
    for source in range(max(gate, 6), end + 1, 2):
        for label, row in cases(source, gate, mode):
            result.add(label, row)
    finite = result.record()
    tail = end + 2
    d = F(20, tail+8) + F(10, tail+12)
    a = 1 - prod(1 - clean_hazard(tail + 4*j, tail + 4*j-2) for j in range(1, 4))
    result.add("clean", (tail, "tail", a, d))
    result.add("exceptional", (tail, "tail", 2*a, d))
    return {"finite_only": finite, "with_tail": result.record()}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pilot", action="store_true")
    p.add_argument("--mode", choices=("service", "loss", "keep", "walk"), required=True)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    end = 48 if args.pilot else (88 if args.mode == "walk" else 108)
    gates = (12, 14, 16, 18, 20) if args.pilot else range(2, 21, 2)
    report = {"mode": args.mode, "finite_through": end,
              "by_gate": {gate: run(gate, end, args.mode) for gate in gates}}
    if args.mode == "walk":
        at14 = report["by_gate"][14]["with_tail"]["classes_at_27/20"]
        assert max(row[0] for row in at14.values()) < F(999, 1000)
    args.output.write_text(json.dumps(report, default=str, indent=2) + "\n")


if __name__ == "__main__":
    main()
