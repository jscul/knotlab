"""Audit existing proposal support and unrelated stops without reading the new event."""

from argparse import ArgumentParser
from collections import Counter
from dataclasses import dataclass, replace
from fractions import Fraction
import gzip
from hashlib import sha256
from itertools import combinations
import json
from math import expm1, log
from pathlib import Path
from subprocess import check_output
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
FORMER = "WEIGHTED-PASSING-20261205-001A"
SOURCES = f"artifacts/{FORMER}/{FORMER}-E001_sampling/families"
SEAL = "0f709a270c4041c04c4294622c688d5f18342c05"
ARMS = ("defensive", "stratified")
HORIZONS = tuple((b, 512) for b in (8, 16, 24, 32, 47, 64, 80, 96))
ZERO = Fraction()


def require(check, problem):
    if not check:
        raise ValueError(problem)


def digest(data):
    return sha256(json.dumps(data, separators=(",", ":")).encode()).hexdigest()


def weight(value):
    return Fraction(*value)


def ratio(value):
    return [value.numerator, value.denominator]


@dataclass(frozen=True)
class Cursor:
    age: int = 0
    raw: int = 0
    physical_width: int = 27
    mass: Fraction = Fraction(1)
    earlier_upper_pairs: frozenset = frozenset()


def retain(rows, ready, results, row):
    """Move only the existing weighted ancestry and raw/accepted positions."""
    kind = row["kind"]
    if kind == "resample":
        old = {parent["path"]: weight(parent["mass"]) for parent in row["parent_masses"]}
        mass = sum(old.values(), ZERO)
        require(mass == weight(row["ready_mass"]) and len(old) == row["ready_count"],
                "An obsolete resampling receipt changed its ready mass")
        for path, w in old.items():
            require(path in ready and ready[path].mass == w, "An earlier eligible parent is missing or misweighted")
        for child in row["children"]:
            parent, path = ready[child["parent"]], child["child"]
            require(path not in rows and weight(child["mass"]) == mass / len(row["children"]),
                    "A descendant has ambiguous ancestry or wrong class mass")
            rows[path] = replace(parent, mass=weight(child["mass"]))
        for path in old:
            ready.pop(path)
        return
    here = row["path"]
    if kind == "stratify":
        old = rows.pop(here)
        require(row["birth"] == old.age and row["raw_before"] == old.raw and weight(row["mass"]) == old.mass
                and sum((weight(c["fraction"]) for c in row["children"]), ZERO) == 1,
                "An obsolete split changed the real prefix or total stratum mass")
        for child in row["children"]:
            rows[child["path"]] = replace(old, mass=old.mass * weight(child["fraction"]))
    elif kind == "first_hit":
        old = rows.pop(here)
        require(old.age == row["mark"]["birth"] and old.raw == row["raw_clock"] and old.mass == weight(row["mass"]),
                "An obsolete first mark disagrees with the real chronology")
        if row["ready_for_next"]:
            ready[here] = old
        else:
            results.append((row["phase"], "old_hit/" + row["terminal_reason"], old))
    elif kind == "stop":
        old = rows.pop(here)
        require((old.age, old.raw, old.mass) == (row["birth"], row["raw_clock"], weight(row["mass"])),
                "An obsolete stop changes its real chronology or mass")
        results.append((row["phase"], row["reason"], old))


def audit(family, path, checksum):
    if family["real_start"] is None:
        require(not family["ledger"], "A lower-exhausted attempt issued unexpected raw offers")
        return {"arm": family["bias"], "family": family["family"], "file": path, "sha256": checksum, "selected": False}
    widths = Counter()
    observed = Counter()
    rows, ready, results = {"root": Cursor()}, {}, []
    for entry in family["ledger"]:
        if entry["kind"] != "raw":
            retain(rows, ready, results, entry)
            continue
        name = entry["path"]
        old = rows[name]
        draw, birth, _, third, law, disposition, _ = entry["raw"]
        require(draw == old.raw + 1 and birth == old.age + 1 and 0 <= third <= old.physical_width
                and old.mass * weight(entry["multiplier"]) == weight(entry["mass"]),
                "Raw chronology or importance correction changes within an archived path")
        accepted = disposition == "accepted"
        new_width = old.physical_width + (accepted and third == old.physical_width)
        if accepted:
            widths[(birth, new_width)] += 1
            # These are purely arity-based workload counters, with no new event labels.
            if birth <= 96 and draw <= 512:
                observed[birth, "accepted"] += 1
                earlier = tuple(v for v in law if 27 <= v < old.physical_width)
                if len(earlier) >= 2:
                    observed[birth, "two_earlier_upper_operands"] += 1
                    if third < old.physical_width:
                        observed[birth, "two_earlier_upper_operands_all_old"] += 1
                        if any(p not in old.earlier_upper_pairs for p in combinations(earlier, 2)):
                            observed[birth, "earlier_upper_pair_never_written_together"] += 1
        paired = old.earlier_upper_pairs.union(combinations((v for v in law if v >= 27), 2)) if accepted else old.earlier_upper_pairs
        rows[name] = Cursor(old.age + accepted, draw, new_width, weight(entry["mass"]), paired)
    require(not rows and not ready and results, "The released archive is missing a terminal or branching row")
    total = sum((c.mass for _, _, c in results), ZERO)
    bound = 16 if family["bias"] == "defensive" else 1
    require(ZERO < total <= bound and (bound != 1 or total == 1), "Old terminal aggregation changes family support")
    return {"arm": family["bias"], "family": family["family"], "file": path, "sha256": checksum, "selected": True,
            "lower_seed": family["lower"]["selected_seed"], "lower_sha256": digest(family["real_start"]),
            "lower_size": len(family["real_start"]),
            "lower_raw_labels": family["assignment"]["lower_seeds"], "old_upper_label": family["assignment"]["upper_seed"],
            "terminal_rows": [{"phase": phase, "reason": reason, "accepted": c.age, "raw": c.raw,
                               "mass": ratio(c.mass)} for phase, reason, c in results],
            "prefix_width_counts": [[age, width, n] for (age, width), n in sorted(widths.items())],
            "arity_counts": [[age, label, amount] for (age, label), amount in sorted(observed.items())]}


