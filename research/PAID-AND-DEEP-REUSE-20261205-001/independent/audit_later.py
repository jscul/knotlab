"""Verify all reached later reading tables and signed physical interventions."""

import argparse
from collections import Counter
from subprocess import check_output

from audit_inputs import ARMS, ARTIFACT, GROUPS, ROOT, descendants, free_trace, read_at, require, save
from audit_phases import FREEZE, artifact_name, assert_witness, counts_for_arms
from audit_readings import later_readings, physical_cut_rosters
from chronology370 import native_pairs
from relations370 import Project, held, word


LABELS = {"omit_M": "omit_source", "omit_starting": "omit_lower"}


def key(row):
    old = row.get("signed_loss")
    return row["birth"], row["holder"], row.get("slot", row.get("replaced_slot")), old[0] if old else row["word"]


def table_mask(allowed):
    return sum(1 << int(w, 2) for w in allowed)


def read_selected_source(history):
    data = history["decision"]
    given, introduced = data["source"], data["founder"]
    prior = ({"birth": introduced["founder_birth"], "holder": introduced["grown_name"], "erased": tuple(introduced["founder_knot"])}
             if introduced else None)
    return {"birth": given["source_birth"], "law": tuple(given["source_knot"]), "axes": tuple(given["quartet"]),
            "forbidden": given["old_excluded"], "lower_index": given["starting_index"],
            "lower_law": tuple(given["starting_knot"]), "prior_introduction": prior}


def verify_cut_receipts(issued, local, stage, erased, axes, signs, source):
    total = 0
    for row, sign in zip(issued, signs, strict=True):
        r = local["signed"][sign]
        paths = r["compatible_old_forbidden_words"]
        exact = row["word"] == sign and row["restores"] == r["possible"] and row["restores_via_old_quartet"] == bool(r["routes_through_old_forbidden_words"])
        require(exact and row["still_possible_with_Q_reimposed"] == r["possible_after_reimposing_only_old_relation"]
                and row["compatible_old_excluded_word"] == (paths[0] if paths else None), "The signed restoration or allowed-Q bypass verdict differs")
        for label, flag in (("restored", r["possible"]), ("via_old_quartet", bool(r["routes_through_old_forbidden_words"])),
                            ("bypass", r["possible_after_reimposing_only_old_relation"])):
            witness = row[label]
            require((witness is not None) == flag, "A saved signed result lacks an exact witness or invents one")
            if witness:
                assert_witness(witness, stage, axes, sign, erased, source["axes"])
                old_q = witness["old_quartet_word"]
                require(label == "restored" or (old_q in source["forbidden"]) == (label == "via_old_quartet"),
                        "A saved remedy routes through the wrong old Q sector")
                total += 1
    return total


def verify_cohort_receipts(issued, local, axes, signs, pre, post):
    total = 0
    for value, row in zip(signs, issued, strict=True):
        expected = local[value]
        sibling = expected["sibling"]
        require(row["word"] == value and row["sibling_word"] == sibling
                and row["before_lost"] == expected["inputs_before"] and row["after_sibling_on_same_original"] == expected["surviving_inputs"]
                and row["removed_originals"] == expected["erased_inputs"] and row["all_supports_survive"] == expected["all_supports_survive"],
                "A complete-original support denominator or actual survival result differs")
        paired = row["example_surviving_original"]
        require(bool(paired) == bool(expected["surviving_inputs"]), "A surviving original cohort lacks a signed diagnostic")
        if paired:
            lef = paired["before_lost"]
            rig = paired["after_sibling"]
            assert_witness(lef, pre, axes, value)
            assert_witness(rig, post, axes, sibling)
            require(int(lef["original_input_hex"], 16) == int(rig["original_input_hex"], 16), "A signed same-input witness changes an original")
            total += 2
        hidden = row["example_removed_original"]
        require(bool(hidden) == bool(expected["erased_inputs"]), "The count of erased originals has no exact saved example")
        if hidden:
            assert_witness(hidden, pre, axes, value)
            u = int(hidden["original_input_hex"], 16)
            with Project(post) as solver:
                originals = tuple(range(27))
                require(solver.obtain((), "", held(originals, word(u, originals))) is None,
                        "An erased-original witness still has an actual post-birth state")
            total += 1
    return total


