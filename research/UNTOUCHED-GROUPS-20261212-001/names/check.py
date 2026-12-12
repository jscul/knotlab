"""Exact finite stress test of overlapping pending sets. No simulated probabilities."""
from fractions import Fraction
from itertools import combinations
from math import comb

FACTORS = {6: Fraction(9, 5), 4: Fraction(7, 4), 2: Fraction(9, 2)}
MINIMUM = {6: 8, 4: 6, 2: 4}


def cost(c, fours, last):
    # Explicitly score every incident pair. Do not use the counting formula here.
    requests = [4] * fours + ([last] if last else [])
    label = [i for i, s in enumerate(requests) for _ in range(s)]
    label.extend([None] * (c - len(label)))
    score, hits = 0, 0
    for x, y in combinations(label, 2):
        if x is None and y is None:
            continue
        hits += 1
        if x is not None and x == y and c >= MINIMUM[requests[x]]:
            score += FACTORS[requests[x]]
    return score, hits


if __name__ == "__main__":
    cases = 0
    tight = []
    for c in range(2, 66, 2):
        for d in (0, 2, 6):
            for a in range((c - d) // 4 + 1):
                if not a and not d:
                    continue
                paid, incident = cost(c, a, d)
                assert incident == comb(c, 2) - comb(c - d - 4*a, 2)
                assert paid <= incident, (c, a, d, paid, incident)
                if paid == incident:
                    tight.append((c, a, d))
                cases += 1
    ratio = (1 + 1/FACTORS[4] + 1/FACTORS[2]) / FACTORS[6]
    assert ratio == Fraction(565, 567) < 1
    print("menus", cases, "tight (size, fours, last)", tight, "path factor", ratio)
