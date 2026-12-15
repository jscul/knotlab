"""Independent gap-three upper check with an integer partition budget for ready triples."""

from fractions import Fraction as Q
from math import lcm, prod
from sys import argv


THRESHOLD = 28
MIN_SIZE = (20, 24, 28)


def packing(last):
    counts = [0] * (last + 1)
    for n in range(1, last + 1):
        choices = [counts[n - 1]]
        choices.extend(counts[n - r] + r * (r - 1) for r in range(3, min(6, n) + 1))
        counts[n] = max(choices)
    return counts


def partition_max(scores):
    best = scores[:]
    for n in range(4, len(scores), 2):
        best[n] = max([best[n]] + [best[i] + best[n - i] for i in range(2, n // 2 + 1, 2)])
    return best


def future_doubles(start, packed):
    by_part = [Q(0)] * (start + 17)
    for age in (3, 2, 1):
        whole = start + 4 * age
        best_split = partition_max(by_part)
        new = [Q(0)] * (whole + 1)
        for c in range(2, whole + 1, 2):
            fee = Q(packed[c], c - 1) if c >= MIN_SIZE[age - 1] else Q(0)
            new[c] = ((whole - c) * by_part[c] + c * best_split[c + 4] + fee) / whole
        by_part = new
    return by_part


def simpler_hazard(whole):
    return Q(6 * (whole - 5), whole * (whole - 3))


def initial_max(start, packed, weight):
    whole = start + 4
    late_no_hit = prod(1 - simpler_hazard(start + 4 * age) for age in (2, 3))
    conditional = future_doubles(start, packed)
    choices = []
    # All reached sources have already split. A block of size `whole` is impossible.
    for size in range(2, whole, 2):
        for ready in range(3 if size >= THRESHOLD else 1):
            d = weight * conditional[size]
            if ready:
                fixed = 6 * ready + packed[size - 3 * ready]
                d -= weight * Q(packed[size] - fixed, whole * (size - 1))
                d += ready * late_no_hit * Q(6 * (size - 3), whole * (size - 1))
            if ready == 2:
                d -= Q(18, whole * (size - 1))
            choices.append((size, ready, d))
    scale = lcm(*(d.denominator for _, _, d in choices))
    # Unbounded integer knapsack counts each initial physical part with its ready triples.
    best = [[None] * 3 for _ in range(whole + 1)]
    best[0][0] = 0
    for size, ready, value in choices:
        cost = int(scale * value)
        for mass in range(size, whole + 1, 2):
            for count in range(ready, 3):
                old = best[mass - size][count - ready]
                if old is None:
                    continue
                proposal = old + cost
                if best[mass][count] is None or proposal > best[mass][count]:
                    best[mass][count] = proposal
    clean = 1 - late_no_hit + weight * conditional[2]
    clean += Q(max(x for x in best[whole - 2][:2] if x is not None), scale)
    exceptional = 2 * (1 - late_no_hit)
    exceptional += Q(max(x for x in best[whole] if x is not None), scale)
    return clean, exceptional / weight


def check(last, weight):
    packed = packing(last + 16)
    maxima = [(Q(0), 0), (Q(0), 0)]
    for start in range(THRESHOLD, last + 1, 2):
        for i, ratio in enumerate(initial_max(start, packed, weight)):
            maxima[i] = max(maxima[i], (ratio, start))
    if last < 140:
        return maxima
    start = last + 2
    a = 1 - prod(1 - simpler_hazard(start + 4 * age) for age in (1, 2, 3))
    d = sum(Q(packed[c], c * (c - 1)) for c in MIN_SIZE)
    tail = (a + weight * d, 2 * a / weight + d)
    maxima = [max(old, (bound, start)) for old, bound in zip(maxima, tail)]
    if weight == Q(11, 8):
        assert maxima == [(Q(28168672306045, 28788777742032), 142), (Q(2305925, 2336994), 28)]
        assert all(ratio < Q(99, 100) for ratio, _ in maxima)
    if weight == Q(7, 5):
        assert maxima == [(Q(3577657277815, 3598597217754), 142), (Q(228923, 234432), 28)]
        assert all(ratio < Q(199, 200) for ratio, _ in maxima)
    return maxima


if __name__ == "__main__":
    last = int(argv[1]) if len(argv) > 1 else 140
    for weight in (Q(11, 8), Q(7, 5)):
        print(weight, check(last, weight))
