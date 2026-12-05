"""Bind the independently reached winner to the exact restored and intact input sets."""

import argparse
import gzip
import json

from audit377 import ARM_NAMES, CUT_NAMES, DEST, SOURCES, emit, filters
from prefix377 import HERE, exact, known_prefix, need, originals, previous


RESTORING = ("omit_51_literal", "matched_51_null", "omit_M_K", "omit_D", "omit_J")


def verify(scan_seal):
    physical, cuts, controls, _, source, _ = known_prefix()
    scan, scan_ref = previous.git_record(scan_seal, f"{DEST}/scan.json.gz")
    rank = scan["bound"]
    with gzip.open(HERE / f"replay_through_{rank}.json.gz", "rt") as replay:
        receipt = json.load(replay)
    claim, first = scan["winner"], receipt["first_match"]
    need(receipt["same_stopping_decision"] and receipt["producer_scan"] == scan_ref
         and claim["rank"] == first["offer_rank"] == rank,
         "The signed reconciliation needs the independently verified frozen stop")
    law, payer, axes, signs, slot = (tuple(first["knot"]), tuple(first["payer"]), tuple(first["axes"]), tuple(first["signs"]), first["slot"])
    offered = receipt["tested"][-1]
    own = offered["readings"][slot]
    issue = scan["logicals"][scan["rows"][-1]["logical_index"]]["panels"][slot]
    intact_sets = {}
    for word, observed in zip(signs, issue["cohorts"], strict=True):
        own_rows = own["original_input_classifications"][word]
        supported = {int(x, 16) for x in own_rows["supporting_originals"]["ids"]}
        survived = {int(x, 16) for x in own_rows["classifications"]["same_retained_values_sibling"]["ids"]}
        given = {entry["input"] for entry in observed["rows"]}
        need(supported == survived == given and len(supported) == observed["cohort"]
             and all(entry["class"] == "sibling" for entry in observed["rows"]), "The issued intact fixed-input set differs")
        intact_sets[word] = supported
    raw_sets = {}
    detailed = {}
    for name in RESTORING:
        comparison = controls[name]
        literal = "omit_51_literal" if name == "matched_51_null" else name
        real = cuts[literal] + (law,)
        paid = comparison.paid + (comparison.names(law),)
        raw_sets[name] = {}
        detailed[name] = {}
        for word in signs:
            cohort = originals(real, axes, word)
            independent_paid = originals(paid, comparison.names(axes), word)
            registered = set(claim["restoring_inputs"][CUT_NAMES[literal]][word])
            need(cohort == independent_paid == registered, "An issued raw/paid returning original cohort differs")
            raw_sets[name][word] = cohort
            restricted = {}
            for labels, (reimposed_axes, reimposed_words) in SOURCES.items():
                kept = originals(real, axes, word, filters(reimposed_axes, reimposed_words))
                mapped_filters = filters(comparison.names(reimposed_axes), reimposed_words)
                independently_paid = originals(paid, comparison.names(axes), word, mapped_filters)
                need(kept == independently_paid, "A paid comparison changes the reimposed original-input set")
                if labels == "R" or literal != "omit_51_literal":
                    need(not kept, "A restoring original remains after its required reimposition")
                restricted[labels] = sorted(kept)
            detailed[name][word] = {"raw_and_paid_original_inputs": sorted(cohort), "reimposed_raw_and_paid": restricted,
                                    "overlap_with_intact_support": sorted(cohort & intact_sets[word]),
                                    "complete_paid_switch": own["paid_readings"]["signed_fixed_switches"][name][word]}
    all_payers = {}
    for name, row in offered["pay_and_gate"].items():
        stage = physical if name == "physical" else controls[name].paid
        paid_pair = tuple(row["required_pair"])
        indices = [i for i, k in enumerate(stage) if set(paid_pair) <= set(k)]
        published = claim["gate_evidence"]["arms"][ARM_NAMES.get(name, name)]
        need(row["passes"] and row["available_aliases"] == [list(paid_pair)] and indices == published["required_payer_donor_indices"],
             "A selected comparison pays on a different pair or a different donor")
        all_payers[name] = {"real": payer, "mapped": paid_pair, "donor_indices": indices, "same_prefix_sha256": previous.stamp(stage)}
    comparisons = {word: {"joint_equals_J": raw_sets["omit_M_K"][word] == raw_sets["omit_J"][word],
                          "joint_equals_D": raw_sets["omit_M_K"][word] == raw_sets["omit_D"][word],
                          "immediate_overlap_with_ancestral": {arm: len(raw_sets["omit_51_literal"][word] & raw_sets[arm][word])
                                                              for arm in ("omit_M_K", "omit_D", "omit_J")}}
                   for word in signs}
    return {"scan": scan_ref, "source": source, "first_match": first, "payer_donors": all_payers,
            "intact_originals_with_fixed_retained_coordinates": {word: sorted(sets) for word, sets in intact_sets.items()},
            "restoring_sets": detailed, "cohort_comparisons": comparisons,
            "exact_prebirth_completions": own["exact_prebirth_completions"]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scan-seal", required=True)
    result = verify(parser.parse_args().scan_seal)
    emit(HERE / "winner_certificate.json.gz", result)
    print(json.dumps({"first_match": result["first_match"], "paid_arms": len(result["payer_donors"]),
                      "intact": {s: len(v) for s, v in result["intact_originals_with_fixed_retained_coordinates"].items()},
                      "restored": {name: {s: (len(v["raw_and_paid_original_inputs"]), len(v["overlap_with_intact_support"]))
                                          for s, v in words.items()} for name, words in result["restoring_sets"].items()},
                      "cohort_comparisons": result["cohort_comparisons"]}, indent=2))
