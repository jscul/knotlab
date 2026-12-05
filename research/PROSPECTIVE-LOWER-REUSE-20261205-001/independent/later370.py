"""Reproduce every recorded later reading and paid qualification from the sealed tape."""

from argparse import ArgumentParser
from collections import Counter
from gzip import compress
from hashlib import sha256
import json

from paid370 import ARMS, PaidSourceAudit, add_private_bits, aliases, choose, grow_comparison, renamed
from relations370 import HERE, Project, digest, git_bytes, held, mask, obeys, read_at, require, word
from run370 import ARTIFACT, DESIGN, DONORS, ENROLLMENT, PROGRAM, bank, chronological_record, complete, descends, reference
from science370 import OLD_MASK, ORIGINALS, replay_later


SCIENCE = "205ebdbc6c475c4e595f9eeefed7f463042c886f"


def plain(value):
    return json.loads(json.dumps(value))


def word_mask(values):
    return sum(1 << int(w, 2) for w in values)


def check_state(record, roster, q, axes, value, erased=None):
    state = complete(record["actual_state_hex"], roster, axes, value)
    require(record["reading_word"] == value and int(record["original_input_hex"], 16) == state & OLD_MASK
            and record.get("old_quartet_word", word(state, q)) == word(state, q)
            and (erased is None or not obeys(state, (mask(erased),))), "An issued signed model has the wrong word or omitted law")
    return state


def classification(case):
    count = sum(r["both_restore"] for r in case["signed_cuts"].values())
    strict = sum(r["only_via_old_relation"] for r in case["signed_cuts"].values())
    if strict == 2:
        if not case["raw_strict_and_same_input"]:
            return "two_strict_restorations_without_fixed_input"
        full = case["new_canonical_16_to_14"] and case["holder_in_actual_offer"] and case["all_survive_on_both_signs"]
        return "exact_match" if full else "fixed_input_reuse"
    return "two_restorations_with_bypass" if count == 2 else "one_or_more_restorations" if count else "new_loss"


def compare_cohort(issued, case, before, after, q, counts):
    axes = case["axes"]
    for row, value in zip(issued, case["signed_loss"], strict=True):
        here = case["exact_input_cohorts"][value]
        sibling = here["sibling"]
        require(row["word"] == value and row["sibling_word"] == sibling and row["before_lost"] == here["inputs_before"]
                and row["after_sibling_on_same_original"] == here["surviving_inputs"] and row["removed_originals"] == here["erased_inputs"]
                and row["all_supports_survive"] == here["all_supports_survive"], "The exact original-input cohort differs")
        dropped = row["example_removed_original"]
        require(bool(dropped) == bool(here["erased_inputs"]), "The issued erased-input certificate is missing")
        if dropped:
            state = check_state(dropped, before, q, axes, value)
            with Project(after) as solver:
                require(solver.obtain((), "", held(ORIGINALS, word(state, ORIGINALS))) is None,
                        "The filed erased original survives in another completion")
            counts["issued_erased_inputs_verified"] += 1
        example = row.get("example_surviving_original")
        if example:
            left = check_state(example["before_lost"], before, q, axes, value)
            right = check_state(example["after_sibling"], after, q, axes, sibling)
            require(left & OLD_MASK == right & OLD_MASK, "A filed signed pair changes its full original assignment")
            counts["issued_surviving_input_pairs_verified"] += 1
        counts["signed_complete_input_cohorts"] += 1


