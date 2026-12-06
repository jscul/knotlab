"""Check completed receipt prices, assignment, and the separation from actual draws."""

from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path

import job


def require(condition, message):
    if not condition:
        raise ValueError(message)


def as_fraction(row, key):
    return F(*row[key])


def replay(directory, release):
    """Recompute the arithmetic and raw identities without grading more offers."""
    summary, summary_sha = job.protected(directory.parent / "aggregate.json.gz")
    job.setup({"design": summary["design"], "release": release, "output": directory})
    tasks = dict(job.cases())
    verified_exact, possible_exact = F(), F()
    counters, positive_roots = Counter(), set()
    rows_by_case = {r["name"]: r for r in summary["receipts"]}
    require(not summary["incomplete"] and rows_by_case.keys() == tasks.keys(), "The all-root audit needs all 256 receipts")
    for case, payload in tasks.items():
        path = directory / (case + ".json.gz")
        data, h = job.protected(path, rows_by_case[case]["sha256"])
        lower, tape, risk, reference = job.inputs(case, payload)
        require(data["actual_reference"]["case"] == reference["case"] and data["first_raw_endpoints"] == list(risk),
                "A terminal reference or risk interval was inverted")
        compressed, _ = job.bounded_prefix(lower, tape["raw"], tape["accepted_events"], *risk)
        stages = {s["age"]: s for s in compressed}
        require(data["candidate_prefixes"] and len(data["candidate_prefixes"]) == len(stages), "A prefix group disappeared")
        for row in data["candidate_prefixes"]:
            source = stages[row["age"]]
            require(as_fraction(row, "upper_menu_mass") == source["upper_menu_mass"]
                    and as_fraction(row, "lower_menu_mass") == source["lower_menu_mass"],
                    "A reconstructed menu has a different native mass")
            require(row["spellings_sha256"] == job.digest(source["spellings"]), "The eligible raw spellings changed")
            counters["at_risk_raw_positions"] += row["possibly_at_risk"]
            counters["candidate_prefix_spellings"] += row["native_spelling_count"]
            counters["candidate_raw_occurrences"] += row["possibly_at_risk"] * row["native_spelling_count"]
        total = sum((row["upper_menu_mass"] for row in compressed), F())
        require(total == as_fraction(data, "upper_possible_menu_mass"), "Family total candidate mass changed")
        seed = int.from_bytes(sha256(json.dumps([job.PLAN["plan"]["namespace"], case], separators=(",", ":")).encode()).digest(), "big")
        kind, selected = job.picks(compressed, job.PLAN["plan"]["K"], seed)
        require(kind == data["sampling"] and seed == data["seed"] and len(selected) == len(data["observations"]),
                "Conditional selection changed")
        counters[kind] += 1
        scored = {(r["age"], tuple(r["payer"]), r["third"]): r for r in data["scored"]}
        counters["distinct_scored_prefix_spellings"] += len(scored)
        counters["distinct_qualified_prefix_spellings"] += sum(r["status"] == "qualified" for r in scored.values())
        counters["distinct_unresolved_prefix_spellings"] += sum(r["status"] == "unresolved" for r in scored.values())
        lo, hi = F(), F()
        for (group, (p, third)), row in zip(selected, data["observations"], strict=True):
            identity = group["age"], p, third
            require(identity == (row["prebirth_age"], tuple(row["pair"]), row["third"])
                    and scored[identity]["status"] == row["status"], "A selected or graded raw spelling changed")
            radius = F(group["possibly_at_risk"] * 9, 10 * group["width"] * group["held_pair_count"])
            influence = radius if kind == "exact_small_menu" else total / data["K"]
            fraction = F(group["certainly_at_risk"], group["possibly_at_risk"])
            require(influence == as_fraction(row, "influence") and fraction == as_fraction(row, "risk_fraction"),
                    "A native-price or visit multiplier changed")
            lo += (row["status"] == "qualified") * influence * fraction
            hi += (row["status"] != "absent") * influence
            counters[f'{row["status"]}_sample_occurrences'] += 1
            if row["status"] == "qualified":
                positive_roots.add(case)
                event = scored[identity]["physical_raw"]
                matching_real = [r for r in tape["raw"] if r[1] == group["age"]+1 and r[2] == list(p) and r[3] == third]
                require(event[5] == "accepted" and not matching_real, "A documented alternative was actually drawn")
                certificate = scored[identity]["read"]["certificate"]
                require(certificate["passes"], "A positive lacks a full signed and paid certificate")
        require((lo, hi) == (as_fraction(data, "weighted_lower"), as_fraction(data, "weighted_upper")),
                "A family contribution failed exact reconstruction")
        verified_exact += lo
        possible_exact += hi
    n = len(tasks)
    require((verified_exact / n, possible_exact / n) == tuple(map(lambda pair: F(*pair), summary["verified_and_possible_point_means"])),
            "The aggregate contribution differs from the family sum")
    counters["distinct_positive_families"] = len(positive_roots)
    return {"main_summary_sha256": summary_sha, "audited_families": n, "counts": counters,
            "selection_and_prices_reproduced": True, "actual_positive_raw_spelling_matches": 0,
            "new_observer_calls": 0, "new_physical_draws": 0}


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--release", required=True)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    dirname = Path(__file__).resolve().parent
    result = replay(dirname / "families", args.release)
    body = json.dumps(result, separators=(",", ":")) + "\n"
    if args.write:
        with (dirname / "audit.json").open("x") as out:
            out.write(body)
    print(body, end="")
