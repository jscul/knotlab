"""Verify the archived parent and a planted same-input false positive."""

import json

from further_reading import HERE, ORIGINALS, exact_original_cohort, known_parent, require


def changed_32_example():
    # The lost target fixes 0=15=0. These laws fix every other original to 1.
    lower = tuple((0, i, 15) if i < 15 else (0, 15, i) for i in ORIGINALS if i not in (0, 15))
    target = (0, 27, 32, 15)
    cases = {
        "old_holder_value_only": (((1, 2, 27), (0, 1, 32)), (0, 27, 32), ("0000", "1111")),
        "both_holder_values": (((0, 1, 27), (0, 1, 32)), (0, 15, 32), ("0000", "1111")),
        "opposite_holder_value_only": (((0, 27, 32), (1, 27, 32)), (0, 15, 32), ("0100", "1011")),
    }
    receipts = {}
    for category, (extras, written, signs) in cases.items():
        before, after = lower + extras, lower + extras + (written,)
        result = {lost: exact_original_cohort(before, after, target, lost, 1) for lost in signs}
        for proof in result.values():
            outcomes = proof["classifications"]
            require(proof["supporting_originals"]["count"] == 1 and outcomes["same_retained_values_sibling"]["count"] == 0
                    and outcomes["original_lives_with_changed_retained_32"]["count"] == 1 and outcomes["original_erased"]["count"] == 0,
                    "A surviving complete original with a different held 32 was mistaken for a fixed-reading sibling")
            require(proof["holder_fates_requiring_changed_32"][category]["count"] == 1, "The exact changed-32 holder fate differs")
        receipts[category] = {"earlier_laws": extras, "new_law": written, "signed": result}
    return {"scope": "Planted exact relations for cohort semantics", "shared_initial_laws": lower, "axes": target, "cases": receipts}


if __name__ == "__main__":
    earlier = known_parent()
    controlled = changed_32_example()
    proof = {"fixed_archived_parent": earlier, "retained_grown_distinction_false_positive": controlled}
    (HERE / "calibration.json").write_text(json.dumps(proof, indent=2) + "\n")
    print(f"Verified archived 51 after {earlier['original_prefix_raw_count']} raw draws and all three signed changed-32 possibilities")