def signed_comparison(issued, case, source, base, births, counts):
    age, law, axes = case["birth"], case["law"], case["axes"]
    q = source["axes"]
    before, after = base + births[:age - 1], base + births[:age]
    require(issued["birth"] == age and tuple(issued["knot"]) == law and tuple(issued["axes"]) == axes
            and issued["holder"] == case["holder"] and issued["replaced_slot"] == case["slot"]
            and [issued["word"], issued["complement"]] == case["signed_loss"] and issued["outcome"] == classification(case)
            and issued["exact_16_to_14"] == case["new_canonical_16_to_14"]
            and issued["offer_contains_holder"] == case["holder_in_actual_offer"]
            and issued["every_supporting_original_survives"] == case["all_survive_on_both_signs"],
            "A signed loss changes its exact reading or causal classification")
    for witness, value in zip(issued["before_witnesses"], case["signed_loss"], strict=True):
        check_state(witness, before, q, axes, value, erased=law)
        counts["issued_before_loss_models"] += 1
    j, i = len(base) + source["birth"] - 1, source["lower_index"]
    for private, shown, index in (("omit_M", "omit_source", j), ("omit_starting", "omit_lower", i)):
        own, given = case["signed_cuts"][private], issued["cuts"][shown]
        erased = after[index]
        roster = after[:index] + after[index + 1:]
        require(tuple(given["omitted_knot"]) == erased and given["omitted_index"] == index
                and given["restores_both"] == own["both_restore"] and given["Q_alone_excludes_both_restorations"] == own["only_via_old_relation"],
                "The signed starting/source omission uses another law or outcome")
        for row, value in zip(given["signs"], case["signed_loss"], strict=True):
            local = own["signed"][value]
            require(row["word"] == value and row["restores"] == local["possible"]
                    and row["restores_via_old_quartet"] == bool(local["routes_through_old_forbidden_words"])
                    and row["still_possible_with_Q_reimposed"] == local["possible_after_reimposing_only_old_relation"]
                    and row["compatible_old_excluded_word"] == next(iter(local["compatible_old_forbidden_words"]), None),
                    "A restoration or reimposed-Q bypass differs across the two implementations")
            for k, flag in (("restored", "restores"), ("via_old_quartet", "restores_via_old_quartet"), ("bypass", "still_possible_with_Q_reimposed")):
                require(bool(row[k]) == row[flag], "A positive recorded route lacks its concrete certificate")
                if row[k]:
                    state = check_state(row[k], roster, q, axes, value, erased=erased)
                    require(k == "restored" or (word(state, q) in source["forbidden"]) == (k == "via_old_quartet"),
                            "A full restored state uses an incorrectly reported old word")
                    counts["issued_signed_cut_witnesses"] += 1
            counts["issued_signed_cut_cells"] += 1
    compare_cohort(issued["original_supports"], case, before, after, q, counts)


def compare_readings(printed, own, source, base, births, counts):
    categories = Counter()
    for row, expected in zip(printed["readings"], own["later_prefixes"], strict=True):
        age = expected["birth"]
        require(row["birth"] == age and tuple(row["knot"]) == expected["law"] and row["fresh"] == expected["fresh"]
                and len(row["grown_holders"]) == expected["historical_holder_count"], "The exact later reading is attached to the wrong stage")
        for recorded, local in zip(row["panels"], expected["readings"], strict=True):
            require(recorded["holder"] == local["holder"] and recorded["replaced_slot"] == local["slot"]
                    and tuple(recorded["axes"]) == local["axes"] and recorded["before_mask"] == word_mask(local["before"])
                    and recorded["after_mask"] == word_mask(local["after"]) and recorded["lost_word_count"] == 2 * len(local["newly_lost_representatives"]),
                    "A submitted before or after word mask differs on a reached 4-name reading")
            counts["exact_before_after_panel_pairs"] += 1
        cases = [r for r in own["all_losses"] if r["birth"] == age]
        for saved, case in zip(row["losses"], cases, strict=True):
            signed_comparison(saved, case, source, base, births, counts)
            categories[classification(case)] += 1
    aggregate = printed["summary"]["counts"]
    require(aggregate["use_panels"] == own["counts"]["all_later_readings"]
            and aggregate["use_loss_pairs"] == sum(categories.values())
            and aggregate["exact_matches"] == categories["exact_match"]
            and all(aggregate.get(k, 0) == v for k, v in categories.items()), "Aggregate issued losses or exact/partial distinctions differ")
    return categories


def view_payer(row, before, law, width, recorded):
    paid = aliases(before, law, width)
    expected = [{"held_pair": list(p), "third": next(v for v in law if v not in p),
                 "donors": [{"index": i, "knot": list(before[i])} for i in indexes]} for p, indexes in paid.items()]
    require(row["aliases"] == expected and row["chosen"] == plain(choose(paid, recorded)) and row["original_pair_retained"] == (recorded in paid)
            and row["width_before"] == width and row["fresh"] == (max(law) == width) and row["passes"] == bool(paid),
            "A bare or paid suffix payer changes an earlier donor or renames a genuine distinction")


