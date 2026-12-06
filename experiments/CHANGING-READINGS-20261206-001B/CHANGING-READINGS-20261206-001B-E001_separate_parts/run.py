"""Reproduce the frozen J shortest check and the 256-lower incidence census."""

from argparse import ArgumentParser
from collections import Counter
import gzip
from hashlib import sha256
import json
from pathlib import Path
from subprocess import check_output
from time import perf_counter

from reading import ROOT, compare
from template import occurrences, raw_probability, registered_cases, score, score_spelling, spellings
from grown_inputs import ancestry, at, digest, require


HERE = Path(__file__).resolve().parent
TICKET = HERE.parent.name
OUTPUT = ROOT / "artifacts" / TICKET / HERE.name
DESIGN = "dd5a5478a2064a6173def2f80a51959ce73c820e"
IMPLEMENTATION = "fe004e48c0b89856faf9822238bed9a3e959c919"
J_DONORS = "da460c2d9ee8286ef9a3f38826939674cb9eb4f8"
J_SCIENCE = "a60f12fef512fb645a2182d53ef657e3d030c4ff"
WEIGHTED = "0f709a270c4041c04c4294622c688d5f18342c05"
J_PATH = "artifacts/GROWN-RECURSION-20261205-001J/GROWN-RECURSION-20261205-001J-E001_unselected"
WEIGHTED_PATH = "artifacts/WEIGHTED-PASSING-20261205-001A/WEIGHTED-PASSING-20261205-001A-E001_sampling/families"


def lower(group=0):
    record, ref = at(J_DONORS, f"{J_PATH}/donors/group-{group}.json")
    base = tuple(map(tuple, record["base"]))
    require(record["group"] == group and record["outcome"] == "selected" and digest(base) == record["base_sha256"],
            "The independently enrolled lower roster or its registration changed")
    return base, ref


def design():
    ancestry(J_DONORS, J_SCIENCE, WEIGHTED, DESIGN, IMPLEMENTATION)
    path = f"research/{TICKET}/preregistration.md"
    raw = check_output(["git", "show", f"{DESIGN}:{path}"], cwd=ROOT)
    require((ROOT / path).read_bytes() == raw, "The frozen scientific design changed")
    names = ("observer.py", "reading.py", "shortest.py", "template.py")
    sources = {name: sha256((HERE / name).read_bytes()).hexdigest() for name in names}
    for name in names:
        code_path = (HERE / name).relative_to(ROOT)
        registered = check_output(["git", "show", f"{IMPLEMENTATION}:{code_path}"], cwd=ROOT)
        require(sha256(registered).hexdigest() == sources[name], f"The sealed recognition module changed: {name}")
    sources["run.py"] = sha256(Path(__file__).read_bytes()).hexdigest()
    return {"seal": DESIGN, "path": path, "sha256": sha256(raw).hexdigest(), "implementation_seal": IMPLEMENTATION,
            "executed_code": sources}


def issue(name, output, seconds):
    OUTPUT.mkdir(parents=True, exist_ok=True)
    path = OUTPUT / name
    result = {"evidence": output, "seconds": seconds}
    if path.exists():
        old = json.loads(gzip.decompress(path.read_bytes()))["evidence"]
        reproduction = json.loads(json.dumps(output))
        old_binding, new_binding = old.pop("frozen_design"), reproduction.pop("frozen_design")
        unchanged = ("seal", "path", "sha256")
        require(old == reproduction and all(old_binding[k] == new_binding[k] for k in unchanged)
                and all(old_binding["executed_code"][k] == v for k, v in new_binding["executed_code"].items() if k != "run.py"),
                "The sealed primary receipt cannot be reproduced under the same design and scientific implementation")
    else:
        temporary = path.with_suffix(".tmp")
        temporary.write_bytes(gzip.compress(json.dumps(result, separators=(",", ":"), allow_nan=False).encode() + b"\n", mtime=0))
        temporary.replace(path)
    return {"path": str(path.relative_to(ROOT)), "sha256": sha256(path.read_bytes()).hexdigest()}


def roster_counts(base):
    count, distinct = 0, set()
    for names, sources in occurrences(base):
        count += 1
        distinct.add((names[:7], sources[:2]))
    return {"injective_role_bindings": count, "distinct_source_and_paid_histories": len(distinct)}


def all_rosters(authority):
    rows, totals = [], {}
    for method in ("defensive", "stratified"):
        group = Counter()
        for index in range(128):
            doc, reference = at(WEIGHTED, f"{WEIGHTED_PATH}/{method}/root-{index}.json.gz")
            require(doc["bias"] == method and doc["family"] == index, "The sealed lower frame was reordered")
            base = doc["real_start"]
            counts = roster_counts(base if base else ())
            rows.append({"method": method, "index": index, "source": reference, "enrolled": bool(base),
                         "roster_sha256": digest(base), **counts})
            group.update(counts)
            group["has_roster_support"] += bool(counts["injective_role_bindings"])
            group["enrolled"] += bool(base)
        totals[method] = dict(group)
    return {"frozen_design": authority, "closed_lower_frame": rows, "method_counts": totals,
            "physical_gate_checks": 0, "new_raw_draws": 0}


