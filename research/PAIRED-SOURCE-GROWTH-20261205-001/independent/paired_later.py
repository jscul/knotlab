"""Cross-check each later physical reading and its complete cut certificates."""

from collections import Counter

from paired_inputs import ARTIFACT, descendants, groups_with, path, raw_growth, read_at, require, write
from paired_reader import Project, blocked, cut_rosters, literal_state, read_after_repeat
from audit_later import read_selected_source, table_mask, verify_cohort_receipts
from relations370 import digest, mask, obeys, word


PAID_LABELS = ("keep_M_K", "omit_M", "omit_K", "omit_M_K", "omit_D", "omit_J")
PAID_REFERENCE = {"keep_M_K": "keep_M_K", "omit_M": "omit_M", "omit_K": "keep_M_K", "omit_M_K": "omit_M"}


def compact_key(row):
    return row["birth"], row["holder"], row["slot"], (row.get("signed_lost") or row["signs"])[0]


def physical_key(age, panel, smaller):
    return age, panel["holder"], panel["slot"], smaller


def exact_liveness(base, births, source, repeated, band, steps):
    k, m = repeated["birth"], source["birth"]
    signs = source["forbidden"]
    require(len(steps) == len(births) - m and all(s["birth"] == m + i + 1 for i, s in enumerate(steps)),
            "Some post-M step is missing or repeated under a comparison")
    rows = {r["birth"]: r for r in band["rows"]}
    for step in steps:
        age = step["birth"]
        if age < k:
            require(step["double_Q_witnesses"] is None, "A later comparative read was exposed before the first K")
            continue
        local = rows[age]
        available = signs if local["both_old_Q_words_remain"] else []
        require(step["double_Q_after"] == available and step["double_Q_both_available"] == local["both_old_Q_words_remain"]
                and step["after"]["raw"]["omit_M_K"] == local["double_cut_sha256"], "The fixed double-omitted trajectory or first subsequent Q loss differs")
        stage, removed = cut_rosters(base, births, age, source, repeated)["omit_M_K"]
        for value in signs:
            witness = step["double_Q_witnesses"][value]
            require((witness is not None) == (value in available), "A claimed paired-cut source witness lacks the signed literal state")
            if witness is not None:
                model = int(witness["actual_state_hex"], 16)
                literal_state(model, stage, source["axes"], value)
                require(all(not obeys(model, (mask(law),)) for law in removed), "A recovered old word does not require both actual source omissions")
    return rows


def raw_tables(saved, base, births, source, repeated, measured, age):
    """Check every saved positive word and exclusion on both measured name lists."""
    source_q, excluded = source["axes"], source["forbidden"]
    blockers = blocked(source_q, excluded)
    checked = Counter()
    for phase, i in (("before", age - 1), ("after", age)):
        rosters = {"keep_M_K": (base + births[:i], ()), **cut_rosters(base, births, i, source, repeated)}
        for kind, (stage, _) in rosters.items():
            table = saved[phase][kind]
            with Project(stage) as any_state, Project(stage, blockers) as allowed_q:
                for target, observe in (("target", measured), ("source", source_q)):
                    row = table[target]
                    require(tuple(row["axes"]) == observe, "A saved cut table measures a different set or slot order")
                    for label, solver in (("raw", any_state), ("raw_Q_reimposed", allowed_q)):
                        outcome = list(solver.table(observe))
                        require(list(row[label]) == outcome, "A full paired omission or Q-reinstatement table differs")
                        for v, state in row[label].items():
                            decoded = int(state, 16)
                            literal_state(decoded, stage, observe, v)
                            require(label == "raw" or word(decoded, source_q) not in excluded, "A reimposed-Q witness uses an excluded original word")
                            checked["issued_saved_raw_states"] += 1
                        checked["full_physical_or_reimposed_tables"] += 1
    return checked


def compare_cut_models(issued, exact, physical, axes, q, signs, restored):
    for row, v in zip(issued, signs, strict=True):
        expected = exact["signed"][v]
        present = expected["possible"]
        require(row["word"] == v and row["restores"] == present and row["Q_bypass"] == expected["possible_after_only_Q_reimposition"],
                "A signed retained-law restoration or Q bypass differs")
        if present:
            raw = int(row["real"], 16)
            literal_state(raw, physical, axes, v)
            broken = [k for k in exact["removed_knots"] if not obeys(raw, (mask(k),))]
            require(broken and row["violated_omissions"] == list(map(list, broken)) and row["old_Q_word"] == word(raw, q), "One published restoration is not a complete signed raw state")
        if restored:
            require(row["restored_original_count"] == restored[v]["count"] and row["restored_originals"] == restored[v]["ids"],
                    "The complete original-domain identity in the restored cut differs")


