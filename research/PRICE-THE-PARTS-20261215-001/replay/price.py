"""Exact family budgets with a useful first double on one of the first two services."""

import argparse
import json
from fractions import Fraction
from functools import cache
from math import prod
from pathlib import Path


@cache
def packing(size):
    """Largest number of ordered pairs from whole groups of four to six."""
    return max((0, *(g * (g - 1) + packing(size - g) for g in range(4, min(size, 6) + 1))))


def rate(size, floor):
    return Fraction(packing(size), size * (size - 1)) if size >= floor else Fraction(0)


def whole_partition(values, maximum):
    best = {0: Fraction(0)}
    for size in range(2, maximum + 1, 2):
        best[size] = max(values[p] + best[size - p] for p in range(2, size + 1, 2))
    return best


@cache
def value_by_part(source, limit):
    total = source + 4
    second_rates = {c: rate(c, limit - 4) for c in range(2, total + 3, 2)}
    second_raw = {c: c * d for c, d in second_rates.items()}
    daughters = whole_partition(second_raw, total + 2)
    turn2 = total + 4
    values = {c: Fraction(c, total) * (rate(c, limit - 8) +
                                      ((total - c) * second_rates[c] + daughters[c + 4]) / turn2)
              for c in range(2, total - 1, 2)}
    return values, whole_partition(values, total - 2)


def clean_hazard(total, acting):
    return Fraction(6 * (acting - 3), total * (acting - 1))


def tail_double(limit, tail):
    total = tail + 4
    floor1, floor2 = limit - 8, limit - 4
    second = {c: c * rate(c, floor2) for c in range(2, total + 3, 2)}
    daughters = whole_partition(second, total + 2)
    finite = []
    for c in range(2, total - 1, 2):
        d1, d2 = rate(c, floor1), rate(c, floor2)
        correction = max(Fraction(), (daughters[c + 4] - (c + 4) * d2) / (total + 4))
        finite.append(d1 + d2 + correction)
    tail = rate(total, floor1) + rate(floor2, floor2)
    return min(max(*finite, tail), rate(floor1, floor1) + rate(floor2, floor2))


def cases_at(source, limit, carry):
    total = source + 4
    third_hazard = clean_hazard(total + 8, total + 6)
    late_miss = (1 - clean_hazard(total + 4, total + 2)) * (1 - third_hazard)
    late_only = 1 - late_miss
    values, best = value_by_part(source, limit)

    def reserve(c, number):
        saved = packing(c) - packing(c - 3 * number)
        first = Fraction(saved, total * (c - 1))
        untouched = (1 - Fraction(c, total)) * Fraction(saved, (total + 4) * (c - 1))
        return first + untouched if carry else first

    def candidates(c, number):
        p1 = clean_hazard(total, c)
        first_shared = Fraction(18, total * (c - 1)) if number == 2 else 0
        credit = number * (p1 + (1 - p1) * late_only) - first_shared
        if not carry:
            return credit
        p2 = clean_hazard(total + 4, c)
        second_shared = Fraction(18, (total + 4) * (c - 1)) if number == 2 else 0
        exact_untouched = number * (p2 + (1 - p2) * third_hazard) - second_shared
        return credit - (1 - Fraction(c, total)) * (number * late_only - exact_untouched)

    clean = [(source, "no ready", late_only, values[2] + best[total - 2])]
    exceptional = [(source, "no ready", 2 * late_only,
                    max(values[c] + best[total - c] for c in range(2, total - 1, 2)))]
    for c in range(limit, total - 1, 2):
        single = candidates(c, 1)
        double = candidates(c, 2)
        one_reserve, two_reserve = reserve(c, 1), reserve(c, 2)
        without_c = best[total - c]
        clean.append((source, ("one ready, pair", c), single,
                      values[c] + values[2] + best[total - c - 2] - one_reserve))
        exceptional.append((source, ("one ready", c), single + late_only,
                            values[c] + without_c - one_reserve))
        exceptional.append((source, ("two ready together", c), double,
                            values[c] + without_c - two_reserve))
        for other in range(c, total - c + 1, 2):
            exceptional.append((source, ("two ready apart", c, other), single + candidates(other, 1),
                                values[c] + values[other] + best[total - c - other]
                                - one_reserve - reserve(other, 1)))
    return clean, exceptional


def summarize(cases):
    clean, exceptional = cases
    infeasible = [(s, role, a, d) for s, role, a, d in exceptional if d >= 1]
    if infeasible:
        return {"passes": False, "exceptional_double_at_least_one": max(infeasible, key=lambda row: row[3])}
    lower = max(((a / (1 - d), s, role) for s, role, a, d in exceptional), key=lambda row: row[0])
    upper = min((((1 - a) / d, s, role) for s, role, a, d in clean if d), key=lambda row: row[0])
    finite_upper = min((((1 - a) / d, s, role) for s, role, a, d in clean if d and role != "tail"),
                       key=lambda row: row[0])
    fixed = (Fraction(11, 8), Fraction(3, 2), Fraction(8, 5), Fraction(13, 8))
    if lower[0] < upper[0]:
        midpoint = (lower[0] + upper[0]) / 2
        fixed += (midpoint,)

    def at(y):
        maxima = (max(((a + y * d, s, role) for s, role, a, d in clean), key=lambda row: row[0]),
                  max(((a / y + d, s, role) for s, role, a, d in exceptional), key=lambda row: row[0]))
        return {"clean": maxima[0], "exceptional": maxima[1]}

    return {"passes": lower[0] < upper[0], "lower": lower, "upper": upper, "finite_upper": finite_upper,
            "ratios": {str(y): at(y) for y in fixed}}


def sweep(cutoffs, end, carry):
    result = {}
    tail = end + 2
    credit = 1 - prod(1 - clean_hazard(tail + 4 * j, tail + 4 * j - 2) for j in range(1, 4))
    for limit in cutoffs:
        clean, exceptional = [], []
        for source in range(limit, end + 1, 2):
            a, b = cases_at(source, limit, carry)
            clean.extend(a)
            exceptional.extend(b)
        double = tail_double(limit, tail)
        clean.append((tail, "tail", credit, double))
        exceptional.append((tail, "tail", 2 * credit, double))
        result[limit] = {"tail_credit": credit, "tail_doubles": double, **summarize((clean, exceptional))}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    end = 48 if args.pilot else 144
    cutoffs = (22, 24, 26) if args.pilot else range(12, 29, 2)
    result = {"finite_through": end, "first_observed_reservations": sweep(cutoffs, end, False),
              "reserve_also_on_second_when_untouched": sweep(cutoffs, end, True)}
    args.output.write_text(json.dumps(result, default=str, indent=2) + "\n")


if __name__ == "__main__":
    main()