def templates(authority):
    base, ref = lower()
    possibilities = list(registered_cases(base))
    counted = roster_counts(base)
    require(len(possibilities) == counted["distinct_source_and_paid_histories"], "The physical and incidence orders disagree")
    scored, first, counts = [], None, Counter()
    for rank, candidate in enumerate(possibilities, 1):
        compared = score(base, candidate)
        result = compared["outcome"]
        scored.append({"rank": rank, "axes": compared["axes"], "lower_indices": compared["lower_indices"],
                       "actual_closing": result["actual_offer"], "table_sizes": result.get("table_sizes"),
                       "reason": result["at"], "full_comparison_sha256": digest(compared)})
        counts[result["at"]] += 1
        if result["passes"]:
            first = {"rank": rank, **compared, "interleaved_actual_offer_paths": []}
            for spelling in spellings(candidate):
                other = score_spelling(base, candidate, spelling)
                weight, factors = raw_probability(base, spelling[0])
                first["interleaved_actual_offer_paths"].append({"certificate": other, "probability_factors": factors,
                                                               "exact_first_four_raw_offer_mass": (weight.numerator, weight.denominator)})
            break
    return {"frozen_design": authority, "reference": ref, "base": base, "start_roster_counts": counted,
            "completed_primary_trials": scored, "filter_counts": dict(counts), "unopened_after_stop": len(possibilities) - len(scored),
            "first_available_length_four": first, "new_raw_draws": 0}


def actual(authority):
    from observer import evaluate

    rows = []
    for group in range(8):
        base, source = lower(group)
        donor, verified_source = at(J_DONORS, source["path"])
        document, physical = at(J_SCIENCE, f"{J_PATH}/streams/group-{group}/M.json")
        events = document["accepted_events"][:4]
        require(len(events) == 4 and source == verified_source and digest(donor) == document["donor_sha256"]
                and donor["authority"] == document["authority"], "A historical upper prefix uses another admitted lower")
        raw = document["raw"][:events[-1]["raw_draw"]]
        accepted = [row for row in raw if row[5] == "accepted"]
        for e, r in zip(events, accepted, strict=True):
            require([e["raw_draw"], e["birth"], e["held_pair"], e["third"], e["knot"]] == r[:5], "An archived accepted raw offer changed")
        result = evaluate(base, events[:-1], events[-1])
        rows.append({"group": group, "lower": source, "actual_raw_reference": physical, "raw_prefix": raw,
                     "accepted_events": events, "fourth_accepted_birth": result})
    return {"frozen_design": authority, "all_eight_archived_actual_draws": rows,
            "status_counts": dict(Counter(r["fourth_accepted_birth"]["status"] for r in rows)), "new_raw_draws": 0}


def controls(authority):
    older = "0adafa4e50c1862010328b23ec63c929c19e85dd"
    previous, evidence = at(older, "research/WEIGHTED-PASSING-20261205-001/grading/calibration.json.gz")
    original = previous["evidence"]["archive_source"]
    saved, actual_ref = at(original["revision"], original["path"])
    require(actual_ref == original, "The archived earlier actual history changed")
    tape = saved["origin"]
    comparisons = []
    for row in previous["evidence"]["calibrations"][1:]:
        primary = row["part_search"]["primary_output_binding"]["pair_searches"]
        finding = next(p for p in primary if p["status"] == "verified_new")
        measured = compare(tape["base"], tape["events"][:row["birth"]], parts=finding["witness"]["parts"],
                           joined=finding["outputs"], axes=row["axes"])
        require(not measured["passes"], "An older output-binding grade was mistaken for this new criterion")
        comparisons.append({"birth": row["birth"], "farther_binding_grade": row["grade"], "this_test": measured})
    tower, ref = at("396ad96ce415322c32de1071e312952a65cbe61d", "research/HOLD-STRICT-20261203-001/referee-R1/upper_counts.json")
    fields = tower["builds"]["old rows"]["upper.json fields"]
    require(fields["three C top readings bound"] and not fields["three C top readings bound without the upper knot"]
            and fields["tower laws needed for the knot one layer up (of 108)"] == 108,
            "The independent composed-tower lower necessity calibration changed")
    return {"frozen_design": authority, "previous_replay": evidence, "actual_source": actual_ref, "actual_68_and_80": comparisons,
            "constructed_towers": {"receipt": ref, "individually_necessary_lower_knots": 108,
                                   "separate_starts_and_controlled_join": True, "entered_registered_J_search": False}, "new_raw_draws": 0}


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("templates", "rosters", "actual", "controls"))
    options = parser.parse_args()
    authority = design()
    task = {"templates": ("reference.json.gz", templates, "filter_counts"), "rosters": ("lower_support.json.gz", all_rosters, "method_counts"),
            "actual": ("archived_draws.json.gz", actual, "status_counts"),
            "controls": ("controls.json.gz", controls, "constructed_towers")}
    name, selected, field = task[options.mode]
    started = perf_counter()
    result = selected(authority)
    wall = perf_counter() - started
    print(json.dumps({"receipt": issue(name, result, wall), "seconds": wall, "result": result[field]}, separators=(",", ":")))