def loss_outcome(loss):
    if loss["raw_two_cut_same_input"]:
        return "exact_match" if all(loss[k] for k in ("new_canonical_16_to_14", "holder_in_actual_offer", "all_survive_on_both_signs")) else "fixed_input_reuse"
    basic = [loss["signed_cuts"][c] for c in LABELS]
    if all(c["only_via_old_relation"] for c in basic):
        return "two_strict_restorations_without_fixed_input"
    if all(c["both_restore"] for c in basic):
        return "two_restorations_with_bypass"
    if any(c["both_restore"] for c in basic):
        return "one_or_more_restorations"
    return "new_loss"


def j_outcome(loss):
    cuts = loss["signed_cuts"]
    j = cuts["omit_J"]
    if not j["both_restore"]:
        return "J_does_not_restore"
    if not j["only_via_old_relation"]:
        return "J_restores_with_bypass"
    if not all(cuts[c]["only_via_old_relation"] for c in LABELS):
        return "M_or_D_not_exclusive"
    return "raw_three_cut_reuse" if loss["raw_strict_and_same_input"] else "no_same_original_input_on_each_sign"


def verify_issued_loss(given, local, founder_receipt, base, births, source):
    age, axes, signs = local["birth"], local["axes"], local["signed_loss"]
    stages = physical_cut_rosters(base, births, age, source)
    actual = base + births[:age]
    require(tuple(given["knot"]) == local["law"] and tuple(given["axes"]) == axes and key(given) == key(local)
            and given["complement"] == signs[1] and given["old_quartet"] == list(source["axes"])
            and given["old_excluded"] == source["forbidden"] and given["exact_16_to_14"] == local["new_canonical_16_to_14"]
            and given["every_supporting_original_survives"] == local["all_survive_on_both_signs"]
            and given["offer_contains_holder"] == local["holder_in_actual_offer"] and given["outcome"] == loss_outcome(local),
            "A reported lost word or raw actual-use classification differs")
    checks = Counter()
    for value, row in zip(signs, given["before_witnesses"], strict=True):
        assert_witness(row, actual[:-1], axes, value, actual[-1], source["axes"])
        checks["actual_pre_loss_states"] += 1
    checks["saved_cohort_states"] = verify_cohort_receipts(given["original_supports"], local["exact_input_cohorts"], axes, signs, actual[:-1], actual)
    for cut, label in LABELS.items():
        record, row = given["cuts"][label], local["signed_cuts"][cut]
        stage, erased = stages[cut]
        raw_index = source["lower_index"] if cut == "omit_starting" else len(base) + source["birth"] - 1
        require(record["omitted_index"] == raw_index and record["omitted_knot"] == list(erased) and record["restores_both"] == row["both_restore"]
                and record["Q_alone_excludes_both_restorations"] == row["only_via_old_relation"], "The physical cut uses a different law or different exclusive proof")
        checks["saved_M_D_states"] += verify_cut_receipts(record["signs"], row, stage, erased, axes, signs, source)
    if founder_receipt is not None:
        stage, erased = stages["omit_J"]
        prior = source["prior_introduction"]
        j = local["signed_cuts"]["omit_J"]
        require(founder_receipt["raw_status"] == j_outcome(local) and founder_receipt["J_restores_both"] == j["both_restore"]
                and founder_receipt["J_Q_exclusive"] == j["only_via_old_relation"] and founder_receipt["g"] == prior["holder"]
                and founder_receipt["founder_birth"] == prior["birth"], "The issued J receipt diverges from the third exact physical cut")
        checks["saved_J_states"] = verify_cut_receipts(founder_receipt["J_raw_signs"], j, stage, erased, axes, signs, source)
    return checks