def compare_payers(issued, source, exact, counts):
    raw = dict(source["paid"]["bare_rosters"])
    paid = dict(source["paid"]["paid_rosters"])
    initial = dict(paid)
    width = first = source["paid"]["selected"]["private_names"][0]
    for row, own in zip(issued, exact["steps"], strict=True):
        law, private, drawn = own["real_law"], own["paid_law"], own["drawn_pair"]
        require(row["birth"] == own["birth"] and tuple(row["knot"]) == law and tuple(row["mapped_knot"]) == private
                and tuple(row["physical_drawn_payer"]) == drawn and row["common_public_pairs"] == plain(own["common_public_pairs"]),
                "A real suffix offer or its common physical paying pair differs")
        for name in ARMS:
            view_payer(row["physical"][name], raw[name], law, width, drawn)
            view_payer(row["paid"][name], paid[name], private, width + 3, renamed(drawn, first))
            raw[name] += (law,)
            paid[name] += (private,)
            counts["bare_or_paid_payment_contexts_checked"] += 2
        width += int(max(law) == width)
    return initial


def gate_coverage(issued, exact, initial, suffix, source, proofs, counts):
    alias_start = source["paid"]["selected"]["private_names"][0]
    mapped = tuple(renamed(law, alias_start) for law in suffix)
    for arm, saved in issued.items():
        local = exact["separate_chronologies"][arm]
        first_fail = saved.get("first_gate_failure", {}).get("birth")
        require(saved["first_unpaid_birth"] == local["first_unpaid_birth"] and first_fail == local["first_gate_failure"]
                and saved["prefixes_pass"] == local["terminal_gate"]["passes"], "A paid chronology changes its earliest unpaid or gate-illegal birth")
        checks = [(initial[arm] + mapped, saved["endpoint_gate"])]
        if first_fail:
            offset = first_fail - source["birth"]
            checks.extend(((initial[arm] + mapped[:offset - 1], saved["first_gate_failure"]["previous"]),
                           (initial[arm] + mapped[:offset], saved["first_gate_failure"]["failed"])))
        for roster, document in checks:
            canonical = tuple(sorted(roster))
            key = digest(canonical)
            require(document["ordered_stage_sha256"] == digest(roster) and document["gate_key"] == key,
                    "A paid endpoint certificate refers to a different exact roster")
            certificate = proofs[key]
            require(certificate["passes"] == document["passes"], "A paid proof mismatches its own verdict")
            if certificate["passes"]:
                counts["paid_endpoint_gate_bank_witnesses"] += bank(canonical, certificate)
                counts["paid_endpoint_gate_banks"] += 1
            else:
                query, value = tuple(certificate["missing_triple"]), certificate["missing_word"]
                require(query not in canonical or len(set(value)) == 2, "A reported missing word falls outside the whole-stage gate")
                with Project(canonical) as stage:
                    require(stage.obtain(query, value) is None, "A reported paid refusal is satisfiable on its exact law roster")
                counts["paid_endpoint_gate_refusals"] += 1


