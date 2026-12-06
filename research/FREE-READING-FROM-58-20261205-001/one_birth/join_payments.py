"""Join the static signed filters to the independent exact-payer audit."""

from collections import Counter, defaultdict
import gzip
from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
PAYMENT = HERE.parent / "one_birth_payment" / "result.json"


def get(path):
    raw = path.read_bytes()
    value = json.loads(gzip.decompress(raw) if path.suffix == ".gz" else raw)
    return value, {"path": str(path.relative_to(HERE.parent)), "sha256": sha256(raw).hexdigest()}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def candidate_spellings(census):
    return {(record["stream"], row["before_actual_birth"], tuple(knot["knot"]), tuple(offer["held_pair"]))
            for record in census["streams"] for row in record["prebirth_orientations"]
            for knot in row["funded_unwritten_triples"] for offer in knot["payment_orientations"]}


def actual_summary(case, paid):
    return {"stream": case["stream"], "before_actual_birth": case["before_birth"], "knot": case["law"],
            "axes": case["panel"]["axes"], "lost_words": case["panel"]["lost_words"], "payment_options": paid,
            "signs": {word: {"gates": item["gates"], "counts": item["counts"]} for word, item in case["panel"]["signed"].items()}}


def exact_examples(panel):
    result = {}
    for word, sign in panel["signed"].items():
        evidence = sign["original_sets_with_complete_witnesses"]
        same_h = evidence["immediate_same_h_switched_44"]
        supporting = evidence["intact_support"]
        siblings = evidence["intact_sibling"]
        pair = min(same_h, key=lambda x: int(x, 16))
        example = min(siblings, key=lambda x: int(x, 16))
        restoration = evidence["restorations"]
        result[word] = {"fixed_original_and_h": {"original_input": pair, "omit_58_state": restoration["omit_58"][pair],
                                                  "intact_with_44_switched": same_h[pair]},
                        "same_original_sibling": {"original_input": example, "before_state": supporting[example], "after_state": siblings[example]},
                        "D_restorations": restoration["omit_D"], "J_restorations": restoration["omit_J"]}
    return result


def main():
    original, original_ref = get(HERE / "result.json")
    raw, raw_ref = get(HERE / "signed_counterfactual.json")
    detail, detail_ref = get(HERE / raw["evidence"]["file"])
    paid, paid_ref = get(PAYMENT)
    payment = paid["evidence"]
    require(raw["structural_census_sha256"] == original_ref["sha256"] and raw["evidence"]["sha256"] == detail_ref["sha256"]
            and raw["scientific_release"] == payment["release"] == original["scientific_release"], "The studies use different physical prefixes")
    expected = candidate_spellings(original)
    found = {(row["stream"], row["before_actual_birth"], tuple(row["knot"]), tuple(row["payer"])) for row in payment["options"]}
    require(len(expected) == len(payment["options"]) == 234 and found == expected, "The payment audit considered a different option set")
    options = defaultdict(list)
    for row in payment["options"]:
        options[(row["stream"], row["before_actual_birth"], tuple(row["knot"]))].append(row)
    panels = {(row["stream"], row["before_birth"], tuple(row["proposed_filter"]), tuple(panel["axes"])): panel
              for row in detail["trials"] for panel in row["panels"]}
    fully_signed, closest, statuses = [], [], Counter()
    for case in raw["summary"]["exact_cases"]:
        key = (case["stream"], case["before_birth"], tuple(case["law"]))
        paying = options[key]
        all_eleven = any(row["all_eleven"] for row in paying)
        if case["panel"]["pure_logical_pair"]:
            statuses["raw_full"] += 1
            statuses.update({mode: any(payer[mode] for payer in paying) for mode in ("physical", "governing_seven", "all_eleven")})
            if all_eleven:
                full_panel = panels[(*key, tuple(case["panel"]["axes"]))]
                fully_signed.append({**actual_summary(case, paying), "examples": exact_examples(full_panel)})
        elif all_eleven and all(item["source_compatible_before"] for item in case["panel"]["signed"].values()):
            tally = min(sum(sign["gates"].values()) for sign in case["panel"]["signed"].values())
            closest.append((tally, actual_summary(case, paying)))
    best_points = max((tally for tally, _ in closest), default=0)
    best = [case for tally, case in closest if tally == best_points]
    for case in best:
        key = (case["stream"], case["before_actual_birth"], tuple(case["knot"]), tuple(case["axes"]))
        case["exact_original_sets"] = {word: sign["original_sets_with_complete_witnesses"] for word, sign in panels[key]["signed"].items()}
    outcome = {"scientific_release": raw["scientific_release"], "source_receipts": (original_ref, raw_ref, detail_ref, paid_ref),
               "scope": "same-prefix exact signed filters joined to independent gate and actual-pair checks",
               "test_counts": {"distinct_prefix_knots": len(options), "paying_spellings": len(found),
                               "physical_gate_prefix_knots": sum(any(option["physical"] for option in rows) for rows in options.values()),
                               "governing_seven_prefix_knots": sum(any(option["governing_seven"] for option in rows) for rows in options.values()),
                               "all_eleven_prefix_knots": sum(any(option["all_eleven"] for option in rows) for rows in options.values()),
                               "full_raw_panels_with_matching_gate_status": dict(statuses),
                               "fully_qualified_spellings": sum(sum(row["all_eleven"] for row in case["payment_options"]) for case in fully_signed)},
               "all_eleven_and_full_signed": fully_signed, "all_eleven_nearest": {"count": len(best), "gates_passed_per_sign": best_points, "rows": best},
               "all_candidate_raw_offers_at_their_prefix": original["sum_by_stream"]["funded_prefix_triples_actually_offered"],
               "new_draws": 0, "new_growth_histories": 0}
    (HERE / "intersection.json").write_text(json.dumps(outcome, indent=2) + "\n")
    print(json.dumps(outcome["test_counts"], indent=2))


if __name__ == "__main__":
    main()
