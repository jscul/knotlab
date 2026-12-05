"""Replay every reached reading, payment and first registered stop."""

from collections import Counter

from actual_comparison import paid_introduction, strict_J_case
from audit_later import j_outcome, key, loss_outcome, read_selected_source, table_mask, verify_issued_loss
from audit_readings import later_readings
from canonical370 import native_check
from direct_inputs import ARTIFACT, descendants, groups_with, path, physical_history, read_at, require, write
from direct_sources import verify_baseline_choice
from paid370 import PaidSourceAudit, grow_comparison, matched_endpoint
from relations370 import stages


CUTS = {"omit_M": "M", "omit_starting": "D", "omit_J": "J"}


def physical_winner(row):
    return row["raw_strict_and_same_input"] and row["new_canonical_16_to_14"] and row["holder_in_actual_offer"] and row["all_survive_on_both_signs"]


def loss_key(row):
    if "signs" in row:
        return row["birth"], row["holder"], row["slot"], row["signs"][0]
    return key(row)


def first_payment_failures(issued, raw_baseline, neutral):
    old = issued["paid_endpoint"]["comparisons"]["baseline"]
    for label, local in raw_baseline["separate_chronologies"].items():
        age = min((x for x in (local["first_unpaid_birth"], local["first_gate_failure"]) if x is not None), default=None)
        saved = old["first_failure"].get(label)
        require(age == (saved["birth"] if saved else None), "The earliest baseline payer or gate failure differs")
    require(old["all_paid_prefixes_lawful"] == (raw_baseline["earliest_failed_paid_prefix"] is None),
            "The exact chronological baseline gate verdict differs")
    saved, exact = issued["J_first_failure"], neutral["first_failure"]
    require((saved is None) == (exact is None), "The exact-drawn comparison and reported J viability differ")
    if exact:
        require(saved["birth"] == exact["birth"] and tuple(saved["paid"]["knot"]) == exact["law"]
                and bool(saved["drawn_pair_held_in_J"]) == bool(exact["donors"]),
                "The J re-enactment crosses a different first payer or gate failure")
    return {"standard_M_D": raw_baseline["separate_chronologies"], "J": exact}


def check_loss_summary(given, raw, panel, actual_pair, md_step, md_alive, j_step):
    same_input = all(c["surviving_inputs"] for c in raw["exact_input_cohorts"].values())
    baseshared = actual_pair in md_step["common_public_pairs"]
    baseline_paid = bool(md_alive and md_step["common_public_pairs"]) if raw["raw_two_cut_same_input"] else None
    j_alive = bool(j_step and j_step["passes"])
    j_has_pair = bool(j_step["donors"]) if j_step else None
    both_paid = bool(raw["raw_strict_and_same_input"] and j_alive and baseline_paid and baseshared)
    j_raw = j_outcome(raw)
    j_status = j_raw
    if raw["raw_strict_and_same_input"]:
        if not j_alive:
            j_status = "paid_J_chronology_failed"
        elif not baseline_paid:
            j_status = "earlier_paid_arms_failed"
        elif not baseshared:
            j_status = "actual_drawn_pair_not_shared"
        else:
            j_status = "paid_three_cut_reuse"
    cuts, cohorts = raw["signed_cuts"], raw["exact_input_cohorts"]
    expected = {"birth": raw["birth"], "knot": list(raw["law"]), "axes": list(raw["axes"]), "holder": raw["holder"], "slot": raw["slot"],
                "signs": raw["signed_loss"], "before": len(panel["before"]), "after": len(panel["after"]),
                "direct": raw["holder_in_actual_offer"], "exact_16_to_14": raw["new_canonical_16_to_14"],
                "survivors_and_supports": [[cohorts[s]["surviving_inputs"], cohorts[s]["inputs_before"]] for s in raw["signed_loss"]],
                "same_input": same_input, "all_survive": raw["all_survive_on_both_signs"],
                "restore": [CUTS[x] for x, k in cuts.items() if k["both_restore"]],
                "exclusive": [CUTS[x] for x, k in cuts.items() if k["only_via_old_relation"]],
                "raw_three": raw["raw_strict_and_same_input"], "full_raw_direct": bool(physical_winner(raw)), "baseline_paid": baseline_paid,
                "J_status": j_status, "J_raw_status": j_raw, "paid_three": both_paid, "drawn_pair": list(actual_pair),
                "drawn_held_in_baseline_at_N": baseshared, "baseline_chronology": md_alive, "J_chronology": j_alive,
                "drawn_held_in_J_at_N": j_has_pair, "primary": bool(both_paid and physical_winner(raw))}
    require(given == expected, f"Loss {loss_key(given)} differs on {[k for k in expected if given.get(k) != expected[k]]}")
    return expected