def compare_physical_loss(issued, measured, base, births, source, repeated):
    age, axes = measured["birth"], measured["axes"]
    before, after = base + births[:age - 1], base + births[:age]
    signs = measured["signed_lost"]
    restored = measured["distinct_intact_and_restored_originals"]
    checked = raw_tables(issued["tables"], base, births, source, repeated, axes, age)
    for label, (physical, _) in cut_rosters(base, births, age, source, repeated).items():
        actual = {s: restored[s]["restored"][label] for s in signs} if restored is not None and label in ("omit_M_K", "omit_D", "omit_J") else None
        compare_cut_models(issued["signed_restorations"][label], measured["cuts"][label], physical, axes, source["axes"], signs, actual)
    checked["saved_original_cohort_states"] += verify_cohort_receipts(issued["original_supports"], measured["cohorts"], axes, signs, before, after)
    return checked


def paying_rows(paired, references, births, payers, source, repeated):
    """Ensure the twin never substitutes an alternate and retain all six reported statuses.

    Raw projections here do not establish the legality of private knots. The
    separate payment referee recomputes the whole private histories.
    """
    k, m = repeated["birth"], source["birth"]
    original_arm = {"keep_M_K": "actual", "omit_M": "omit_M", "omit_K": "actual", "omit_M_K": "omit_M", "omit_D": "omit_starting"}
    private_boundary = max(max(law) for law in base_from_pair(paired)) + 1
    live = {name: None for name in PAID_LABELS}
    ledger, all_drawn = {}, True
    for step, std in zip(paired["steps"], references, strict=True):
        age = step["birth"]
        actual_pair, law = payers[age - 1], births[age - 1]
        require(std["birth"] == age and tuple(step["drawn_pair"]) == actual_pair and tuple(step["knot"]) == law,
                "A comparative chronology is attached to another paid step or physical law")
        if age == k:
            live["omit_K"] = live["keep_M_K"]
            live["omit_M_K"] = live["omit_M"]
        step_pay = step["arms"]
        current_names = {name for name in PAID_LABELS if name not in ("omit_K", "omit_M_K") or age >= k}
        require(set(step_pay) == current_names, "A twin started before K or disappeared after the frozen repeat")
        used = {}
        for name, given in step_pay.items():
            skips = age == k and name in ("omit_K", "omit_M_K") and live[name] is None
            if live[name] is not None:
                require(not given["passes"] and given["stopped_at"] == live[name], "A failed private comparison resumed or changed its first failed age")
            elif name == "omit_J":
                require(given["actual_pair_used"] == given["passes"], "The J control counts an alternate as the actual payer")
                if not given["passes"]:
                    live[name] = age
            else:
                standard = std["baseline"]["arms"][original_arm[name]]["funding"]
                promised = standard["chosen"]
                require(given["reference_payer"] == promised, "The K-skipped arm took a different pair from its unmodified reference")
                if skips:
                    require(given["passes"] and given.get("skips_K"), "The counterfactual twin writes K or fails to mark the one fixed skip")
                else:
                    # The historical M/D template inserts three private identities at the source width.
                    shifted = [v if v < private_boundary else v + 3 for v in actual_pair]
                    require(given["mapped_drawn_payer"] == shifted, "The compared physical payer is renamed incorrectly")
                    aliases = [r["held_pair"] for r in given["funding"]["aliases"]]
                    held_now = promised is not None and promised in aliases
                    require(given["actual_pair_held"] == (shifted in aliases)
                            and given["actual_pair_used"] == (given["passes"] and promised == shifted)
                            and (held_now or not given["passes"]), "The paid flag claims an unavailable reserved payer")
                    if not given["passes"]:
                        live[name] = age
            used[name] = bool(given.get("actual_pair_used"))
        all_drawn &= all(used[name] or step_pay[name].get("skips_K") for name in step_pay if name in PAID_REFERENCE)
        failed = sorted(name for name in current_names if live[name] is not None)
        ledger[age] = {"paid_passes": not failed, "actual_at_N": used, "all_six_actual_at_N": len(used) == 6 and all(used.values()),
                       "all_actual_post_M": all_drawn, "failed_paid_arms": failed}
    require(ledger and paired["all_actual_post_M"] == all_drawn
            and {name: row["birth"] for name, row in paired["first_failure"].items()} == {name: age for name, age in live.items() if age is not None},
            "The final private payment flags differ from the recorded chronological first failures")
    return ledger