def audit_use_rank(summary, losses, base, births, arm, source_age):
    expected = [r for r in losses if r["raw_two_cut_same_input"]]
    declared_winner = None
    chosen = 0
    for issued, independent in zip(summary["uses"], expected, strict=True):
        use = issued["use"]
        require(key(use) == key(independent) and use["outcome"] == loss_outcome(independent),
                "The paid-use trials skip or reorder a two-cut raw survivor")
        age = independent["birth"]
        prior = base + births[:age - 1]
        for label in ("common_payer", "baseline_payer", "J_payer"):
            p = issued[label]
            require(p is None or tuple(p) in native_pairs(prior) and set(p) < set(births[age - 1]),
                    "The issued baseline, revised or shared payer is absent from the real settled prefix")
        if arm == "deep":
            require(issued["J_raw"] == j_outcome(independent) and issued["revised_paid"] is None,
                    "The independently read deep case is not the one reported to the control")
            qualifies = bool(independent["raw_strict_and_same_input"] and issued["J_paid"] and issued["common_payer"]
                             and issued["baseline_paid"] and issued["J_payer"] == issued["common_payer"] == issued["baseline_payer"])
        else:
            require(issued["J_raw"] is None and issued["J_paid"] is None, "A new ancestral test changed selection in the revised-paid sample")
            qualifies = bool(independent["raw_strong"] and issued["revised_paid"] and issued["common_payer"])
        require(issued["qualifies"] == qualifies, "The published paid decision is incompatible with the raw qualification and issued comparator flags")
        chosen += qualifies
        if qualifies and declared_winner is None:
            declared_winner = issued
    require(summary["decision"] == declared_winner, "The sealed decision is not the first qualifying later use")
    if declared_winner is None:
        require(len(births) == source_age + 96, "An enrolled physical history ends without the full registered trial")
    else:
        require(declared_winner["use"]["birth"] == len(births), "The actual RNG stream advances after the first registered positive")
    return {"candidate_receipts": len(expected), "qualifying_at_terminal": chosen, "winner": declared_winner,
            "scope": "Chronological stop and native payer on the actual law list; comparator eligibility independently verified in the payment lane."}


def group_replay(arm, group, donor, enrolled, endpoint_seal):
    term = read_at(endpoint_seal, artifact_name("later", arm, group))
    published = read_at(endpoint_seal, artifact_name("later-readings", arm, group, zipped=True))
    summary = read_at(endpoint_seal, artifact_name("summary", arm, group))
    require(published["summary"] == summary and summary["arm"] == arm and summary["group"] == group
            and summary["selected"] == enrolled["decision"] and summary["decision"] == term["decision"],
            "The coverage rollup identifies a different source or physical continuation")
    base, births, _, chronology = free_trace(arm, group, donor, term, "continuation", enrolled)
    selected = read_selected_source(enrolled)
    exact = later_readings(base, births, selected)
    later_births = len(births) - selected["birth"]
    require(summary["later_births"] == len(term["new_accepted_events"]) == len(published["readings"]) == later_births
            and summary["later_offers"] == len(term["raw"]) - len(enrolled["raw"])
            and summary["terminal_birth"] == len(births), "The report changes the later accepted or raw clock")
    require(term["new_accepted_events"] == term["accepted_events"][selected["birth"]:], "The resumed accepted offer list differs")
    all_losses = exact["all_losses"]
    indexed = {key(w): w for w in all_losses}
    require(len(indexed) == len(all_losses), "The exact loss ledger contains a duplicate position")
    j_cases = published["J"]["uses"] if arm == "deep" else []
    indexed_j = {(r["birth"], tuple(r["axes"]), r["word"]): r for r in j_cases}
    require(len(indexed_j) == len(j_cases) == (len(all_losses) if arm == "deep" else 0), "The founder interventions omit or duplicate a later lost reading")
    witnesses, independent_outcomes = Counter(), Counter()
    issued_keys = []
    for saved, measured in zip(published["readings"], exact["later_prefixes"], strict=True):
        age = measured["birth"]
        require(saved["birth"] == age and tuple(saved["knot"]) == measured["law"] and saved["fresh"] == measured["fresh"]
                and saved["offer"] == term["accepted_events"][age - 1] and len(saved["grown_holders"]) == measured["old_holder_count"],
                "A later read was attached to another actual draw or omitted a live older holder")
        for panel, raw in zip(saved["panels"], measured["readings"], strict=True):
            require(panel["holder"] == raw["holder"] and panel["replaced_slot"] == raw["slot"] and tuple(panel["axes"]) == raw["axes"]
                    and panel["before_mask"] == table_mask(raw["before"]) and panel["after_mask"] == table_mask(raw["after"])
                    and panel["lost_word_count"] == 2 * len(raw["newly_lost_representatives"]),
                    "The exact updated four-name read or its lexicographic order differs")
        for got in saved["losses"]:
            item = indexed[key(got)]
            tag = (age, item["axes"], item["signed_loss"][0])
            j = indexed_j[tag] if arm == "deep" else None
            witnesses.update(verify_issued_loss(got, item, j, base, births, selected))
            independent_outcomes[loss_outcome(item)] += 1
            issued_keys.append(key(item))
    require(issued_keys == list(indexed), "The physical loss-pair census is incomplete or misordered")
    j_comp = Counter(j_outcome(r) for r in all_losses) if arm == "deep" else Counter()
    require(dict(j_comp) == summary["J_checks"], "The exact aggregate for J readings differs")
    counts = exact["counts"].copy()
    require(summary["coverage"]["use_births"] == later_births and summary["coverage"].get("use_panels", 0) == counts["all_later_readings"]
            and summary["coverage"].get("use_loss_pairs", 0) == len(all_losses)
            and all(summary["coverage"].get(k, 0) == v for k, v in independent_outcomes.items()), "Published later denominator or outcome tally differs")
    rank = audit_use_rank(summary, all_losses, base, births, arm, selected["birth"])
    counts.update(independent_outcomes)
    counts.update(j_comp)
    record = {"arm": arm, "group": group, "endpoint_seal": endpoint_seal, "source": selected, "chronology": chronology,
              "counts": counts, "checks_of_issued_raw_witnesses": dict(witnesses), "physical_stop": rank,
              "all_losses": all_losses, "later_prefixes": exact["later_prefixes"]}
    result = {k: record[k] for k in ("arm", "group", "source", "counts", "physical_stop")}
    result.update(terminal_birth=len(births), later_births=later_births, later_offers=summary["later_offers"],
                  raw_outcomes=dict(independent_outcomes), deep_exactly_these_J_exclusive=[r for r in all_losses if arm == "deep" and r["signed_cuts"]["omit_J"]["only_via_old_relation"]],
                  witnesses_checked=dict(witnesses), matched_count=rank["candidate_receipts"], full_proposals=chronology["dispositions"])
    return result, record