def paid_word_controls(issued, case, source, counts):
    setup = source["paid"]["selected"]
    w = setup["private_names"][0]
    axes, shifted = case["axes"], renamed(case["axes"], w)
    result = case["paid_comparison"]
    for phase, matrix in issued["tables"].items():
        for arm, panel in matrix.items():
            real, private = result["terminal_raw_rosters"][arm], result["terminal_paid_rosters"][arm]
            if phase == "before":
                real, private = real[:-1], private[:-1]
            exact = case["paid_matched_tables_and_states"]["all_matched_tables"][arm]["pre" if phase == "before" else "post"]
            require([bits for bits, value in panel["real"].items() if value] == exact
                    and [bits for bits, value in panel["paid"].items() if value] == exact, "A paid target word table disagrees")
            for bits in exact:
                raw = complete(panel["real"][bits], real, axes, bits)
                complete(panel["paid"][bits], private, shifted, bits)
                private_witness = complete(panel["real_states_lifted"][bits], private, shifted, bits)
                require(private_witness == add_private_bits(raw, setup["c"], setup["h"], w), "An issued whole-state lift changes a real value")
                counts["issued_same_raw_paid_word_witnesses"] += 1
            if phase == "after" and arm != "actual":
                require(panel["real_with_Q"] == panel["paid_with_Q"] == dict.fromkeys(case["signed_loss"]), "A published paid Q-only reinstatement admits a target word")
    for arm, rows in issued["signed_complete_states"].items():
        raw_roster = result["terminal_raw_rosters"][arm]
        paid_roster = result["terminal_paid_rosters"][arm]
        intact = result["terminal_paid_rosters"]["actual"]
        erased = source["law"] if arm == "omit_M" else source["lower_law"]
        for bits, row in rows.items():
            raw = complete(row["real"], raw_roster, axes, bits)
            require(word(raw, erased) == row["erased_word"] and len(set(row["erased_word"])) == 1
                    and word(raw, source["axes"]) == row["old_quartet"] and row["old_quartet"] in source["forbidden"],
                    "The complete signed paid witness does not violate precisely its erased old context")
            moved = (raw & ((1 << w) - 1)) | ((raw >> w) << (w + 3))
            for key, stage in (("extensions_off", paid_roster), ("extensions_on", intact)):
                model_set = {moved | (p << w) for p in range(8) if obeys(moved | (p << w), tuple(map(mask, stage)))}
                saved = {complete(s, stage, shifted, bits) for s in row[key]}
                require(saved == model_set and bool(saved) == key.endswith("off"), "Private full-state membership differs on a fixed signed restoration")
                counts["exact_signed_private_extensions"] += len(saved)


def one_group(group, science, counts):
    donor = read_at(DONORS, f"{ARTIFACT}/donors/group-{group}.json")
    base = tuple(map(tuple, donor["base"]))
    enrollment = read_at(ENROLLMENT, f"{ARTIFACT}/enrollment/group-{group}.json")
    physical = read_at(science, f"{ARTIFACT}/later/group-{group}.json")
    require(physical["enrollment_release"] == ENROLLMENT and physical["donor_seal"] == DONORS
            and reference(physical["enrollment"], ENROLLMENT, f"{ARTIFACT}/enrollment/group-{group}.json") == enrollment
            and reference(physical["donor"], DONORS, f"{ARTIFACT}/donors/group-{group}.json") == donor,
            "The later tape changes its first-phase authorization")
    ctrl = reference(physical["control"], ENROLLMENT, f"{ARTIFACT}/source-control/group-{group}.json.gz")
    births, payers, trace = chronological_record(base, physical, group, "continuation")
    age = enrollment["terminal_birth"]
    require(physical["raw"][:len(enrollment["raw"])] == enrollment["raw"] and physical["refusals"][:len(enrollment["refusals"])] == enrollment["refusals"]
            and physical["accepted_events"][:age] == enrollment["accepted_events"] and physical["new_accepted_events"] == physical["accepted_events"][age:]
            and physical["starting_accepted_position"] == age and physical["requested_absolute_cap"] == age + 96,
            "The sealed continuation altered or restarted its earlier raw stream")
    old = enrollment["decision"]
    q, idx = tuple(old["quartet"]), old["starting_index"]
    plan = PaidSourceAudit(base, births[:age], payers[:age]).first_paid(q, idx)
    require(plan["passes"] and all(plain(plan["selected"][k]) == ctrl["funded"]["selection"][k] for k in ("t", "h", "c", "sponsors", "substitute")),
            "The paid comparison changed its fixed source after the later tape")
    source = {"birth": age, "law": births[age - 1], "axes": q, "forbidden": old["old_excluded"], "lower_index": idx, "lower_law": base[idx], "paid": plan}
    replay = replay_later(base, births, payers, source, reached_complete=True)
    terminal = grow_comparison(plan, births[age:], payers[age:], age)
    published = read_at(science, f"{ARTIFACT}/later-readings/group-{group}.json.gz")
    summary = read_at(science, f"{ARTIFACT}/summary/group-{group}.json")
    require(summary == published["summary"] and (replay["first_full_repeat"] is None) == (physical["decision"] is None),
            "The sealed continuation stops differently from the independent tape")
    classes = compare_readings(published, replay, source, base, births, counts)
    receipt = published["private_receipts"]
    initial = compare_payers(receipt["accepted_suffix"], source, terminal, counts)
    gate_coverage(published["terminal_gate_coverage"]["paid_arms"], terminal, initial, births[age:], source, receipt["gate_proofs"], counts)
    cases = []
    for first, case in zip(receipt["uses"], (r for r in replay["all_losses"] if "paid_comparison" in r), strict=True):
        endpoint = case["paid_comparison"]
        use = case["birth"]
        require(first["birth"] == use and first["passes"] == endpoint["passes"] and first["signs"] == case["signed_loss"]
                and tuple(first["axes"]) == case["axes"] and first["common_public_pairs"] == plain(endpoint["steps"][-1]["common_public_pairs"]),
                "A decisive paid test differs after reproducing its exact physical chronology")
        issued_coverage = receipt["checked_endpoints"][str(use - age)]["paid_arms"]
        gate_coverage(issued_coverage, endpoint, initial, births[age:use], source, receipt["gate_proofs"], counts)
        if endpoint["passes"]:
            paid_word_controls(first, case, source, counts)
        nearest = {"birth": use, "law": case["law"], "holder": case["holder"], "axes": case["axes"], "slot": case["slot"],
                   "signed_words": case["signed_loss"], "cohorts": case["exact_input_cohorts"], "classification": classification(case),
                   "paid": endpoint["passes"], "chronology": endpoint["separate_chronologies"]}
        if endpoint["earliest_failed_paid_prefix"]:
            failed = endpoint["earliest_failed_paid_prefix"]
            nearest["first_unavailable_paid_step"] = next(s for s in endpoint["steps"] if s["birth"] == failed)
        cases.append(nearest)
    counts["later_paid_comparison_cases"] += len(cases)
    detailed = {"group": group, "history": trace, "native_source": old, "endpoint": replay, "final_paid_chronology": terminal}
    compact = {"group": group, "physical_draws": trace["raw_draws"], "physical_dispositions": trace["dispositions"], "counts": replay["counts"],
               "classifications": dict(classes), "terminal_paid_chronologies": terminal["separate_chronologies"], "paid_or_attempted_cases": cases}
    return detailed, compact


