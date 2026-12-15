"""Independent fixed-gap check from the useful-double count. No replay imports."""

from fractions import Fraction as F
from math import lcm, prod
from sys import argv


WEIGHT = F(11, 8)


def packing(n):
    result = [0] * (n + 1)
    for mass in range(1, n + 1):
        result[mass] = max(
            [result[mass - 1]]
            + [result[mass - group] + group * (group - 1) for group in (4, 5, 6) if group <= mass]
        )
    return result


def partitions(values):
    best = values[:]
    for n in range(4, len(best), 2):
        best[n] = max([values[n]] + [best[i] + best[n - i] for i in range(2, n // 2 + 1, 2)])
    return best


def hazard(v, c):
    return F(6 * (c - 3), v * (c - 1))


def examine(s, packed, reserve_twice):
    v = s + 4
    last = [F(0)] * (v + 9)
    for c in range(18, len(last), 2):
        last[c] = F(packed[c], (v + 4) * (c - 1))
    best_last = partitions(last)
    late_no_hit = prod(1 - hazard(m, m - 2) for m in (v + 4, v + 8))
    third_no_hit = 1 - hazard(v + 8, v + 6)
    choices = []
    for c in range(2, v, 2):
        touched, idle = F(c, v), 1 - F(c, v)
        c_fee = F(packed[c], v * (c - 1)) if c >= 14 else 0
        base = WEIGHT * (c_fee + idle * last[c] + touched * best_last[c + 4])
        for a in range(3 if c >= 22 else 1):
            price = base
            if a:
                saved = packed[c] - packed[c - 3 * a]
                price -= WEIGHT * F(saved, v * (c - 1))
                price += a * late_no_hit * hazard(v, c)
                if a == 2:
                    price -= F(18, v * (c - 1))
                if reserve_twice:
                    price -= idle * WEIGHT * F(saved, (v + 4) * (c - 1))
                    loss = a * (hazard(v + 4, v + 2) - hazard(v + 4, c)) * third_no_hit
                    if a == 2:
                        loss += F(18, (v + 4) * (c - 1))
                    price -= idle * loss
            choices.append((c, a, price))
    # Optimization by sum of part prices and number of ready triples in a complete partition.
    scale = lcm(*(p.denominator for _, _, p in choices))
    best = [[None] * 3 for _ in range(v + 1)]
    best[0][0] = 0
    for size, ready, price in choices:
        charge = int(price * scale)
        for total in range(size, v + 1, 2):
            for a in range(ready, 3):
                old = best[total - size][a - ready]
                if old is not None and (best[total][a] is None or old + charge > best[total][a]):
                    best[total][a] = old + charge
    clean = 1 - late_no_hit + choices[0][2] + F(max(x for x in best[v - 2][:2] if x is not None), scale)
    exceptional = (2 * (1 - late_no_hit) + F(max(x for x in best[v] if x is not None), scale)) / WEIGHT
    return clean, exceptional


def check(last_source, carry):
    packed = packing(last_source + 16)
    maxima = [(F(0), 0), (F(0), 0)]
    for s in range(22, last_source + 1, 2):
        for i, price in enumerate(examine(s, packed, carry)):
            maxima[i] = max(maxima[i], (price, s))
    if last_source == 144:
        a = 1 - prod(1 - hazard(v, v - 2) for v in (150, 154, 158))
        d = sum(F(packed[c], c * (c - 1)) for c in (14, 18))
        maxima = [max(old, (val, 146)) for old, val in zip(maxima, (a + WEIGHT * d, 2 * a / WEIGHT + d))]
        assert maxima[0] == (F(84837733, 87209031), 34)
        assert maxima[1] == ((F(75920188, 77998635) if carry else F(45788195, 46799181)), 22)
        assert all(val < F(99, 100) for val, _ in maxima)
    return maxima


if __name__ == "__main__":
    last_source = int(argv[1]) if len(argv) > 1 else 144
    for carry in (False, True):
        print(carry, check(last_source, carry))
