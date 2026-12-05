"""Rehearse both source-payment routes entirely on closed accepted histories."""

from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
path = ROOT / "experiments" / TICKET / f"{TICKET}-E001_free" / "source.py"
spec = spec_from_file_location("archived_unselected_source", path)
study = module_from_spec(spec)
spec.loader.exec_module(study)

CASES = (
    ("PAIRED-SOURCE-GROWTH-20261205-001", "free", "55734fa180593362cf7ee8ef0c31ce4f3a72f5ad", 1,
     (22, 30, 51), (0, 3, 32, 15), ("0010", "1101"), (41, (9, 22)), 14, (20, 20, 20),
     (4, 6), 11),
    ("DIRECT-DEEP-REUSE-20261205-001", "direct", "fc18fbfec51c7dc89f395eb28b792bc6d3f6120f", 6,
     (18, 22, 99), (0, 1, 45, 10), ("0111", "1000"), None, 34, (17, 6, 2),
     (4, 8), 10),
)


def check(item):
    ticket, family, seal, group, ages, axes, words, request, cohort, restored, anchor, expected_rosters = item
    key = f"artifacts/{ticket}/{ticket}-E001_{family}"
    donor, donor_ref = study.request.recorded(seal, f"{key}/donors/group-{group}.json")
    tape, tape_ref = study.request.recorded(seal, f"{key}/later/group-{group}.json")
    start = perf_counter()
    enrollment = study.Source.replay(donor["base"], tape["births"][:ages[-1]], tape["accepted_events"][:ages[-1]])
    bundle, ledger = enrollment.origin(), enrollment.receipt()
    controls = enrollment.make_controls()
    study.require(tuple(ledger[label]["birth"] for label in ("M", "K", "N")) == ages
                  and ledger["N"]["axes"] == axes and ledger["N"]["words"] == words
                  and len(controls.snapshot()["paid"]) == expected_rosters,
                  "The chronological archived first source, repeat, or intermediate changed")
    chosen = ledger["first_D_request"]
    study.require((None if chosen is None else (chosen["birth"], chosen["payer"])) == request
                  and (chosen is None or chosen["both_shadows_paid_actual"]), "The archived lower-request route differs")
    selected = next(row for row in ledger["N_attempts"] if row["passes"])
    supports = [(row["before_lost"], row["after_sibling_on_same_original"]) for row in selected["original_supports"]]
    restorations = {key: [len(selected["restoring_inputs"][key][word]) for word in words] for key in study.STRICT_CUTS}
    study.require(supports == [(cohort, cohort)] * 2 and list(restorations.values()) == [[x, x] for x in restored]
                  and selected["matched_local"]["selection"]["anchors"] == anchor,
                  "The archived signed cohort or matching fresh-pair choice differs")
    study.require(not controls.steps and controls.age == ages[-1], "Source rehearsal advanced beyond its closed endpoint")
    return {"source": ticket, "group": group, "references": [donor_ref, tape_ref], "marks": [ledger[x] for x in ("M", "K", "N")],
            "checked_through": ages[-1], "physical_stage_sha256": bundle["source_stage_sha256"],
            "required_payers": selected["payments"]["actual_pair_at_endpoint"], "frozen_D_route": bundle["frozen_D_route"],
            "first_D_request_paid": chosen is not None and chosen["both_shadows_paid_actual"],
            "counted_readings": ledger["counts"], "cohorts": supports, "restored_originals": restorations,
            "fresh_pair": selected["matched_local"]["selection"],
            "first_Q_closures": ledger["first_Q_closures"],
            "paid_stage_sha256": controls.receipts()["last_valid_stage_sha256"], "new_draws": 0,
            "seconds": round(perf_counter() - start, 3)}


if __name__ == "__main__":
    report = {"calibrations": [check(item) for item in CASES]}
    (HERE / "calibration.json").write_text(json.dumps(report, indent=2) + "\n")
    for checked in report["calibrations"]:
        print(checked["source"], [mark["birth"] for mark in checked["marks"]], checked["frozen_D_route"], checked["seconds"])
