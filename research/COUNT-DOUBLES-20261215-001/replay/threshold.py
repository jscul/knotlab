"""Conditional whole-family charges for clean fourths and first doubles."""

import argparse
from fractions import Fraction
from functools import cache
import json
from math import prod
from pathlib import Path


@cache
def packed_numerator(size):
    groups, tail = divmod(size, 6)
    return 30 * groups + (tail * (tail - 1) if tail >= 3 else 0)


@cache
def packed_double(size):
    return Fraction(packed_numerator(size), size * (size - 1))


def clean_hazard(roster, live=3, separated=True):
    part = roster - 2 if separated else roster
    return Fraction(2 * live * (part - live), roster * (part - 1))


@cache
def clean_bounds(source, limit, gap, model):
    if model in ("prior", "sum", "packed_sum"):
        a = (Fraction(6 * gap, source) if model == "prior" else
             sum(Fraction(6, source + 4 + 4 * j) for j in range(gap)))
        return a, 2 * a
    separated = not model.startswith("lead_")
    hazards = [clean_hazard(source + 4 + 4 * j, separated=separated) for j in range(gap)]
    a = 1 - prod(1 - h for h in hazards)
    both = 2 * a
    if model.endswith("ready") and source + 4 < 2 * limit:
        roster = source + 4
        # Both ready nominees cannot be in different qualifying parts.
        max_part = roster - 2 if separated else roster
        simultaneous = Fraction(18, roster * (max_part - 1))
        no_first_ready = hazards[0] * prod(1 - h for h in hazards[1:])
        both -= min(simultaneous, no_first_ready)
    return a, both


@cache
def group_hit_probability(roster, turns, live):
    if live <= 2:
        return Fraction(1)
    if not turns:
        return Fraction()
    p = clean_hazard(roster, live)
    return (p * group_hit_probability(roster + 4, turns - 1, live - 1)
            + (1 - p) * group_hit_probability(roster + 4, turns - 1, live))


def sums_by_even_partition(values):
    best = [Fraction()] * len(values)
    for n in range(2, len(values), 2):
        best[n] = max(values[block] + best[n - block] for block in range(2, n + 1, 2))
    return best


@cache
def partition_prices(limit, ceiling, separated):
    values = [Fraction()] * (ceiling + 1)
    for n in range(limit, ceiling + 1, 2):
        values[n] = n * packed_double(n)
    best = sums_by_even_partition(values)
    return {n: ((max(values[b] + best[n - b] for b in range(2, n, 2)) if separated else best[n]) / n)
            for n in range(4, ceiling + 1, 2)}


def minimum_double_sizes(limit, gap, model):
    if model not in ("bridge", "bridge_ready", "lead_bridge", "lead_ready", "dynamic", "dynamic_ready", "pair_ready"):
        return [limit] * gap
    return [max(4, limit - 4 * (gap - 1 - j)) for j in range(gap)]


@cache
def dynamic_values(source, targets):
    start_size = source + 4
    next_by_part = [Fraction()] * (start_size + 4 * len(targets) + 1)
    for age in reversed(range(len(targets))):
        whole = start_size + 4 * age
        after_paid = sums_by_even_partition(next_by_part)
        current_by_part = [Fraction()] * (whole + 1)
        for size in range(2, whole + 1, 2):
            chance = Fraction(size, whole)
            double = packed_double(size) if size >= targets[age] else Fraction()
            current_by_part[size] = ((1 - chance) * next_by_part[size] +
                                     chance * (double + after_paid[size + 4]))
        next_by_part = current_by_part
    return next_by_part, sums_by_even_partition(next_by_part)


@cache
def dynamic_price(source, targets, clean_source=False):
    start_size = source + 4
    next_by_part, best = dynamic_values(source, targets)
    if clean_source:
        return next_by_part[2] + best[start_size - 2]
    return max(next_by_part[part] + best[start_size - part] for part in range(2, start_size, 2))


