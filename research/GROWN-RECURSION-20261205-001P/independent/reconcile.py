"""Compare the sealed P result and independent receipts without scoring offers."""

from collections import Counter
import gzip
from hashlib import sha256
import json
from pathlib import Path
from subprocess import check_output


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PRODUCER_SEAL = "6f7b73a8246d31d251a632d5f293b42e5da0aea9"
PRODUCER_PATH = (
    "proofs/GROWN-RECURSION-20261205-001P/"
    "GROWN-RECURSION-20261205-001P-P001_original_helpers/result.json.gz"
)
SOURCE_AXES = (45, 48, 44, 46)


def need(passes, what):
    if not passes:
        raise ValueError(what)


def identity(intro, closing):
    return tuple(intro), tuple(closing)


def match_details(independent, produced, slot):
    paths = {}
    for entry in produced["opening_tables"]:
        paths[tuple(entry["intro"])] = (
            entry["preclose_word_count"], tuple(entry["missing_before"]), entry["closing_spellings"]
        )
    expected = {}
    for row in independent["details"]:
        reading = row["slots"][str(slot)]
        payer = row["payer"]
        need(paths.pop(tuple(payer)) == (reading["pre_word_count"], tuple(reading["pre_words_missing"]), row["closing_spells"]),
             f"Opening table disagrees for pair {payer}")
        for close in reading["exact_then_immediate"]:
            expected[identity(payer, close["closing"])] = close
    need(not paths, "Producer has extra opening tables")

    counts = Counter()
    for shape in ("compatible", "incompatible"):
        for row in produced[f"{shape}_exact_shapes"]:
            close = (*row["closing_partners"], 49)
            independent_close = expected.pop(identity(row["intro_payer"], close))
            signatures = independent_close["omit66"]
            words = independent_close["lost"]
            need(words == row["lost"] and sorted(independent_close["payers"]) == sorted(row["closing_payers"]),
                 f"Exact words or labelled payers disagree for {row['intro_payer']}, {close}")
            compatible = all(signatures[word]["expected_b66_word"] is not None for word in words)
            need(compatible == (shape == "compatible"), "Retained sign compatibility differs")
            if compatible:
                for word in words:
                    cut = row["source_signed_66"][word]
                    expected_cut = signatures[word]
                    need(cut["source_66_word"] == expected_cut["expected_b66_word"]
                         and cut["any_return"] == expected_cut["returns"]
                         and (cut["wrong_word_same_target"] is not None) == (expected_cut["bypass_state_hex"] is not None),
                         f"Signed returns or bypass differ for {word}")
                    counts["aligned_word_witnesses"] += cut["aligned"] is not None
            else:
                for word in words:
                    cut = row["literal_returns_on_unaligned_66_sign"][word]
                    need((cut is not None) == signatures[word]["returns"], f"Literal incompatible return differs for {word}")
            counts.update(raw_exact_shapes=1, raw_exact_spellings=len(row["closing_payers"]),
                          exact_sign_compatible_shapes=int(compatible), both_literal_returns=int(independent_close["both_return"]),
                          first_signed_cut_pass=int(independent_close["only_aligned"]))
    need(not expected, "Producer is missing an independently recorded exact path")
    return counts


def reconcile():
    sealed = check_output(["git", "show", f"{PRODUCER_SEAL}:{PRODUCER_PATH}"], cwd=ROOT)
    produced = json.loads(gzip.decompress(sealed))
    census_bytes = (HERE / "census.json.gz").read_bytes()
    crosscheck_bytes = (HERE / "crosscheck.json").read_bytes()
    census = json.loads(gzip.decompress(census_bytes))
    check = json.loads(crosscheck_bytes)
    authority, plan = produced["authority"], census["frozen_plan"]
    need((authority["design"], authority["design_path"], authority["design_sha256"])
         == (plan["commit"], plan["path"], plan["sha256"]) and produced["new_random_draws"] == census["new_draws"] == 0,
         "Design or raw draw provenance differs")
    by_digest = {case["source_stage_sha256"]: case for case in census["sources"]}
    totals = [Counter() for _ in SOURCE_AXES]
    for case in produced["cases"]:
        independent = by_digest.pop(case["stage_sha256"])
        gross = independent["totals"]
        need(case["case"] == independent["rank"] and case["actual_held_pairs"] == independent["held_pairs"]
             and case["archived_introduction_payer"] == independent["closed_intro_payer"]
             and case["archived_closing_knot"] == independent["closed_b66_knot"]
             and case["grown_intropayers"] == gross["grown_held_intro_pairs"]
             and case["physically_legal_grown_intro_pairs"] == gross["physical_fresh_introductions"],
             f"Source census disagrees at rank {case['case']}")
        need(tuple(row["retired"] for row in case["positions"]) == SOURCE_AXES, "Slot order differs")
        for slot, position in enumerate(case["positions"]):
            n = position["counts"]
            pre = independent["by_slot"][str(slot)]
            need(n["held_grown_intro_pairs"] == pre["eligible_intros"] and n["full_before"] == pre["fully_open_intros"]
                 and n["distinct_supported_closing_knots"] == gross["gross_closing_law_paths"]
                 and n["distinct_supported_closing_spellings"] == gross["gross_closing_spelling_paths"],
                 f"Offer denominator differs in source {case['case']}, slot {slot}")
            counts = match_details(independent, position, slot)
            for key in ("raw_exact_shapes", "raw_exact_spellings", "exact_sign_compatible_shapes", "first_signed_cut_pass"):
                need(counts[key] == n[key], f"Derived producer count differs for {key}")
            totals[slot].update(counts)
    need(not by_digest, "Producer lacks a sealed source")

    for slot, counts in enumerate(totals):
        raw = check["raw_slot_counts"][str(slot)]
        need(counts["raw_exact_shapes"] == raw["raw_16_to_14"]
             and counts["raw_exact_spellings"] == raw["unique_payer_labelled_paths"]
             and counts["exact_sign_compatible_shapes"] == raw["retained_supports_earlier_word"]
             and counts["both_literal_returns"] == raw["both_literal_returns"]
             and counts["aligned_word_witnesses"] == 2*raw["both_aligned_returns"]
             and counts["first_signed_cut_pass"] == raw["aligned_without_bypass"],
             f"Direct independent crosscheck disagrees for slot {slot}")
    return {"producer_seal": PRODUCER_SEAL, "producer_path": PRODUCER_PATH, "producer_sha256": sha256(sealed).hexdigest(),
            "census_sha256": sha256(census_bytes).hexdigest(), "crosscheck_sha256": sha256(crosscheck_bytes).hexdigest(),
            "matched_source_digests": len(produced["cases"]), "matched_source_slot_rows": len(produced["cases"])*len(SOURCE_AXES),
            "matched_opening_tables": sum(len(p["opening_tables"]) for c in produced["cases"] for p in c["positions"]),
            "matched_exact_slot_paths": sum(c["raw_exact_shapes"] for c in totals),
            "matched_exact_slot_spells": sum(c["raw_exact_spellings"] for c in totals),
            "rotated_distinct_path_overlap": check["rotated_distinct_path_overlap"],
            "counts": {"retire_" + str(name): totals[i] for i, name in enumerate(SOURCE_AXES)},
            "unique_two_knot_paths": check["raw_slot_counts"]["all"]["unique_two_knot_paths"],
            "unique_payer_labelled_paths": check["raw_slot_counts"]["all"]["unique_payer_labelled_paths"],
            "sat_calls_during_reconciliation": 0, "new_draws": 0}


if __name__ == "__main__":
    print(json.dumps(reconcile(), indent=2, sort_keys=True))