def base_from_pair(paired):
    return tuple(map(tuple, paired["initial_raw"]))


def exact_summary(measured, issued, payment, alive, payer):
    cuts, support = measured["cuts"], measured["cohorts"]
    source_words = list(alive["signed_witnesses"]) if alive["both_old_Q_words_remain"] else []
    singles = not any(cuts[k]["both_restore"] for k in ("omit_M", "omit_K"))
    raw_passes, full = measured["raw_exclusive_same_input"], measured["raw_full_direct"]
    primary = full and payment["paid_passes"] and payment["all_six_actual_at_N"]
    status = ("primary" if primary else "raw_full_payments_failed" if full else "strict_partial" if raw_passes
              else "double_source_no_longer_open" if not source_words else "single_source_restores" if not singles else "missing_strict_restoration")
    expected = {"birth": measured["birth"], "knot": list(measured["knot"]), "axes": list(measured["axes"]), "holder": measured["holder"],
                "slot": measured["slot"], "signs": measured["signed_lost"], "primary": primary, "direct": measured["direct"],
                "exact_16_to_14": measured["exact_16_to_14"], "same_input": measured["some_originals_survive_each_sign"],
                "all_survive": measured["all_originals_survive_each_sign"], "restoring_cuts": [k for k in cuts if cuts[k]["both_restore"]],
                "exclusive": [k for k in cuts if cuts[k]["exclusive_via_Q"]], "singles_absent": singles,
                "raw_passes": raw_passes, "full_raw": full, **payment, "double_Q_after": source_words,
                "double_Q_both_available": len(source_words) == 2,
                "survivors_and_supports": [[support[v]["surviving_inputs"], support[v]["inputs_before"]] for v in measured["signed_lost"]],
                "drawn_pair": list(payer), "status": status}
    require(issued == expected, f"Physical and comparative classification differs at {compact_key(issued)} on {[k for k in expected if issued.get(k) != expected[k]]}")
    return expected