def ready_profile(limit, gap, end):
    clean_cases, exceptional_cases = [], []
    targets = tuple(minimum_double_sizes(limit, gap, "bridge_ready"))
    for source in range(limit, end + 1, 2):
        whole = source + 4
        values, best = dynamic_values(source, targets)
        pair_budget = dynamic_price(source, targets, clean_source=True)
        base_budget = dynamic_price(source, targets)
        later_miss = prod(1 - clean_hazard(source + 4 * j) for j in range(2, gap + 1))
        late_only = 1 - later_miss
        clean_cases.append((source, "no ready nominee", late_only, pair_budget))
        exceptional_cases.append((source, "no ready nominees", 2 * late_only, base_budget))

        def ordinary(size):
            return 1 - (1 - Fraction(6 * (size - 3), whole * (size - 1))) * later_miss

        def reserve(size, triples):
            deficit = packed_numerator(size) - 6 * triples - packed_numerator(size - 3 * triples)
            assert deficit >= 0
            return Fraction(deficit, whole * (size - 1))

        for size in range(limit, whole - 1, 2):
            a = ordinary(size)
            base = values[size] + best[whole - size]
            exceptional_cases.append((source, ("one ready", size), a + late_only, base - reserve(size, 1)))
            exceptional_cases.append((source, ("two ready together", size),
                                      2 * a - Fraction(18, whole * (size - 1)), base - reserve(size, 2)))
            clean_cases.append((source, ("one ready plus a pair", size), a,
                                values[size] + values[2] + best[whole - size - 2] - reserve(size, 1)))
            for other in range(size, whole - size + 1, 2):
                exceptional_cases.append((source, ("two ready apart", size, other), a + ordinary(other),
                                          values[size] + values[other] + best[whole - size - other]
                                          - reserve(size, 1) - reserve(other, 1)))
    tail = end + 2
    a, two = clean_bounds(tail, limit, gap, "bridge")
    d = sum(packed_double(x) for x in targets)
    clean_cases.append((tail, "tail", a, d))
    exceptional_cases.append((tail, "tail", two, d))
    return clean_cases, exceptional_cases


def ready_result(limit, gap, end):
    clean, exceptional = ready_profile(limit, gap, end)
    def by_value(row):
        return row[0], row[1]

    lower = max(((a / (1 - d), s, shape) for s, shape, a, d in exceptional), key=by_value)
    upper = min((((1 - a) / d, s, shape) for s, shape, a, d in clean if d), key=by_value)
    finite_upper = min((((1 - a) / d, s, shape) for s, shape, a, d in clean if d and shape != "tail"),
                       key=by_value)
    weight = (lower[0] + upper[0]) / 2
    ratios = {
        "clean": max(((a + weight * d, s, shape) for s, shape, a, d in clean), key=by_value),
        "exceptional": max(((a / weight + d, s, shape) for s, shape, a, d in exceptional), key=by_value),
    }
    rat_fourteen = {
        "clean": max(((a + Fraction(7, 5) * d, s, shape) for s, shape, a, d in clean), key=by_value),
        "exceptional": max(((a / Fraction(7, 5) + d, s, shape) for s, shape, a, d in exceptional), key=by_value),
    }
    rat_eleven_eighths = {
        "clean": max(((a + Fraction(11, 8) * d, s, shape) for s, shape, a, d in clean), key=by_value),
        "exceptional": max(((a / Fraction(11, 8) + d, s, shape) for s, shape, a, d in exceptional), key=by_value),
    }
    return {"lower": lower, "upper": upper, "finite_upper": finite_upper, "contraction": lower[0] < upper[0],
            "midpoint_weight": weight, "midpoint_ratios": ratios, "ratios_at_7/5": rat_fourteen,
            "ratios_at_11/8": rat_eleven_eighths}


def double_bound(source, limit, gap, model, ceiling, *, tail=False, clean_source=False):
    targets = minimum_double_sizes(limit, gap, model)
    if model in ("prior", "sum"):
        return Fraction(5 * gap, limit - 1)
    if tail or model in ("packed_sum", "first_hit"):
        # The original comparison used the cruder 5/(minimum-1) in its tail.
        f = (lambda c: Fraction(5, c - 1)) if model.startswith("lead_") else packed_double
        return sum(f(c) for c in targets)
    if model in ("dynamic", "dynamic_ready", "pair_ready"):
        return dynamic_price(source, tuple(targets), clean_source=clean_source and model == "pair_ready")
    separated = not model.startswith("lead_")
    return sum(partition_prices(c, ceiling, separated)[source + 4 + 4 * j] for j, c in enumerate(targets))


def profile(limit, gap, model, end):
    full = []
    for size in range(limit, end + 3, 2):
        clean, two = clean_bounds(size, limit, gap, model)
        doubles = double_bound(size, limit, gap, model, end + 4 * gap, tail=size > end)
        d_clean = (double_bound(size, limit, gap, model, end + 4 * gap, tail=size > end, clean_source=True)
                   if model == "pair_ready" else doubles)
        full.append((size, clean, two, d_clean, doubles))
    return full