def endpoint(base, births, payers, source, raw, baseline_source, expected):
    age, m = raw["birth"], source["birth"]
    measured = raw["axes"]
    proof = {"birth": age, "loss": raw["signed_loss"], "readout": measured, "same_input": raw["exact_input_cohorts"]}
    witnessed = stages(base + births[:age - 1], births[age - 1], measured)
    if raw["new_canonical_16_to_14"]:
        native = native_check(measured, witnessed["after"])
        require(native["is_knot"] and witnessed["newly_lost"] == raw["signed_loss"], "The paired loss fails the canonical four-name check")
        proof["native_finite_check"] = native
    if raw["raw_strict_and_same_input"]:
        if expected["baseline_paid"]:
            standard = grow_comparison(baseline_source, births[m:age], payers[m:age], m)
            witnesses = {k: {s: x["any_witness"] for s, x in raw["signed_cuts"][k]["signed"].items()} for k in ("omit_M", "omit_starting")}
            proof["matched_M_D"] = matched_endpoint(baseline_source, standard, measured, source["axes"], source["forbidden"], raw["signed_loss"], witnesses)
        if expected["J_chronology"]:
            j = source["prior_introduction"]["birth"]
            rechecked = paid_introduction(base, births[:age], payers[:age], j)
            proof["matched_J"] = strict_J_case(base, births[:age], payers[:age], source, raw, rechecked)
    return proof


def continuation_group(group, donor, enrollment, release):
    outcome = read_at(release, path("later", group))
    issued = read_at(release, path("later-readings", group, zipped=True))
    summary = read_at(release, path("summary", group))
    require(issued["summary"] == summary and summary["source"] == enrollment["decision"]
            and summary["group"] == group and summary["decision"] == outcome["decision"], "Readings or summary identify a different settled tape")
    base, births, payers, clock = physical_history(group, donor, outcome, "continuation", enrollment)
    source = read_selected_source(enrollment)
    m, j = source["birth"], source["prior_introduction"]["birth"]
    require(m == summary["starting_age"] and len(births) == summary["terminal_birth"]
            and len(births) - m == summary["later_births"] == len(outcome["new_accepted_events"])
            and len(outcome["raw"]) - len(enrollment["raw"]) == summary["later_draws"], "The registered continuation bounds differ from the actual tape")
    plan = PaidSourceAudit(base, births[:m], payers[:m]).first_paid(source["axes"], source["lower_index"])
    require(plan["passes"], "The selected M/D comparison is no longer lawful")
    verify_baseline_choice(enrollment["decision"]["baseline"], plan, births[m - 1])
    baseline = grow_comparison(plan, births[m:], payers[m:], m)
    neutral = paid_introduction(base, births, payers, j)
    failures = first_payment_failures(summary, baseline, neutral)
    failed = baseline["earliest_failed_paid_prefix"]
    md_index = {row["birth"]: row for row in baseline["steps"]}
    j_index = {row["birth"]: row for row in neutral["steps"] if row["role"] == "retained"}
    raw = later_readings(base, births, source)
    raw_by_key = {loss_key(row): row for row in raw["all_losses"]}
    compact = {loss_key(row): row for row in summary["losses"]}
    j_cases = {(row["birth"], tuple(row["axes"]), row["word"]): row for row in issued["J"]["uses"]}
    require(len(raw_by_key) == len(compact) == len(j_cases) == len(raw["all_losses"]) == len(summary["losses"]), "A later loss appears twice or is missing")
    counts, witnessed, cases, candidates = measure_later(issued, summary, raw, raw_by_key, compact, j_cases,
                                                           base, births, source, outcome, payers, md_index, failed, j_index, plan)
    winner = candidates[0] if candidates else None
    require(summary["decision"] == winner and (len(births) == m + 96 if winner is None else winner["birth"] == len(births)),
            "The sealed accepted sequence stops before or continues past the first primary result")
    return {"group": group, "terminal_birth": len(births), "counts": counts, "whole_physical_trace": clock,
            "witnesses_checked": witnessed, "later_readings": raw["later_prefixes"], "loss_cases": raw["all_losses"],
            "closest_three_or_direct_two_cut_cases": cases, "earliest_comparison_failures": failures, "winner": winner}


