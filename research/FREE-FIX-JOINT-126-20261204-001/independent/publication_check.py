"""Match the issued cohort and refused-target records to the independent exact replay."""

import argparse
from collections import Counter
import gzip
from hashlib import sha256
import json

from referee import FULL_INPUT_MASK, HOLDER, ORIGINALS, ROOT, admitted, atomic_record, exact, require, signed_twins
from verify import ARTIFACT, HERE, archive_result


COUNTERFACTUAL_ID = "FIX-JOINT-126-20261204-001"
COUNTERFACTUAL = ROOT / "artifacts" / COUNTERFACTUAL_ID / (COUNTERFACTUAL_ID + "-E001_one_birth") / "projection/word_masks.json.gz"


def issued(path):
    return json.loads(path.read_bytes())


def publication(seal, history_sha):
    history, base, full = archive_result(seal, history_sha)
    sheet = issued(ARTIFACT / "reading/summary.json")
    effects = issued(ARTIFACT / "offer_effects.json")
    require(sheet["history_sha256"] == effects["history_sha256"] == history_sha, "An explanatory publication belongs to a different sealed history")
    audits = {k: issued(HERE / (k + ".json")) for k in ("clock", "words", "offers")}
    require(all(r["terminal_sha256"] == history_sha for r in audits.values()), "The independent source digest differs from the publication")
    clock, words, offers = (audits[name]["independent"] for name in ("clock", "words", "offers"))
    counter_raw = COUNTERFACTUAL.read_bytes()
    require(sha256(counter_raw).hexdigest() == sheet["counterfactual_masks_sha256"], "The earlier counterfactual mask ledger differs")
    comparison = {row[0]: tuple(row[1:]) for row in json.loads(gzip.decompress(counter_raw))}
    ledger = []
    for word, baseline, pre, end in words["all_original_rows"]:
        require(comparison[word][0] == baseline, "The two selected before-domains do not share the same fixed input identity or mask")
        ledger.append([word, baseline, pre, end, comparison[word][1]])
    data = (ARTIFACT / "reading" / sheet["ledger"]["file"]).read_bytes()
    require(sha256(data).hexdigest() == sheet["ledger"]["sha256"] and json.loads(gzip.decompress(data)) == ledger
            and len(ledger) == sheet["ledger"]["rows"] == 826, "An issued original input identity or signed result differs")
    stages = [1476, len(full) - 1, len(full)]
    for j, birth in enumerate(stages, 1):
        stage = base + full[:birth]
        counts = Counter(row[j] for row in ledger)
        expected = {label: counts[i] for i, label in enumerate(("absent", "only_0", "only_1", "both"))}
        expected.update(feasible=len(ledger) - counts[0], original_and_holder_combinations=counts[1] + counts[2] + 2 * counts[3])
        require(expected == sheet["counts_at_each_stage"][str(birth)], "A filed full original-input denominator differs")
        global_pair = sheet["global_determination"][str(birth)]
        require(not global_pair["globally_determined"] and counts[3] > 0, "A filed later stage lacks a global opposing pair")
        signed_twins(global_pair["opposing_states_hex"], stage, HOLDER)
        require(int(global_pair["opposing_states_hex"][0], 16) & FULL_INPUT_MASK == int(global_pair["common_original_hex"], 16),
                "The globally opposing witness identifies the wrong original word")
    actual_knot = tuple(history["event_knot"])
    ports = sheet["actual_trigger"]
    mechanism = clock["trigger_port_mechanism"]
    require((ports["birth"], tuple(ports["actual_knot"]), ports["raw_before"], ports["raw_after"])
            == (len(full), actual_knot, list(mechanism["raw_before"]), list(mechanism["raw_after"])), "The actual trigger or unrestricted port words differ")
    checked_states = 0
    for phase, stage, key in (("before", base + full[:-1], "earlier_signed_tables"), ("after", base + full, "resulting_signed_tables")):
        by_original = {row["original_input_hex"]: row for row in ports["conditional_tables_and_states"]}
        for free in mechanism[key]:
            raw, sign = int(free["original_hex"], 16), free["holder_sign"]
            given = by_original[free["original_hex"]]["by_holder_sign"][str(sign)][phase]
            require(set(given["words"]) == set(given["states_by_word"]) == set(free["conditional_words"]), "An issued signed port table differs")
            for port, observation in given["states_by_word"].items():
                state = int(observation["state_hex"], 16)
                require((state & FULL_INPUT_MASK) == raw and state >> HOLDER & 1 == sign and exact.as_word(state, actual_knot) == port
                        and all(admitted(state, k) for k in stage), "An issued conditional port witness fails the raw stage")
                checked_states += 1
    refusal_types = offers["all_refused_target_effects"]
    require(effects["counts"]["rejected"] == {"both_open": refusal_types["target_first_would_stays_open"],
             "both_original_inputs_erased": refusal_types["target_first_would_erases"], "resolved_on_both_inputs": refusal_types["target_first_would_fixes"]},
            "The reported rejected fixing and erasure counts differ")
    published_targets = {r["raw_draw"]: r for r in effects["condition_changing_proposals"] if r["status"] == "rejected"}
    independent_targets = {r["raw_draw"]: r for r in offers["refused_offers_with_target_effect"]}
    require(published_targets.keys() == independent_targets.keys(), "One or more scored near-miss draws are missing or extraneous")
    for draw, item in independent_targets.items():
        reported = published_targets[draw]
        require((reported["next_birth"], reported["offer"], reported["held_pair"], reported["target_masks_after_hypothetical_addition"])
                == (item["next_birth"], item["offered_knot"], item["sampled_pair"], item["target_masks_if_admitted"]),
                "A published failed proposal's offer, native pair or signed effect differs")
    targets = {row[0]: [row[3], row[4]] for row in ledger if row[0] in ORIGINALS}
    require([targets[word] for word in ORIGINALS] == [[1, 1], [2, 2]], "The actual and earlier comparator do not resolve the same complementary signs")
    return {"history_sha256": history_sha, "all_826_word_rows_and_counterfactual_comparison_verified": True,
            "published_signed_port_model_certificates_verified": checked_states, "published_refused_target_transition_rows_verified": len(independent_targets),
            "identical_actual_and_counterfactual_masks": sum(row[3] == row[4] for row in ledger),
            "common_feasible_words_actual_and_counterfactual": sum(bool(row[3] and row[4]) for row in ledger)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seal")
    parser.add_argument("sha256")
    args = parser.parse_args()
    outcome = publication(args.seal, args.sha256)
    path = HERE / "publication_check.json"
    atomic_record(path, outcome)
    print(path)