def fixed_ratios(rows, weight):
    clean = max((one + weight * d1, s) for s, one, two, d1, d2 in rows)
    exceptional = max((two / weight + d2, s) for s, one, two, d1, d2 in rows)
    return max(clean[0], exceptional[0]) < 1, {"clean": clean, "exceptional": exceptional}


def weight_interval(rows):
    if any(double >= 1 for _, _, _, _, double in rows):
        return None
    lower, low_size = max((two / (1 - d2), s) for s, one, two, d1, d2 in rows)
    upper, high_size = min(((1 - one) / d1, s) for s, one, two, d1, d2 in rows if d1)
    midpoint = (lower + upper) / 2
    fits, ratios = fixed_ratios(rows, midpoint)
    assert fits == (lower < upper)
    return {"lower": lower, "lower_size": low_size, "upper": upper, "upper_size": high_size,
            "has_strict_interval": fits, "midpoint": midpoint, "midpoint_ratios": ratios}


def find(gap, model, end, weights, maximum):
    needed = {str(w): w for w in weights}
    results, preceding = {}, {}
    for limit in range(12, maximum + 1, 2):
        rows = profile(limit, gap, model, end)
        for key, weight in list(needed.items()):
            ok, record = fixed_ratios(rows, weight)
            if ok:
                results[key] = {"threshold": limit, **record, "preceding_rejection": preceding.get(key)}
                del needed[key]
            else:
                preceding[key] = {"threshold": limit, **record}
        if "optimal" not in results:
            interval = weight_interval(rows)
            if interval and interval["has_strict_interval"]:
                results["optimal"] = {"threshold": limit, **interval, "preceding_rejection": preceding.get("optimal")}
            else:
                preceding["optimal"] = {"threshold": limit, "interval": interval}
        if not needed and "optimal" in results:
            break
    for key in (*needed, "optimal"):
        if key not in results:
            results[key] = {"threshold": None, "last_checked": preceding.get(key)}
    return results


def run(pilot):
    end = 100 if pilot else 140
    gaps = (3,) if pilot else range(1, 7)
    models = (("lead_ready", "bridge_ready") if pilot else
              ("prior", "sum", "packed_sum", "first_hit", "partition", "bridge",
               "bridge_ready", "lead_bridge", "lead_ready", "dynamic", "dynamic_ready", "pair_ready"))
    weights = (Fraction(1), Fraction(13, 10), Fraction(3, 2))
    output = {gap: {model: find(gap, model, end, weights, 100)
                    for model in models if gap == 3 or model in ("prior", "partition", "bridge_ready")}
              for gap in gaps}
    credit = {r: group_hit_probability(44, 3, r) for r in (3, 4, 5)}
    assert credit[3] == clean_bounds(40, 40, 3, "partition")[0]
    assert credit[3] > credit[4] > credit[5]
    assert all(packed_double(s) >= packed_double(s + 2) for s in range(6, end, 2))
    explicit = {}
    for model in ("lead_bridge", "lead_ready", "bridge", "bridge_ready", "dynamic_ready", "pair_ready"):
        explicit_end = 70 if pilot and model in ("dynamic_ready", "pair_ready") else 140
        explicit[model] = {"30 with weight 13/10": fixed_ratios(profile(30, 3, model, explicit_end), Fraction(13, 10)),
                           "28 optimal interval": weight_interval(profile(28, 3, model, explicit_end))}
    for s in range(28, 70, 2):
        targets = tuple(minimum_double_sizes(28, 3, "dynamic_ready"))
        assert dynamic_price(s, targets) <= double_bound(s, 28, 3, "bridge_ready", 152)
    coupled = {k: ready_result(k, 3, 74 if pilot else 140) for k in ((28,) if pilot else (24, 26, 28, 30))}
    if not pilot:
        assert all(value[0] < Fraction(99, 100) for value in coupled[28]["ratios_at_11/8"].values())
        assert coupled[26]["lower"] == (Fraction(224939573, 156866262), 26, ("two ready together", 28))
        assert coupled[26]["finite_upper"] == (Fraction(158887520, 121605281), 26, ("one ready plus a pair", 28))
    return {"tail_from": end + 2, "family_gaps": output, "explicit_R3": explicit, "ready_coupled_R3": coupled,
            "ordinary_source_40_R3_credit_by_live_names": credit}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    evidence = run(args.pilot)
    rendered = json.dumps(evidence, indent=2, default=str) + "\n"
    if args.output:
        args.output.write_text(rendered)
    else:
        print(rendered, end="")


if __name__ == "__main__":
    main()
