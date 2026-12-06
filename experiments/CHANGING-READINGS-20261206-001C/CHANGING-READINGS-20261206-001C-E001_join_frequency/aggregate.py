"""Summarize the assigned fixed-frame roots, preserving missing and possible mass."""

from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction
import gzip
from hashlib import sha256
import json
from pathlib import Path

from frame_audit import ARMS, require, weight
from intervals import weighted_interval
from job import ARTIFACT, KINDS, SETTINGS, git_bytes, write_once


ZERO = Fraction()


def understand(receipt, mode, caps, bound):
    require(receipt["mode"] == mode and (receipt["accepted_cap"], receipt["raw_cap"]) == caps
            and receipt["analytic_bound"] == bound, "A returned family belongs to a different scientific scope")
    term = lower = upper = censored_mass = unresolved_mass = ZERO
    for row in receipt["terminal_rows"]:
        w = weight(row["terminal_mass"])
        censored = row["terminal_accepted"] < caps[0] and row["terminal_raw"] < caps[1]
        hit = row["target_first_verified"] is not None
        unresolved = row["target_first_unresolved"] is not None
        possible = hit or censored or unresolved
        require((censored, hit, possible) == (row["earlier_observation_censor"], row["verified"], row["possible"]),
                "A terminal flag doesn't match its physical clock or scientific status")
        require(mode == "archive" or not censored, "An ordinary root ended before either horizon")
        term += w
        lower += w * hit
        upper += w * possible
        censored_mass += w * (censored and not hit)
        unresolved_mass += w * (unresolved and not hit and not censored)
    require((term, lower, upper) == tuple(weight(receipt[k]) for k in ("terminal_mass", "verified_mass", "possible_mass"))
            and upper - lower == censored_mass + unresolved_mass and 0 <= lower <= upper <= term <= bound
            and (bound != 1 or term == 1), "Terminal aggregation lost exact hit, unresolved, or early-stopped mass")
    return lower, upper, censored_mass, unresolved_mass


def arm_summary(directory, caps, mode, arm, count, authority):
    results, verified, possible, missing = [], [], [], []
    categories, activity = Counter(), Counter()
    bound = 16 if mode == "archive" and arm == "defensive" else 1
    witness_censor = unresolved_search = ZERO
    for family in range(count):
        path = directory / mode / f"{arm}-{family:03d}.json.gz"
        if not path.is_file():
            missing.append(family)
            verified.append(ZERO)
            possible.append(Fraction(bound))
            continue
        blob = path.read_bytes()
        row = json.loads(gzip.decompress(blob))
        require(row["case"] == f"{mode}-{arm}-{family:03d}"
                and {field: {x["seal"] for x in row["authority"][field]} for field in authority} == authority,
                "A family label or producer/observer authority disagrees with its declared frozen cell")
        lo, hi, censored, unresolved = understand(row, mode, caps, bound)
        witness_censor += censored
        unresolved_search += unresolved
        verified.append(lo)
        possible.append(hi)
        categories["nonzero_verified_families"] += lo > 0
        categories["nonzero_possible_families"] += hi > 0
        categories["fully_adjudicated_family_results"] += lo == hi
        for k, n in row["eligible_birth_counts"].items():
            activity[k] += n
        results.append({"case": row["case"], "sha256": sha256(blob).hexdigest(), "verified_mass": row["verified_mass"],
                        "possible_mass": row["possible_mass"], "lower_ref": row["lower"], "physical_ref": row["physical"]})
    return (verified, possible), {"mode": mode, "source_arm": arm, "planned": count, "completed": len(results), "missing_families": missing,
            "ascertained_counts": dict(categories), "observed_birth_work": dict(activity),
            "mean_censored_pre_horizon_without_verified_event": float(witness_censor / count),
            "mean_unresolved_comparison_without_censor_or_verified_event": float(unresolved_search / count),
            "cohort_interval": weighted_interval(verified, possible, bound), "families": results}


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("--design", required=True)
    p.add_argument("--code", required=True)
    p.add_argument("--output", type=Path, default=ARTIFACT)
    p.add_argument("--name", default="population.json.gz")
    p.add_argument("--report-incomplete", action="store_true")
    args = p.parse_args()
    from job import release
    design, code = release(args.design), release(args.code)
    plan = json.loads(git_bytes(design, SETTINGS))
    caps = (plan["accepted_cap"], plan["raw_cap"])
    directory = args.output.resolve()
    destination = (directory / args.name).resolve()
    require((directory == ARTIFACT or ARTIFACT in directory.parents) and destination.parent == directory,
            "Only write an aggregate inside the assigned family")
    authorities = {"design": {design}, "code": {code}, "observer": {release(plan["observer"]["seal"])}}
    cells, units = {}, {}
    for mode in KINDS:
        cells[mode] = {}
        for arm in ARMS:
            units[mode, arm], cells[mode][arm] = arm_summary(directory, caps, mode, arm, plan["families_per_source_arm"], authorities)
    require(args.report_incomplete or all(not row["missing_families"] for table in cells.values() for row in table.values()),
            "The complete evidence report still needs assigned roots or its explicitly incomplete form")
    plain = weighted_interval(*(left + right for left, right in zip(*(units["native", arm] for arm in ARMS), strict=True)))
    conservative = [
        weighted_interval(*units["archive", arm], bound=16 if arm == "defensive" else 1, alpha=.025)
        for arm in ARMS
    ]
    archive_point = [sum((weight(r["sample_identification"][i]) for r in conservative), ZERO) / 2 for i in range(2)]
    archive_interval = [sum(r["simultaneous_interval"][i] for r in conservative) / 2 for i in range(2)]
    out = {"design": design, "code": code, "clock": list(caps), "identified_population": "mean over 256 fixed enrolled PAIR lower rosters",
           "native": {"cohort_interval": plain, "source_groups": cells["native"]},
           "archive": {"sample_identification": [[v.numerator, v.denominator] for v in archive_point],
                       "simultaneous_interval": archive_interval, "source_groups": cells["archive"]}}
    checksum = write_once(destination, out)
    print(json.dumps({"path": str(destination), "sha256": checksum,
                      "native": plain, "archive": archive_interval}, indent=2))


if __name__ == "__main__":
    main()
