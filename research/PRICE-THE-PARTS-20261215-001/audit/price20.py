"""Independent size-20 certificate using single-candidate prices throughout."""

from fractions import Fraction as F
from math import comb, prod
from sys import argv

from price22 import hazard, packing, partitions


WEIGHT = F(1373, 1000)


def candidate_table(v):
    """Price one candidate for up to three services and check size domination."""
    costs = {}
    for turn in (3, 2, 1):
        total = v + 4 * (turn - 1)
        for c in range(4, total, 2):
            for r in range(3, min(5, c) + 1):
                same = costs.get((turn + 1, c, r), F(0))
                grown = costs.get((turn + 1, c + 4, r), F(0))
                value = F(total - c, total) * same + F(c, total) * grown
                if r >= 4 or c >= 20:
                    after_single = costs.get((turn + 1, c + 4, r - 1), F(0)) if r >= 4 else F(1)
                    assert after_single >= grown
                    single = F(2 * r * (c - r), total * (c - 1))
                    value += single * (after_single - grown)
                assert value >= costs.get((turn, c - 2, r), F(0))
                costs[turn, c, r] = value
    return costs


def examine(s, packed):
    v = s + 4
    coupons = candidate_table(v)
    second = [F(0)] * (v + 5)
    for c in range(16, len(second), 2):
        second[c] = F(packed[c], (v + 4) * (c - 1))
    after_hit = partitions(second)
    doubles = [F(0)] * (v + 1)
    for c in range(2, v, 2):
        first = F(packed[c], v * (c - 1)) if c >= 12 else F(0)
        doubles[c] = first + F(v - c, v) * second[c] + F(c, v) * after_hit[c + 4]
    best = partitions(doubles)
    clean = WEIGHT * (doubles[2] + best[v - 2])
    other = max(doubles[c] + best[v - c] for c in range(2, v, 2))
    for c in range(10, v, 2):
        for r in (3, 4, 5):
            if 6 + r > c:
                continue
            for q in (0, 3, 4, 5):
                if 6 + r + q > c or (q and q < r):
                    continue
                fee = coupons[1, c, r]
                if q:
                    fee += coupons[1, c, q]
                if r == q == 3 and c >= 20:
                    both_first = F(18, v * (c - 1))
                    both_if_outside = F((v - c) * 18, v * (v + 4) * (c - 1))
                    neither_pays = F(c * comb(c - 6, 2), v * comb(c, 2))
                    both_if_served = neither_pays * F(18, (v + 4) * (c + 3))
                    fee -= both_first + both_if_outside + both_if_served
                groups = [6, r] + ([q] if q else [])
                fixed_pairs = sum(g * (g - 1) for g in groups if g >= 4)
                saved = packed[c] - packed[c - sum(groups)] - fixed_pairs
                assert saved >= 0
                reserve = F(saved, v * (c - 1)) if c >= 12 else F(0)
                if c >= 16:
                    reserve += F((v - c) * saved, v * (v + 4) * (c - 1))
                part_cost = doubles[c] - reserve
                other = max(other, fee / WEIGHT + part_cost + best[v - c])
                if not q:
                    clean = max(clean, fee + WEIGHT * (part_cost + doubles[2] + best[v - c - 2]))
    return clean, other


def check(last_source):
    packed = packing(last_source + 12)
    best = [(F(0), 0), (F(0), 0)]
    for s in range(20, last_source + 1, 2):
        for i, p in enumerate(examine(s, packed)):
            best[i] = max(best[i], (p, s))
    if last_source == 144:
        a = 1 - prod(1 - hazard(v, v - 2) for v in (150, 154, 158))
        d = F(3, 5)
        assert a + WEIGHT * d < best[0][0] and 2 * a / WEIGHT + d < best[1][0]
        assert best == [(F(1038081228704, 1039312456875), 30), (F(4568055, 4574836), 20)]
        assert all(p < F(999, 1000) for p, _ in best)
    return best


if __name__ == "__main__":
    print(check(int(argv[1]) if len(argv) > 1 else 144))
