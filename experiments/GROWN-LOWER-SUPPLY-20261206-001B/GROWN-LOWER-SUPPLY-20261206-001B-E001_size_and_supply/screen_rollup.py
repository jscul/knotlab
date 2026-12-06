"""Verify and collect the nine registered supply receipts and the completed n=30 supplement."""

from argparse import ArgumentParser
from itertools import product
from pathlib import Path

from screen_supply import write_output
from screen_validate import check_result, load, require


CELLS = ((0, "30"), (1, "30"), (2, "30"), (0, "39"), (2, "39"), (0, "51"), (2, "51"),
         (2, "thinned"), (0, "thinned"))
FULL_30_SHA = "fb8fd29e29d23489911413c9ad5c447129d561c3c3a078ea8cdcb39990ead02c"


def summarize(folder):
    cells = []
    for stream, size in CELLS:
        p = folder / f"screen-stream-{stream}-{size}.json.gz"
        doc, sha = load(p)
        check = check_result(doc)
        require(doc["source_receipt"]["stream"] == stream and doc["roster_id"] == f"stream-{stream}-{size}",
                "A receipt refers to the wrong native growth checkpoint")
        growth, growth_sha = load(folder / f"growth-{stream}.json")
        size_id = size if size == "thinned" else int(size)
        exact = next(row for row in growth["snapshots"] if size_id in row["target_sizes"])
        require(growth_sha == doc["source_receipt"]["sha256"] and doc["base"] == exact["roster"] and doc["n"] == exact["original_n"],
                "The signed screen differs from its registered growth checkpoint")
        counts = check["counts"]
        cells.append({"cell": doc["roster_id"], "n": doc["n"], "lower_knots": len(doc["base"]), "receipt": p.name,
                      "sha256": sha, "base_sha256": doc["base_sha256"], "growth_sha256": growth_sha,
                      "public": {key: doc["public_pair_frame"][key] for key in ("held_count", "opened_count", "outside_declared_frame")},
                      "structural_aligned": counts["raw_eight_distinct"],
                      "opposed_measured_overlaps": counts["opposite_relative_direct_closing_polarity_mismatch"],
                      "opposed_eight_distinct": counts["opposite_relative_raw_eight_distinct"],
                      "signed_examined": counts["signed_candidates_checked"], "intact": counts["signed_intact"],
                      "signed_passes": counts["signed_cuts_pass"], "unopened": counts["signed_unopened"],
                      "cases_handed_to_paid_replay": [c["case_id"] for c in doc["passing_candidates"]],
                      "timing_seconds": check["timing_seconds"]})
    full_path = folder / "full_signed_1_30.json.gz"
    full, sha = load(full_path)
    check = check_result(full)
    counts = check["counts"]
    first = cells[1]
    require(sha == FULL_30_SHA and full["base_sha256"] == first["base_sha256"] and full["roster_id"] == first["cell"]
            and counts["raw_eight_distinct"] == first["structural_aligned"]
            and counts["signed_unopened"] == 0, "The full 30-name supplement does not complete the registered initial screen")
    full_30 = {"cell": first["cell"], "receipt": full_path.name, "sha256": sha,
               "signed_examined": counts["signed_candidates_checked"], "intact": counts["signed_intact"],
               "signed_passes": counts["signed_cuts_pass"], "unopened": 0}
    exact_30 = [cells[0], full_30, cells[2]]
    # After calibrating each normalized A/C export at zero, an opposite relative
    # sign requires distinct values on the exports and fixes no closing bit.
    closing = {f"{a}{b}": [t for t in (0, 1) if len({a, b, t}) > 1] for a, b in product((0, 1), repeat=2)}
    return {"registered_observations": cells, "completed_30_supplement": full_30,
            "all_30_totals": {field: sum(row[field] for row in exact_30)
                              for field in ("signed_examined", "intact", "signed_passes", "unopened")},
            "normalized_parent_export": {"A": 0, "C": 0}, "closing_allows": closing,
            "scope": "Original assignments in enrolled role menus. Required upper chronology and paid comparisons are separate.",
            "new_growth_draws": 0}


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    print(write_output(args.output, summarize(args.folder)))