def reconcile(science):
    descends(science, ENROLLMENT)
    primary = read_at(science, f"{ARTIFACT}/result.json")
    require(primary["design"] == DESIGN and primary["implementation"] == PROGRAM and primary["donor_seal"] == DONORS
            and primary["enrollment_seal"] == ENROLLMENT, "The terminal summary changes a registered boundary")
    groups = []
    coverage = Counter()
    for group in range(8):
        details, summary = one_group(group, science, coverage)
        groups.append(summary)
        payload = (json.dumps(details, separators=(",", ":")) + "\n").encode()
        filename = f"later-group-{group}.json.gz"
        compressed = compress(payload, compresslevel=6, mtime=0)
        (HERE / filename).write_bytes(compressed)
        summary["receipt"] = {"file": filename, "sha256": sha256(compressed).hexdigest()}
        print(f"group {group}: {summary['physical_draws']} raw draws, {summary['counts']['all_later_readings']} views, {len(summary['paid_or_attempted_cases'])} paid tests", flush=True)
    require(primary["counts"]["use_panels"] == coverage["exact_before_after_panel_pairs"]
            and primary["counts"]["use_loss_pairs"] == sum(g["counts"]["lost_complementary_pairs"] for g in groups)
            and primary["counts"]["use_candidates"] == coverage["later_paid_comparison_cases"], "The terminal inspected population differs")
    return {"science_seal": science, "result_sha256": sha256(git_bytes(science, f"{ARTIFACT}/result.json")).hexdigest(),
            "design": DESIGN, "enrollment_seal": ENROLLMENT, "coverage": dict(coverage), "groups": groups}


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--seal", default=SCIENCE)
    args = parser.parse_args()
    checked = reconcile(args.seal)
    (HERE / "later_reconciled.json").write_text(json.dumps(checked, indent=2) + "\n")
    print(json.dumps(checked["coverage"], indent=2))