def group_later(group, donor, enrollment, repeat, release):
    history = read_at(release, path("later", group))
    published = read_at(release, path("later-readings", group, zipped=True))
    summary = read_at(release, path("summary", group))
    base, births, payers, trace = raw_growth(group, donor, history, "continuation", repeat)
    source = read_selected_source(enrollment)
    selected = repeat["decision"]
    k, m = selected["birth"], source["birth"]
    first = {"birth": k, "knot": tuple(selected["knot"])}
    require(summary == published["summary"] and summary["decision"] == history["decision"] and summary["group"] == group
            and summary["M"] == m and summary["K"] == k and summary["end"] == len(births)
            and summary["births"] == len(births) - k and summary["draws"] == len(history["raw"]) - len(repeat["raw"])
            and history["enrollment_sha256"] == digest(enrollment) and history["repeat_decision"] == selected
            and history["repeat_birth"] == k and history["enrollment_birth"] == m, "The later stage is attached to a different M/K lock")
    raw = read_after_repeat(base, births, source, first)
    pair = published["pair"]
    require(pair["first_repeat"] == selected, "The later payment and reading recorder changed the fixed first K")
    band = raw["double_cut_Q_liveness"]
    alive = exact_liveness(base, births, source, first, band, pair["steps"])
    chronology = paying_rows(pair, published["paid"]["accepted_suffix"], births, payers, source, first)
    first_closed = band["first_subsequent_exclusion"]
    other = pair["double_Q_first_closed"]
    require((first_closed is None) == (other is None) and (other is None or first_closed["birth"] == other["birth"]
            and first_closed["physical_knot"] == tuple(other["knot"])), "The first third re-exclusion differs")
    expected = {compact_key(x): x for x in raw["losses"]}
    choices = {compact_key(x["summary"]): x for x in pair["uses"]}
    index = {compact_key(x): x for x in summary["losses"]}
    require(len(expected) == len(index) == len(choices) == len(raw["losses"]) == len(summary["losses"]),
            "A signed reading is missing, added or duplicated in the published losses")
    relevant, candidate_keys, closed = [], [], []
    checks = Counter()
    for stage, prior, raw_at_age in zip(published["readings"], published["prefixes"], raw["panels_by_age"], strict=True):
        age = raw_at_age["birth"]
        require(stage["birth"] == prior["birth"] == age and tuple(stage["knot"]) == tuple(prior["knot"]) == raw_at_age["law"]
                and prior["offer"] == stage["offer"] == history["accepted_events"][age - 1], "A later inference is scored outside its exact raw and accepted draw clock")
        for record, raw_row in zip(stage["panels"], raw_at_age["measured"], strict=True):
            require(record["holder"] == raw_row["holder"] and record["replaced_slot"] == raw_row["slot"]
                    and tuple(record["axes"]) == raw_row["axes"] and record["before_mask"] == table_mask(raw_row["before"])
                    and record["after_mask"] == table_mask(raw_row["after"]) and record["lost_word_count"] == 2 * len(raw_row["lost_representatives"]),
                    "A full reached four-name table or its chronological holder-slot order differs")
        for layout in stage["losses"]:
            token = (age, layout["holder"], layout["replaced_slot"], layout["word"])
            item = expected[token]
            proof = choices[token]
            score = exact_summary(item, proof["summary"], chronology[age], alive[age], payers[age - 1])
            compact = index[token]
            require(all(compact[x] == v for x, v in score.items()) and compact["offer"] == list(payers[age - 1])
                    and compact["before"] == len(item["before"]) and compact["after"] == len(item["after"]), "The compact verdict changes a signed table or actual payer")
            checks.update(compare_physical_loss(proof, item, base, births, source, first))
            candidate_keys.append(token)
            if score["primary"]:
                closed.append(compact)
            if score["status"] in ("primary", "raw_full_payments_failed", "strict_partial") or score["direct"] and score["singles_absent"] and "omit_M_K" in score["exclusive"]:
                relevant.append({"score": compact, "physical": item})
    require(candidate_keys == list(expected) == list(choices) == list(index)
            and summary["coverage"]["readings"] == raw["counts"]["scored_reading_panels"]
            and summary["coverage"]["direct_readings"] == raw["counts"]["direct_opportunities"], "At least one later complementary loss, ordering or direct opportunity count differs")
    winner = closed[0] if closed else None
    require(winner == history["decision"] and (len(births) == k + 96 if winner is None else winner["birth"] == len(births)),
            "The recorded physical history stops before or continues beyond the first primary result or cap")
    return {"group": group, "M": m, "K": k, "terminal_birth": len(births), "physical_chronology": trace, "counts": raw["counts"],
            "issued_physical_models_checked": dict(checks), "direct_payer_receipt": chronology, "first_reported_private_failures": pair["first_failure"],
            "first_subsequent_double_exclusion": first_closed, "best_reached_cases": relevant, "winner": winner, "raw_readings": raw}


def endpoints(freeze, donor_seal, source_seal, repeat_seal, outcome_seal):
    descendants(freeze, donor_seal, source_seal, repeat_seal, outcome_seal)
    require(not groups_with(repeat_seal, "later"), "A target stream was already opened when the first-K envelope was sealed")
    observed = groups_with(outcome_seal, "later")
    traced = read_at(repeat_seal, f"{ARTIFACT}/repeat-summary.json")["groups"]
    eligible = sorted(r["group"] for r in traced if r.get("K") is not None)
    require(observed and observed == eligible[:len(observed)], "A physical target window skipped an earlier eligible group")
    groups, totals, winner = [], Counter(), None
    for i in observed:
        require(winner is None, "A later history starts after the registered full success")
        donor = read_at(donor_seal, path("donors", i))
        enrollment = read_at(source_seal, path("enrollment", i))
        repeat = read_at(repeat_seal, path("repeat", i))
        detail = group_later(i, donor, enrollment, repeat, outcome_seal)
        totals.update(detail["counts"])
        winner = detail["winner"]
        groups.append({k: detail[k] for k in ("group", "M", "K", "terminal_birth", "counts", "first_subsequent_double_exclusion",
                                             "best_reached_cases", "first_reported_private_failures", "issued_physical_models_checked", "winner")}
                      | {"details": write(f"later_group_{i}.json.gz", detail, compressed=True)})
        print(f"Later group {i} through {detail['terminal_birth']}, {detail['counts']['scored_reading_panels']} panels", flush=True)
    require(winner is not None or observed == eligible, "The bounded sample ends before all eligible windows and lacks any registered winner")
    return {"freeze": freeze, "donors": donor_seal, "source_seal": source_seal, "repeat_seal": repeat_seal, "outcome_seal": outcome_seal,
            "eligible_K_groups": eligible, "opened_later_groups": observed, "counts": dict(totals), "groups": groups, "decision": winner}
