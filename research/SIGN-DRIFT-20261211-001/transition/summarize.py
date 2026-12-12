"""Read exact integer probability receipts and certify the reported differences."""

import argparse
from collections import Counter
from fractions import Fraction
from itertools import combinations
import json
from pathlib import Path


METRICS = (
    "distance",
    "untaught_feasibility",
    "counts_centered_distance",
    "counts_centered_feasibility",
    "feasibility_centered_distance",
    "feasibility_centered_feasibility",
)
LIMITS = (8, 1, 16, 2, 16, 2)
READINGS = ("endpoint", "net_since_start", "next_sign_attempt")
TARGET = tuple(i.bit_count() & 1 for i in range(8))
SHUFFLES = [tuple(int(i in word) for i in range(8)) for word in combinations(range(8), 4)]
assert len(SHUFFLES) == 70


def mass_error(unit, mass_present, attempts):
    # Quantized rows sum to one. The observed deficit is the initial loss
    # plus all nonnegative per-destination floor losses along this path.
    return Fraction(unit - mass_present + attempts * 56, unit)


def interval_sign(value, radius):
    if value > radius:
        return "+"
    if value < -radius:
        return "-"
    return "0" if value == 0 and radius == 0 else "unresolved"


def estimates(items, bound):
    return {
        "values": list(map(float, items)),
        "absolute_error": list(map(float, bound)),
        "sign": [interval_sign(x, b) for x, b in zip(items, bound, strict=True)],
    }


def weighted_read(case_data, quantity, word, differences):
    error = [y ^ correct for y, correct in zip(word, TARGET, strict=True)]
    if differences == (0,):
        frequencies = Counter((0, e, 0) for e in error)
    else:
        frequencies = Counter((d, error[x], error[x ^ d]) for d in differences for x in range(8))
    total = sum(frequencies.values())
    width = len(next(iter(case_data.values()))[quantity])
    columns = [sum(weight * case_data[key][quantity][i] for key, weight in frequencies.items()) / total
               for i in range(width)]
    return columns