def present_groups(endpoint, arm):
    prefix = f"{ARTIFACT}/later"
    lines = check_output(["git", "ls-tree", "-r", "--name-only", endpoint, prefix], cwd=ROOT, text=True).splitlines()
    known = {artifact_name("later", arm, group): group for group in GROUPS}
    return sorted(known[path] for path in lines if path in known)


def arm_replay(arm, donor_seal, enrollment_seal, endpoint_seal, only_group=None):
    descendants(FREEZE, donor_seal, enrollment_seal, endpoint_seal)
    require(not any(present_groups(enrollment_seal, k) for k in ARMS), "A continuation was already committed with the source selection")
    ranks = present_groups(endpoint_seal, arm)
    enrolled_groups = read_at(enrollment_seal, f"{ARTIFACT}/enrollment-summary.json")["groups"]
    qualified = sorted(row["group"] for row in enrolled_groups if row["arm"] == arm and row["selected"] is not None)
    require(ranks and ranks == qualified[:len(ranks)], "A continuation skipped an earlier enrolled group")
    if only_group is not None:
        require(only_group in ranks, "Requested a group outside the sealed tested prefix")
    flows, winners = [], []
    for i in ranks if only_group is None else [only_group]:
        require(not winners, "A fresh history was opened after the first qualifying group")
        donor = read_at(donor_seal, artifact_name("donors", arm, i))
        enrolled = read_at(enrollment_seal, artifact_name("enrollment", arm, i))
        result, raw = group_replay(arm, i, donor, enrolled, endpoint_seal)
        if result["physical_stop"]["winner"]:
            winners.append(i)
        result["complete_witness_and_table_receipt"] = save(f"later_{arm}_{i}_verified.json.gz", raw, compressed=True)
        flows.append(result)
        print(f"{arm} {i} through {result['terminal_birth']}, {result['counts']['all_later_readings']} readings", flush=True)
    if only_group is None:
        require(winners or ranks == qualified, "A continuation sample has neither a qualified stop nor exhaustion")
    return {"freeze": FREEZE, "donor_seal": donor_seal, "enrollment_seal": enrollment_seal, "endpoint_seal": endpoint_seal,
            "arm": arm, "enrolled_indices": qualified, "sealed_continuation_indices": ranks, "groups_replayed": flows,
            "independent_counts_by_arm": counts_for_arms(flows), "registered_winning_groups": winners,
            "closed_without_opening": [g for g in qualified if g not in ranks]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("arm", choices=("paid", "deep"))
    parser.add_argument("--donors", required=True)
    parser.add_argument("--enrollment", required=True)
    parser.add_argument("--terminal", required=True)
    parser.add_argument("--group", type=int, choices=GROUPS)
    args = parser.parse_args()
    output = arm_replay(args.arm, args.donors, args.enrollment, args.terminal, args.group)
    suffix = f"_{args.group}" if args.group is not None else ""
    print(save(f"later_{args.arm}{suffix}_verified.json", output))


if __name__ == "__main__":
    main()
