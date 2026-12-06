"""Compute the registered uncertainty and decay summaries from completed receipts."""

from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction
import gzip
from hashlib import sha256
import json
from math import sqrt
from pathlib import Path
from statistics import median


PHASES = ("initial", "higher", "use", "passing")
GUIDES = ("defensive", "stratified")
DENOMINATORS = {
    "per_lower_enrollment_attempt": "simultaneous_per_lower_attempt",
    "conditional_on_lower_enrollment": "simultaneous_conditional_on_enrollment",
}
NORMAL_95 = 1.959963984540054


def encoded(value):
    return [value.numerator, value.denominator]


def nominal(center, error, low=0.0, high=1.0):
    return [min(high, max(low, center - NORMAL_95 * error)), min(high, max(low, center + NORMAL_95 * error))]


def mean_covariance(rows):
    """Return exact means and the estimated covariance of category means."""
    size = len(rows)
    cols = tuple(zip(*rows, strict=True))
    means = [sum(col) / size for col in cols]
    centered = [tuple(x - mean for x in col) for col, mean in zip(cols, means, strict=True)]
    covariance = [[sum(x * y for x, y in zip(left, right, strict=True)) / (size * (size - 1))
                   for right in centered] for left in centered]
    return means, covariance


def ranges(summaries):
    """Use the separate joint bounds on both absolute probabilities."""
    return [summaries[name]["bounded_interval"] for name in PHASES]


def relative(means, covariance, bounded):
    output = {}
    for index, (earlier, later) in enumerate(zip(PHASES, PHASES[1:])):
        name = f"{later}_given_{earlier}"
        previous, current = means[index:index + 2]
        lo0, hi0 = bounded[index]
        lo1, hi1 = bounded[index + 1]
        denominator_positive = lo0 > 0
        lower = lo1 / hi0 if hi0 else 0.0
        upper = min(1.0, hi1 / lo0) if denominator_positive else 1.0
        row = {"nested_event_bounds_from_joint_intervals": [lower, upper] if lower <= upper else None,
               "bounded_denominator_positive": denominator_positive}
        if previous:
            ratio = current / previous
            cross = covariance[index][index + 1]
            variance = (covariance[index + 1][index + 1] + ratio**2 * covariance[index][index] - 2 * ratio * cross) / previous**2
            error = sqrt(float(variance))
            row |= {"ratio_of_means": encoded(ratio), "decimal": float(ratio), "paired_family_covariance_of_means": encoded(cross),
                    "paired_family_delta_se": error, "nominal_interval": nominal(float(ratio), error, 0.0, float("inf"))}
        else:
            row |= {"ratio_of_means": None, "decimal": None, "paired_family_covariance_of_means": None,
                    "paired_family_delta_se": None, "nominal_interval": None}
        output[name] = row
    return output


def load(root):
    path = root / "summary.json"
    data = path.read_bytes()
    summary = json.loads(data)
    if len(summary["families"]) != 256:
        raise ValueError("The registered 256-family sample is incomplete")
    families = {guide: [] for guide in GUIDES}
    for record in summary["families"]:
        guide, index = record["bias"], record["family"]
        raw = (root / "families" / guide / f"root-{index}.json.gz").read_bytes()
        if sha256(raw).hexdigest() != record["sha256"]:
            raise ValueError("A family source differs from its issued aggregate receipt")
        row = json.loads(gzip.decompress(raw))
        if row["bias"] != guide or row["family"] != index or index != len(families[guide]):
            raise ValueError("An independent family was skipped or duplicated")
        families[guide].append(row)
    return summary, families, sha256(data).hexdigest()