def report(data):
    meta = data[0]
    unit, score_unit = int(meta["mass_unit"]), meta["score_unit"]
    initial_error = unit - sum(map(int, meta["initial_grade_mass"]))
    assert 0 <= initial_error < 64 * 16 * 256
    initial_codes = {}
    for row in data[1:]:
        if row.get("length") == 0:
            key = tuple(row[name] for name in ("mode", "difference", "e1", "e2"))
            initial_codes[key] = list(map(int, row["endpoint"]))

    by_stage = {}
    by_individual_stage = {}
    raw_cases = []
    filter_control = []
    rest_support = []
    for row in data[1:]:
        if "rest_support_difference" in row:
            rest_support.append(row)
            continue
        if "filter_strength" in row:
            values = [Fraction(int(v), score_unit * row["weight"]) for v in row["totals"]]
            filter_control.append({"filter": row["filter"],
                                   "strength": row["filter_strength"], "normalizer": row["weight"],
                                   "means": {k: str(v) for k, v in zip(METRICS, values, strict=True)}})
            assert all(v == 0 for v in values[2:])
            continue
        mode, h, diff, e1, e2 = (row[k] for k in ("mode", "length", "difference", "e1", "e2"))
        raw_start = initial_codes[mode, diff, e1, e2]
        end, next_score = (list(map(int, row[k])) for k in ("endpoint", "next"))
        assert all(v == 0 for v in raw_start)
        denom = unit * score_unit
        metrics = {
            "endpoint": [Fraction(v, denom) for v in end],
            "net_since_start": [Fraction(v - initial, denom) for v, initial in zip(end, raw_start, strict=True)],
            "next_sign_attempt": [Fraction(v - before, denom) for v, before in zip(next_score, end, strict=True)],
        }
        elapsed = h * (2 if diff else 1)
        end_mass = sum(map(int, row["grade_mass"]))
        next_mass = int(row["probe_mass"])
        assert 0 <= next_mass <= end_mass <= unit - initial_error
        err_here = mass_error(unit, end_mass, elapsed)
        err_start = Fraction(initial_error, unit)
        err_next = mass_error(unit, next_mass, elapsed + 1)
        bounds = {
            "endpoint": [err_here * m for m in LIMITS],
            "net_since_start": [(err_here + err_start) * m if elapsed else 0 for m in LIMITS],
            "next_sign_attempt": [(err_here + err_next) * m for m in LIMITS],
        }
        record = {"mode": mode, "length": h, "difference": diff, "e1": e1, "e2": e2,
                  "readings": {m: estimates(metrics[m], bounds[m]) for m in READINGS},
                  "probability_by_W_over_two": [int(v) / unit for v in row["grade_mass"]],
                  "probability_of_nonzero_centered_score": [int(v) / unit for v in row["variation_mass"]],
                  "integer_moments": {"endpoint": row["endpoint"], "next": row["next"],
                                      "endpoint_mass": str(end_mass), "next_mass": str(next_mass)}}
        if "individual_endpoint" in row:
            plus, post = (list(map(int, row[k])) for k in ("individual_endpoint", "individual_next"))
            exact = [Fraction(v, 8 * unit) for v in plus]
            drift = [Fraction(v - b, 8 * unit) for v, b in zip(post, plus, strict=True)]
            record["individual_counting_laws"] = {
                "endpoint": estimates(exact, [8 * err_here] * len(exact)),
                "next_sign_attempt": estimates(drift, [8 * (err_here + err_next)] * len(drift)),
            }
            family = by_individual_stage.setdefault((mode, h, bool(diff)), {})
            family[diff, e1, e2] = ({"endpoint": exact, "next_sign_attempt": drift},
                                   {"endpoint": 8 * err_here, "next_sign_attempt": 8 * (err_here + err_next)})
        raw_cases.append(record)
        specific = by_stage.setdefault((mode, h, bool(diff)), {})
        specific[diff, e1, e2] = metrics, bounds

    wrong_counts = Counter(sum(a != b for a, b in zip(pattern, TARGET, strict=True)) for pattern in SHUFFLES)
    assert wrong_counts == {0: 1, 2: 16, 4: 36, 6: 16, 8: 1}
    contrasts = []
    exact_contrasts = {}
    for (mode, h, twice), rows in sorted(by_stage.items()):
        cases = {k: v for k, (v, _) in rows.items()}
        bounds = {r: [max(b[r][i] for _, b in rows.values()) for i in range(6)] for r in READINGS}
        differences = tuple(sorted({key[0] for key in rows}))
        output = {"mode": mode, "length": h, "clamps": 2 if twice else 1,
                  "input_differences": differences, "statistics": {}}
        for reading in READINGS:
            target = weighted_read(cases, reading, TARGET, differences)
            positive = [weighted_read(cases, reading, pattern, differences) for pattern in SHUFFLES]
            average = [sum(row[i] for row in positive) / 70 for i in range(6)]
            delta = [a - b for a, b in zip(target, average, strict=True)]
            radius = [2 * b for b in bounds[reading]]
            exact_contrasts[mode, h, twice, reading] = delta, radius
            if not twice:
                for pattern, actual in zip(SHUFFLES, positive, strict=True):
                    wrong = sum(a != b for a, b in zip(pattern, TARGET, strict=True))
                    assert actual == [((8 - wrong) * cases[0, 0, 0][reading][i]
                                       + wrong * cases[0, 1, 0][reading][i]) / 8 for i in range(6)]
            output["statistics"][reading] = {
                "target": estimates(target, bounds[reading]),
                "balanced_shuffle_average": estimates(average, bounds[reading]),
                "target_minus_shuffle": estimates(delta, radius),
                "shuffle_range": [[float(min(row[i] for row in positive)),
                                   float(max(row[i] for row in positive))] for i in range(6)],
            }
        individual = by_individual_stage[mode, h, twice]
        output["individual"] = {}
        per_case = {k: v for k, (v, _) in individual.items()}
        for reading in ("endpoint", "next_sign_attempt"):
            w = max(err[reading] for _, err in individual.values())
            target = weighted_read(per_case, reading, TARGET, differences)
            shuffle = [weighted_read(per_case, reading, pattern, differences) for pattern in SHUFFLES]
            mean = [sum(row[i] for row in shuffle) / 70 for i in range(16)]
            delta = [a - b for a, b in zip(target, mean, strict=True)]
            output["individual"][reading] = estimates(delta, [2 * w] * len(delta))
        contrasts.append(output)

    growth = []
    for mode in ("C", "stay"):
        for clamps in (1, 2):
            selected = [row for row in contrasts if row["mode"] == mode and row["clamps"] == clamps
                        and row["length"] in (5, 50, 200)]
            if len(selected) != 3:
                continue
            for quantity in READINGS:
                series = [exact_contrasts[mode, row["length"], clamps == 2, quantity]
                          for row in selected]
                growing = []
                for i in range(6):
                    low = [values[i] - radius[i] for values, radius in series]
                    high = [values[i] + radius[i] for values, radius in series]
                    if 0 < low[0] and high[0] < low[1] and high[1] < low[2]:
                        growing.append(METRICS[i])
                growth.append({"mode": mode, "clamps": clamps, "observable": quantity,
                               "strict_positive_growth": growing})

    return {"integer_scales_and_census": meta, "metrics": METRICS,
            "initial_mass_rounding_error_units": initial_error,
            "balanced_shuffles_by_wrong_count": dict(sorted(wrong_counts.items())),
            "filter_without_sign_updates": filter_control,
            "state_only_centering_support_certificate": rest_support,
            "cases": raw_cases, "contrasts": contrasts, "growth": growth}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("receipt", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = report([json.loads(line) for line in args.receipt.read_text().splitlines()])
    args.output.write_text(json.dumps(result, separators=(",", ":")) + "\n")
    print(json.dumps({"cases": len(result["cases"]), "growth": result["growth"]}))


if __name__ == "__main__":
    main()