def coverage(rows, accepted, raw):
    stopped, lengths, opportunities, ages = Counter(), Counter(), Counter(), Counter()
    censored, observed, complete = ZERO, ZERO, 0
    for row in rows:
        misses = 0
        for t in row["terminal_rows"]:
            w = weight(t["mass"])
            lengths[t["accepted"], t["raw"]] += 1
            if t["accepted"] < accepted and t["raw"] < raw:
                misses += 1
                stopped[t["phase"] + "/" + t["reason"]] += w
                censored += w
            else:
                observed += w
        complete += not misses
        for a, k, n in row["arity_counts"]:
            if a <= accepted:
                opportunities[k] += n
        for birth, width, n in row["prefix_width_counts"]:
            if birth <= accepted:
                ages[width] += n
    scale = len(rows)
    return {"absolute_accepted_cap": accepted, "absolute_raw_cap": raw,
            "families_every_archived_leaf_reaches_either_limit": complete,
            "observed_terminal_leaves": sum(lengths.values()),
            "mean_observed_horizon_mass": ratio(observed / scale), "mean_observed_horizon_mass_decimal": float(observed / scale),
            "mean_earlier_censored_mass": ratio(censored / scale), "mean_earlier_censored_mass_decimal": float(censored / scale),
            "earlier_censored_mass_by_legacy_reason": {reason: ratio(w / scale) for reason, w in sorted(stopped.items())},
            "recorded_arity_counts_before_caps": dict(opportunities), "observed_width_range_before_accepted_cap": [min(ages), max(ages)]}


def checked_input(seal):
    paths = check_output(["git", "ls-tree", "-r", "--name-only", seal, "--", SOURCES], cwd=ROOT).decode().splitlines()
    result = {}
    for path in paths:
        blob = check_output(["git", "show", f"{seal}:{path}"], cwd=ROOT)
        source = json.loads(gzip.decompress(blob))
        label = source["bias"], source["family"]
        require(label not in result and path == f"{SOURCES}/{label[0]}/root-{label[1]}.json.gz", "Unexpected archive family identity")
        result[label] = audit(source, path, sha256(blob).hexdigest())
    require(set(result) == {(k, i) for k in ARMS for i in range(128)}, "The complete paper's fixed 256-family frame is required")
    return [result[k] for k in sorted(result)]


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("--seal", default=SEAL)
    p.add_argument("--write", type=Path)
    args = p.parse_args()
    began = perf_counter()
    all_rows = checked_input(args.seal)
    selected = [row for row in all_rows if row["selected"]]
    by_arm = {arm: [r for r in selected if r["arm"] == arm] for arm in ARMS}
    cell = {arm: [coverage(rows, n, raw) for n, raw in HORIZONS] for arm, rows in by_arm.items()}
    out = {"source": args.seal, "new_growth_draws": 0, "new_structural_calls": 0,
           "archive_attempts": len(all_rows), "selected_lowers": len(selected),
           "distinct_lower_roster_bytes": len({r["lower_sha256"] for r in selected}),
           "lower_knot_count_distribution": dict(Counter(r["lower_size"] for r in selected)),
           "all_zero_one_sided_95_upper_with_256_complete_native_trials": -expm1(log(.05) / 256),
           "physical_clock_and_arity_only": cell, "families": all_rows}
    summary = {"data_sha256": digest(out), "seconds": perf_counter() - began, "selected_lower_frame": out["selected_lowers"],
               "distinct_lower_rosters": out["distinct_lower_roster_bytes"], "lower_knot_count_distribution": out["lower_knot_count_distribution"],
               "archive_censoring": {arm: [{k: r[k] for k in ("absolute_accepted_cap", "families_every_archived_leaf_reaches_either_limit",
                   "mean_earlier_censored_mass_decimal", "mean_observed_horizon_mass_decimal", "recorded_arity_counts_before_caps")} for r in rows]
                   for arm, rows in cell.items()}}
    if args.write:
        body = (json.dumps(out, separators=(",", ":"), sort_keys=True) + "\n").encode()
        args.write.write_bytes(gzip.compress(body, mtime=0) if args.write.suffix == ".gz" else body)
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