def snapshot(summary, families, guide, denominator, simultaneous_key):
    rows = families[guide]
    is_conditional = denominator != "per_lower_enrollment_attempt"
    assessed = [row for row in rows if row["lower"]["status"] == "enrolled"] if is_conditional else rows
    primary = summary["arms"][guide][denominator]
    if len(assessed) < 2:
        return None
    measurements = [tuple(Fraction(*r["phases"][name]["first_hit_mass"]) for name in PHASES) for r in assessed]
    means, covariance = mean_covariance(measurements)
    simultaneous = summary["arms"][guide][simultaneous_key]
    phases = {}
    for index, name in enumerate(PHASES):
        estimate = primary[name]
        mean = means[index]
        if mean != Fraction(*estimate["mean"]):
            raise ValueError("The companion aggregate recovered a different first-hit mean")
        error = sqrt(float(covariance[index][index]))
        interval = nominal(float(mean), error)
        zero_upper = estimate["one_sided_all_zero_upper"]
        phases[name] = {"mean": encoded(mean), "decimal": float(mean), "root_family_se": error,
                        "positive_families": estimate["nonzero_families"],
                        "mass_effective_family_count": estimate["mass_effective_family_count"],
                        "nominal_interval": interval,
                        "agreement_interval": interval if zero_upper is None else [0.0, zero_upper],
                        "rigorous_zero_upper": zero_upper,
                        "bounded_interval": estimate["bounded_interval"],
                        "simultaneous_bounded_interval": simultaneous[name]["bounded_interval"]}
    return {"n": len(assessed), "absolute_probabilities": phases,
            "covariance_of_means": [[encoded(v) for v in row] for row in covariance],
            "relative_decay": relative(means, covariance, ranges(simultaneous))}


def compare(a, b):
    output = {}
    for name in PHASES:
        da, db = a["absolute_probabilities"][name], b["absolute_probabilities"][name]
        difference = Fraction(*da["mean"]) - Fraction(*db["mean"])
        error = sqrt(da["root_family_se"]**2 + db["root_family_se"]**2)
        difference_interval = nominal(float(difference), error, -1.0, 1.0)
        lo_a, hi_a = da["agreement_interval"]
        lo_b, hi_b = db["agreement_interval"]
        full_lo_a, full_hi_a = da["simultaneous_bounded_interval"]
        full_lo_b, full_hi_b = db["simultaneous_bounded_interval"]
        overlaps = max(lo_a, lo_b) <= min(hi_a, hi_b)
        difference_contains_zero = difference_interval[0] <= 0 <= difference_interval[1]
        output[name] = {"defensive_minus_stratified": encoded(difference), "decimal": float(difference),
                        "root_family_independent_se": error, "nominal_difference_interval": difference_interval,
                        "simultaneous_bounded_difference_interval": [full_lo_a - full_hi_b, full_hi_a - full_lo_b],
                        "marginal_intervals_overlap": overlaps, "nominal_difference_contains_zero": difference_contains_zero,
                        "withhold_combined_conclusion": not overlaps or not difference_contains_zero}
    return output


def runtime(rows):
    times = [row["seconds"] for row in rows]
    details = {}
    for p in PHASES:
        eligible = [row["phases"][p] for row in rows]
        stops = Counter()
        for row in eligible:
            stops.update(row["terminals"])
            stops.update(row.get("first_hit_terminal_reasons", {}))
        details[p] = {"starts": sum(r["starts"] for r in eligible),
                      "raw": sum(r["raw_offers"] for r in eligible),
                      "refused": sum(r.get("refused_offers", 0) for r in eligible),
                      "repeat": sum(r.get("repeats", 0) for r in eligible),
                      "accepted": sum(r["accepted_births"] for r in eligible),
                      "physical_first_hits": sum(r["first_hits"] for r in eligible),
                      "guidance_count": sum(r.get("guides", 0) for r in eligible),
                      "measured_later_menus": sum(r.get("later_measured_menus", 0) for r in eligible),
                      "tested_first_M_nominees": sum(r.get("initial_nominees", 0) for r in eligible),
                      "stop_dispositions": dict(stops)}
    return {"sum_family_seconds": sum(times), "median_family_seconds": median(times),
            "max_family_seconds": max(times), "max_worker_rss_kib": max(r["peak_rss_kib"] for r in rows),
            "phase_work": details}


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--root", type=Path, default=Path(__file__).resolve().parent)
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    summary, families, hash_value = load(args.root)
    result = {"aggregate_sha256": hash_value, "novelty_partition": "Independent adjudication uses the retained hit ledgers",
              "native_work_and_timing": {guide: runtime(families[guide]) for guide in GUIDES}, "by_denominator": {}}
    for denominator, interval_key in DENOMINATORS.items():
        rows = {guide: snapshot(summary, families, guide, denominator, interval_key) for guide in GUIDES}
        result["by_denominator"][denominator] = {"estimates": rows,
            "independent_guide_comparison": compare(*rows.values()) if all(rows.values()) else None}
    body = json.dumps(result, separators=(",", ":"), allow_nan=False)
    if args.write:
        with (args.root / "comparisons.json").open("x") as out:
            out.write(body + "\n")
    else:
        print(body)


if __name__ == "__main__":
    main()
