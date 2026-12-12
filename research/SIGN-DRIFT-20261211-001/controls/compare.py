#!/usr/bin/env python3
"""Compare physical checkpoints with the independently implemented transition CLI."""

import argparse
from collections import Counter
from fractions import Fraction
import json
from math import factorial
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory


def invoke(binary, args):
    result = run([str(binary), *args], check=True, text=True, capture_output=True)
    return [json.loads(line) for line in result.stdout.splitlines() if line]


MINUS_ONE = sum(Fraction((-1)**k, factorial(k)) for k in range(40))
Z = (MINUS_ONE, MINUS_ONE + Fraction(1, factorial(40)))


def unit_weight(unit, denominator, exponent):
    lo, hi = (p**exponent * unit / denominator for p in Z)
    assert lo.numerator // lo.denominator == hi.numerator // hi.denominator
    return lo.numerator // lo.denominator


def physical_fixed_point_row(row, unit, mode):
    used = Counter()
    branches = [("state", 2)] if mode != "sign" else []
    if mode != "stays":
        branches.append(("sign", 1 if mode == "sign" else 2))
    for name, factor in branches:
        for offer in row[name]:
            exponent = offer["accept_z_exponent"]
            if exponent is not None:
                used[offer["proposed_q"]] += unit_weight(unit, factor * len(row[name]), exponent)
    if (left := unit - sum(used.values())) != 0:
        used[row["q"]] += left
    return dict(used)


def row_audit(binary, own, unit, score_unit):
    details = []
    for row in own["literal_row_examples"]:
        theirs, = invoke(binary, ["--row", str(row["q"])])
        assert theirs["half_grade"] * 2 == row["grade"]
        assert theirs["eligible_mask"] == row["eligible_sign_mask"]
        assert abs(Fraction(int(theirs["initial_mass"]), unit) - Fraction(row["initial_mass"])) < Fraction(1, 10**14)
        assert theirs["marks_correct"] == row["completion_counts_correct_clamp"]
        for clamp, key in ((0, "metric_correct"), (1, "metric_incorrect")):
            assert tuple(Fraction(int(x), score_unit) for x in theirs[key]) == tuple(map(Fraction, row["raw_metrics_by_clamp"][str(clamp)]))
        for mode in ("ordinary", "stays", "sign"):
            weights = Counter()
            for q, value in theirs[mode]:
                weights[q] += int(value)
            assert dict(weights) == physical_fixed_point_row(row, unit, mode), (row["q"], mode, weights)
        details.append({"q": row["q"], "modes": ["ordinary", "stays", "sign"]})
    return details


def difference(a, b):
    return max(abs(Fraction(x) - Fraction(y)) for x, y in zip(a, b))


def population_audit(own, reference, unit, score_unit):
    lookup = {(x["mode"], x["length"], x["difference"], x["e1"], x["e2"]): x for x in reference if "mode" in x}
    discrepancies = []

    def compare(theirs, expected, baseline=None):
        endpoint = tuple(Fraction(int(x), unit * score_unit) for x in theirs["endpoint"])
        probe = tuple(Fraction(int(x) - int(y), unit * score_unit) for x, y in zip(theirs["next"], theirs["endpoint"]))
        above = Fraction(sum(int(x) for x in theirs["grade_mass"][3:]), unit)
        errors = {"endpoint": difference(endpoint, expected["endpoint"]),
                  "next_sign": difference(probe, expected["next_sign_attempt"]),
                  "above_envelope": abs(above - Fraction(expected["above_envelope"]))}
        if baseline is not None:
            net = tuple(x - Fraction(int(b), unit * score_unit) for x, b in zip(endpoint, baseline))
            errors["net_since_start"] = difference(net, expected["net_since_start"])
        largest = max(errors.values())
        assert largest <= Fraction(1, 10**11), (theirs, expected, errors)
        discrepancies.append(largest)

    for name, mode in (("ordinary", "C"), ("sign_stays", "stay")):
        for horizon, expected in own["one_example"][name].items():
            baseline = lookup[mode, 0, 0, 0, 0]["endpoint"]
            compare(lookup[mode, int(horizon), 0, 0, 0], expected, baseline=baseline)
        for target, e2 in (("0011", 0), ("0010", 1)):
            pair = own["two_examples"][name + "_0000_" + target]["after_one_attempt_each"]
            compare(lookup[mode, 1, 1, 0, e2], pair)
    return {"checkpoints": len(discrepancies), "largest_absolute_gap": float(max(discrepancies))}


