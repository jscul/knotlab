"""Reconcile native size cells and the subsequent paid adjudications by physical roster."""

import argparse
import gzip
import hashlib
import json
from collections import defaultdict
from itertools import combinations
from pathlib import Path


EPIC = "GROWN-LOWER-SUPPLY-20261206-001"
LOWER = Path("artifacts", EPIC + "B", EPIC + "B-E001_size_and_supply")
UPPER = Path("artifacts", EPIC + "C", EPIC + "C-E001_paid_top")


def load(path):
    if path.suffix == ".gz":
        with gzip.open(path, "rt") as file:
            return json.load(file)
    return json.loads(path.read_bytes())


def file_sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def reconcile():
    roster_by_hash = {}
    registered = load(LOWER / "screen_rollup.json")["registered_observations"]
    for row in registered:
        checksum = row["base_sha256"]
        if checksum in roster_by_hash:
            raise ValueError("Two registered snapshots have identical rosters")
        roster_by_hash[checksum] = {
            "cell": row["cell"], "n": row["n"], "lower_knots": row["lower_knots"],
            "enrollment": "first scheduled observation or final thinning",
            "held_pairs": row["public"]["held_count"], "first_frame_pairs": row["public"]["opened_count"],
            "first_frame_aligned": row["structural_aligned"], "exact_aligned_all_public": None,
            "original_screens": [], "paid_adjudications": [],
        }
    for p in sorted(LOWER.glob("before_*_36.json.gz")):
        d = load(p)
        seed = d["source_receipt"]["stream"]
        later = next(r for r in registered if r["cell"] == f"stream-{seed}-39")
        roster_by_hash[d["base_sha256"]] = {
            "cell": d["roster_id"], "n": d["n"], "lower_knots": len(d["base"]),
            "enrollment": "actual prefix immediately before the isolated 39-name birth",
            "held_pairs":later["public"]["held_count"] - 3,"first_frame_pairs":None,
            "first_frame_aligned":None, "exact_aligned_all_public":later["structural_aligned"],
            "original_screens":[], "paid_adjudications":[],
        }
    for path in sorted(Path("research",EPIC,"referee","interpolation").glob("first-*.json.gz")):
        d = load(path)
        if "base" not in d:
            raise ValueError(f"Incomplete interpolation cell in {path}")
        counts = d["registered_group_census"]["compared"]
        visited = sum(x.get("aligned_eight_distinct",0) for x in counts.values())
        is_complete = d["status"] == "exhausted negative"
        roster_by_hash[d["base_sha256"]] = {
            "cell":d["roster_id"],"n":d["n"],"lower_knots":len(d["base"]),"enrollment":"first exact attained size in the interpolation",
            "held_pairs":len({pair for row in d["base"] for pair in combinations(row,2)}),
            "first_frame_pairs":None, "first_frame_aligned":visited, "exact_aligned_all_public":visited if is_complete else None,
            "original_screens":[{"record":str(path),"examples":len(d["passing_candidates"]),
                                 "signed_rows_reported":d["counts"]["signed_cuts_pass"],"signed_examined":visited,
                                 "whole_signed_frame":is_complete}],"paid_adjudications":[],
        }

    panels = defaultdict(set)
    for path in sorted(LOWER.glob("*.json.gz")):
        d = load(path)
        key = d.get("base_sha256")
        if key not in roster_by_hash:
            continue
        cell = roster_by_hash[key]
        totals = d.get("counts", {})
        if (path.name.startswith("screen-stream-") and cell["n"] < 60) or path.name.startswith("full_finished_"):
            cell["exact_aligned_all_public"] = totals.get("raw_eight_distinct", 0)
        cases = d.get("passing_candidates") or d.get("ordered_certificates") or ()
        if "signed_candidates_checked" not in totals and not cases and not totals.get("signed_cuts_pass"):
            continue
        summary = {"record": str(path), "signed_rows_reported": totals.get("signed_cuts_pass", 0),
                   "examples": len(cases), "signed_examined": totals.get("signed_candidates_checked"),
                   "whole_signed_frame": bool(d.get("fully_classified_signed_menu"))}
        if "signed_unopened" in totals:
            summary["signed_unopened"] = totals["signed_unopened"]
        if d.get("public_pair_frame") and d.get("new_draws") == 0:
            summary["signed_frame_pairs_opened"] = d["public_pair_frame"]["opened_count"]
        for case in cases:
            if "parents" in case:
                panels[key].add(tuple(tuple(v) for v in case["signed_original_pins"]))
        cell["original_screens"].append(summary)

    for path in sorted(UPPER.glob("*.json.gz")):
        d = load(path)
        if d.get("kind") != "paid_depth_three_on_one_enrolled_lower":
            continue
        key = d["base_sha256"]
        if key not in roster_by_hash:
            continue
        binding = d["input_bindings"]["live_original_screen"]
        if file_sha(Path(binding["path"])) != binding["sha256"]:
            raise ValueError("Changed paid input in " + str(path))
        outcomes = defaultdict(int)
        for row in d["results"]:
            outcomes[row["outcome"]] += 1
        roster_by_hash[key]["paid_adjudications"].append({
            "record": str(path), "signed_input": binding["path"], "evaluated": d["evaluated_panels"],
            "outcomes": dict(outcomes), "paid_top": d["paid_top"],
        })

    ordered = sorted(roster_by_hash.values(), key=lambda r:(r["n"], r["cell"]))
    for checksum, cell in roster_by_hash.items():
        cell["distinct_setting_count_in_B_receipts"] = len(panels[checksum])
        cell["signed_supply_observed"] = any(r["examples"] or r["signed_rows_reported"] for r in cell["original_screens"])
        cell["physical_top_verified"] = any(r["paid_top"] for r in cell["paid_adjudications"])
    return ordered


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path)
    parser.add_argument("--require-paid-for-positive",action="store_true")
    args = parser.parse_args()
    cells = reconcile()
    if args.require_paid_for_positive:
        for cell in cells:
            if cell["signed_supply_observed"] and not cell["paid_adjudications"]:
                raise ValueError("Missing paid disposition for " + cell["cell"])
    if args.output:
        args.output.write_text(json.dumps(cells, indent=2) + "\n")
    for cell in cells:
        print(cell["cell"], cell["exact_aligned_all_public"], cell["signed_supply_observed"],
              len(cell["paid_adjudications"]), cell["physical_top_verified"])
