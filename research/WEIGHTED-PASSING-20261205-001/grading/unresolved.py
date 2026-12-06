"""Index capped separate-part grades without reconsidering a primary decision."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from fractions import Fraction
import gzip
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter

from grade import HERE, PASSES, REGIMES, genealogy, rational
from grown_inputs import ancestry, at, digest, remember, require


GRADING_CODE = "0adafa4e50c1862010328b23ec63c929c19e85dd"
LABELS = ("structural_or", *REGIMES)


def selected_regimes(grade):
    common = [key for key, finding in grade["part_search"].items() if finding["grade"] == "unresolved"]
    if grade["grade"] == "unresolved":
        common.insert(0, "structural_or")
    return common


def operands(grade, label):
    sample = grade["part_search"]["primary_output_binding" if label == "structural_or" else label]
    return [{"outputs": row["outputs"], "status": row["status"], "colorings": row["tested"],
             "rejected_models": row.get("rejected_models", {}), "carrier_search_outcome": row.get("carrier_search_outcome")}
            for row in sample["pair_searches"] if row["status"].startswith("unresolved")]


def collect(path, *, partial=False):
    blob = path.read_bytes()
    parent = json.loads(gzip.decompress(blob))["evidence"]
    seal = parent["science_seal"]
    ancestry(GRADING_CODE, seal)
    require(partial or parent["cohort_complete"], "The final follow-up index needs the complete frozen cohort")
    require(tuple(parent["passed_phases_with_grades"]) == PASSES, "The primary index requires both weighted passing depths")
    cases = {}
    totals, counts = defaultdict(Counter), defaultdict(Counter)
    for arm, method in parent["weighted_study"].items():
        for family in method["families"]:
            candidates = {hit["first_hit_event_sha256"]: hit for hit in family["weighted_hits"] if selected_regimes(hit["exact_result"])}
            if not candidates:
                continue
            reference = family["reference"]
            document, checked = at(seal, reference["path"])
            require(checked == reference and document["bias"] == arm and document["family"] == family["family"], "An unresolved case changed its sealed physical source")
            for row, base, events, _, raw_history in genealogy(document):
                key = digest(row)
                if key not in candidates:
                    continue
                hit = candidates.pop(key)
                grade = hit["exact_result"]
                require(hit["raw_history_sha256"] == raw_history and hit["accepted_history_sha256"] == digest(events)
                        and hit["mass"] == row["mass"] and hit["weighted_path"] == row["path"] and hit["milestone"] == row["phase"],
                        "An unresolved grade changes its accepted tape, weighting or actual clock")
                writes = [{"birth": event["birth"], "knot": event["knot"], "payer": event["held_pair"], "third": event["third"]} for event in events]
                physical_key = digest((base, writes))
                reading_key = digest((physical_key, grade["axes"], grade["missing"]))
                case = cases.setdefault(reading_key, {"physical_prefix_sha256": physical_key, "stage_sha256": grade["stage_sha256"],
                                                       "base": base, "accepted_writes": writes, "axes": grade["axes"],
                                                       "missing": grade["missing"], "source_hits": []})
                statuses = {label: operands(grade, label) for label in selected_regimes(grade)}
                require(all(statuses.values()), "An unresolved regime lacks an exact pair and reason")
                if case["source_hits"]:
                    require(case["source_hits"][0]["unresolved_by_regime"] == statuses, "Identical actual prefixes have conflicting stopped searches")
                case["source_hits"].append({"arm": arm, "family": family["family"], "phase": row["phase"], "path": row["path"],
                                            "source": reference, "first_hit_event_sha256": key, "raw_history_sha256": raw_history,
                                            "accepted_history_sha256": hit["accepted_history_sha256"], "mass": row["mass"],
                                            "unresolved_by_regime": statuses})
                for label in statuses:
                    totals[(arm, row["phase"])][label] += Fraction(*row["mass"])
                    counts[(arm, row["phase"])][label] += 1
            require(not candidates, "An unresolved grading certificate has no actual weighted first hit")
    summary = {}
    for arm, method in parent["weighted_study"].items():
        summary[arm] = {}
        for phase in PASSES:
            summary[arm][phase] = {}
            for label in LABELS:
                value = totals[(arm, phase)][label]
                grade = method["classification_bounds"][phase][label]
                require(value == Fraction(*grade["grade_masses"]["unresolved"]), "The cap index changes the unresolved primary mass")
                summary[arm][phase][label] = {"unresolved_hit_count": counts[(arm, phase)][label], "unresolved_mass": rational(value),
                                              "all_hit_mass": grade["all_hit_mass"], "fraction_bounds": grade["weighted_novel_fraction_bounds"]}
    return {"science_seal": seal, "primary_grading_code": GRADING_CODE, "primary_grade_sha256": sha256(blob).hexdigest(),
            "cohort_complete": parent["cohort_complete"], "distinct_physical_prefixes": len({case["physical_prefix_sha256"] for case in cases.values()}),
            "distinct_prefix_readings": len(cases), "by_arm": summary, "cases": cases, "new_physical_draws": 0}


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--grades", type=Path, default=HERE / "weighted_grades.json.gz")
    parser.add_argument("--partial", action="store_true", help="Produce a separate pilot index of a sealed partial cohort")
    args = parser.parse_args()
    start = perf_counter()
    report = collect(args.grades, partial=args.partial)
    wall = perf_counter() - start
    name = f"partial_unresolved_{report['science_seal'][:12]}.json.gz" if args.partial else "unresolved.json.gz"
    print(json.dumps({"receipt": remember(HERE, name, report, {"elapsed_s": wall}), "seconds": wall,
                      "distinct_physical_prefixes": report["distinct_physical_prefixes"], "by_arm": report["by_arm"]}, separators=(",", ":")))