def measure_later(issued, summary, raw, raw_by_key, compact, j_cases, base, births, source, outcome, payers, md, first_md_failure, j, plan):
    witnessed, counts = Counter(), Counter(raw["counts"])
    cases, encountered, candidates = [], [], []
    for saved, measured in zip(issued["readings"], raw["later_prefixes"], strict=True):
        age = measured["birth"]
        require(saved["birth"] == age and tuple(saved["knot"]) == measured["law"] and saved["fresh"] == measured["fresh"]
                and saved["offer"] == outcome["accepted_events"][age - 1], "A projected table is attached to a different physical stage")
        panels = {}
        for have, actual in zip(saved["panels"], measured["readings"], strict=True):
            direct = actual["holder"] in measured["law"]
            require(have["holder"] == actual["holder"] and have["replaced_slot"] == actual["slot"] and tuple(have["axes"]) == actual["axes"]
                    and have["before_mask"] == table_mask(actual["before"]) and have["after_mask"] == table_mask(actual["after"])
                    and have["offer_contains_holder"] == direct and have["lost_word_count"] == 2 * len(actual["newly_lost_representatives"]),
                    "The full, independent exact later reading differs")
            panels[(actual["holder"], actual["slot"])] = actual
            counts["direct_panels"] += direct
        for loss in saved["losses"]:
            k = loss_key(loss)
            local = raw_by_key[k]
            tag = (age, local["axes"], local["signed_loss"][0])
            witnessed.update(verify_issued_loss(loss, local, j_cases[tag], base, births, source))
            observed = check_loss_summary(compact[k], local, panels[(local["holder"], local["slot"])], payers[age - 1], md[age],
                                          first_md_failure is None or age < first_md_failure, j.get(age))
            encountered.append(k)
            counts[loss_outcome(local)] += 1
            counts[f"J_outcome_{observed['J_raw_status']}"] += 1
            for label in ("raw_three", "paid_three", "full_raw_direct", "primary"):
                counts[label] += observed[label]
            if observed["primary"]:
                candidates.append(observed)
            if len(observed["exclusive"]) == 3 or observed["direct"] and len(observed["exclusive"]) >= 2:
                cases.append({"loss": observed, "witnesses": endpoint(base, births, payers, source, local, plan, observed)})
    coverage = summary["coverage"]
    require(encountered == list(raw_by_key) == list(compact) and all(coverage.get(k, 0) == counts.get(v, 0)
            for k, v in (("use_births", "accepted_births"), ("use_panels", "all_later_readings"), ("use_loss_pairs", "lost_complementary_pairs"), ("direct_panels", "direct_panels"))),
            "A complete later birth, lost word or direct-panel denominator differs")
    return dict(counts), dict(witnessed), cases, candidates


def continuity_sample(freeze, donor_seal, source_seal, outcome_seal):
    descendants(freeze, donor_seal, source_seal, outcome_seal)
    require(not groups_with(source_seal, "later"), "A continuation was already visible at source selection")
    entries = read_at(source_seal, f"{ARTIFACT}/enrollment-summary.json")["groups"]
    eligible = [r["group"] for r in entries if r.get("selected")]
    reached = groups_with(outcome_seal, "later")
    require(reached and reached == eligible[:len(reached)], "The physical continuations skip an earlier enrolled group")
    comparisons, winner = [], None
    totals = Counter()
    for group in reached:
        require(winner is None, "A new group opened after an independently qualifying stop")
        donor = read_at(donor_seal, path("donors", group))
        selected = read_at(source_seal, path("enrollment", group))
        detail = continuation_group(group, donor, selected, outcome_seal)
        receipt = write(f"later_group_{group}.json.gz", detail, compressed=True)
        totals.update(detail["counts"])
        winner = detail["winner"]
        comparisons.append({"group": group, "terminal_birth": detail["terminal_birth"],
                            "closest_physical_cases": detail["closest_three_or_direct_two_cut_cases"],
                            "earliest_comparison_failures": detail["earliest_comparison_failures"], "decision": winner,
                            "counts": detail["counts"], "whole_physical_dispositions": detail["whole_physical_trace"]["dispositions"],
                            "witnesses_checked": detail["witnesses_checked"], "detailed_receipt": receipt})
        print(f"Group {group}, {detail['counts']['all_later_readings']} readings through birth {detail['terminal_birth']}", flush=True)
    require(winner is not None or reached == eligible, "The terminal seal has neither a stopping case nor exhaustion of enrolled groups")
    return {"design": freeze, "donors": donor_seal, "enrollment": source_seal, "outcome": outcome_seal, "enrolled_groups": eligible,
            "later_groups": reached, "not_opened": [x for x in eligible if x not in reached], "counts": dict(totals),
            "groups": comparisons, "first_full_direct": winner}