def compare_all(binary, own):
    reference = invoke(binary, ["--pilot"])
    unit = int(reference[0]["mass_unit"])
    scale = reference[0]["score_unit"]
    physical_grades = own["uniform_start"]["literal_grade_masses_after_forcing"]
    for i, raw in enumerate(reference[0]["initial_grade_mass"]):
        assert abs(Fraction(int(raw), unit) - Fraction(physical_grades.get(str(2 * i), 0))) < Fraction(1, 10**14)
    assert len(reference[0]["target_classes"]) * 16 == own["canonical_goal_sets"][0]
    for label, index in (("0000_length_1", 0), ("0011_length_2", 1)):
        assert own["centering_variation_full_census"][label]["nonzero_residuals_by_metric"] == reference[0]["centering_variation"][index]
    filters = {(row["filter"], row["filter_strength"]): row for row in reference if "filter_strength" in row}
    for label, outcomes in own["filter_only"].items():
        for expected in outcomes:
            theirs = filters[label, expected["strength"]]
            assert Fraction(expected["normalization"]) == Fraction(theirs["weight"], 512)
            assert tuple(map(Fraction, expected["expectation"])) == tuple(
                Fraction(int(x), scale * theirs["weight"]) for x in theirs["totals"])
    start, = [row for row in reference if row.get("mode") == "C" and row["length"] == row["difference"] == row["e1"] == 0]
    later, = [row for row in reference if row.get("mode") == "C" and row["length"] == 5 and row["difference"] == row["e1"] == 0]
    for control in own["individual_target_checks"]:
        i = reference[0]["target_classes"].index(control["positive_class"])
        endpoint = Fraction(int(start["individual_endpoint"][i]), 8 * unit)
        drift = Fraction(int(start["individual_next"][i]), 8 * unit) - endpoint
        expected = sum(Fraction(coef) * Z[0]**k for k, coef in enumerate(control["next_sign_polynomial"]))
        assert abs(endpoint - Fraction(control["endpoint"])) < Fraction(1, 10**11)
        assert abs(drift - expected) < Fraction(1, 10**11)
        endpoint = Fraction(int(later["individual_endpoint"][i]), 8 * unit)
        drift = Fraction(int(later["individual_next"][i]), 8 * unit) - endpoint
        assert abs(endpoint - sum(map(Fraction, control["ordinary_five_attempts_endpoint_by_input"])) / 8) < Fraction(1, 10**11)
        assert abs(drift - sum(map(Fraction, control["ordinary_five_attempts_next_sign_by_input"])) / 8) < Fraction(1, 10**11)
    summary = {"exact_row_audit": row_audit(binary, own, unit, scale),
               "population_comparison": population_audit(own, reference, unit, scale),
               "matched_filter_strengths": len(filters), "matched_centering_variation_censuses": 2,
               "matched_individual_target_classes": len(own["individual_target_checks"])}
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path, nargs="?", help="use an existing binary instead of rebuilding in a temporary directory")
    parser.add_argument("--physical", type=Path, default=Path(__file__).with_name("results.json"))
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    own = json.loads(args.physical.read_text())
    if args.binary:
        summary = compare_all(args.binary.resolve(), own)
    else:
        source = Path(__file__).resolve().parents[1] / "transition" / "check.cpp"
        with TemporaryDirectory(prefix="sign-drift-comparison-") as temporary:
            binary = Path(temporary) / "transition"
            run(["c++", "-O3", "-std=c++20", str(source), "-o", str(binary)], check=True)
            summary = compare_all(binary, own)
    if args.output:
        args.output.write_text(json.dumps(summary, indent=2) + "\n")
    else:
        print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
