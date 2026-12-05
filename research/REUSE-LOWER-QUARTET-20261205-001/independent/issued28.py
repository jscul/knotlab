"""Verify every sealed B368 gate, reading, restored state and paid counterpart."""

import argparse
from collections import Counter
from itertools import combinations, product
import json
import sys

from domain28 import complete_census, physical_witness
from paid28 import C, NEUTRAL, OLD_MASK, PRIVATE_Q, R, P, T, UPPER_PAYER, arm_setup, compare, funding, grown_context, lift, recipe
from physical28 import (LOWER, LOWER_INDEX, OLD_LOST, PARENT_SEAL, PARENT_STAGE_SHA, PREVIOUS, Q, SOURCE, WORDS, Project,
                        baseline, canonical, complete, cuts, digest, mask, obeys, offer_menu, read_at, require, verify_parent_to_offer, word)
from replay28 import SCOPE, scan
from survival28 import read_case

sys.path.insert(0, str(PREVIOUS))
from reconcile import native_check, validate_paid_step
sys.path.pop(0)


FAMILY = f"{SCOPE}/{SCOPE}-E001_next_use"
REGISTRATION = "afff87cf0e579acb204d6a7321a21c2cc1b8195f"
IMPLEMENTATION = "563121b362159339311b8985c23aa082cc5dcb81"
SCIENCE = "8f568f215f42f27f21cfda89fc700beea1f885d2"
RESULT_SHA = "69fba7e4be77691ca6d4f00488e20b9ffa95913c887372e6e161f476481305a0"
TARGET = f"artifacts/{FAMILY}"
TRANSLATE = {"omit_source": "omit_M", "omit_starting": "omit_starting"}


def stamp(value):
    return sum(1 << int(w, 2) for w in value)


def native_offer(row):
    return {"rank": row["rank"], "knot": list(row["knot"]), "aliases": [
        {"held_pair": list(p["pair"]), "third": p["third"], "donors": [
            {"origin": d["origin"], "index": d["index"], "knot": list(d["law"])} for d in p["donors"]]} for p in row["payers"]]}


def receipts(revision, inventory):
    def load(entry):
        ref = f"{TARGET}/{entry['path']}"
        inventory[ref] = entry["sha256"]
        return read_at(revision, ref, entry["sha256"])
    return load


def shape(measured):
    missing_by_cut = []
    three = ["".join(w) for w in product("01", repeat=3)]
    for i in range(4):
        keep = {w[:i] + w[i + 1:] for w in measured}
        missing_by_cut.append([t for t in three if t not in keep])
    return {"K1": len(measured) < 16, "K2": not any(missing_by_cut), "K3": bool(measured),
            "forgotten_axis_missing_words": missing_by_cut, "is_knot": canonical(measured)}


def issued_paid_alias(pay, roster, law, base, births, skip):
    entries = [("start", i, k) for i, k in enumerate(base)] + [("birth", i, k) for i, k in enumerate(births, 1)]
    use = [entry for entry in entries if (entry[0], entry[1]) != skip]
    require(roster == tuple(row[2] for row in use), "A bare cut changes some law besides its own omitted law")
    aliases = [{"held_pair": list(p), "third": next(v for v in law if v not in p), "donors": [
        {"origin": origin, "index": i, "knot": list(k)} for origin, i, k in use if set(p) <= set(k)]}
               for p in combinations(law, 2) if any(set(p) <= set(k) for k in roster)]
    require(pay["aliases"] == aliases and pay["parent_sha256"] == digest(roster) and pay["funded"] == bool(aliases),
            "An unadorned payer alias differs from its literal raw roster")
    return {tuple(p["held_pair"]) for p in aliases}


def literal_state(record, roster, axes, value, erased=None):
    original = int(record["original_input_hex"], 16)
    state = physical_witness(record, roster, axes, value, original)
    require(erased is None or not obeys(state, (mask(erased),)), "A state allocated to one literal omission already satisfies it")
    return state


def check_loss(sealed, own, base, births, counts):
    before, law, axes = base + births, own["knot"], own["axes"]
    raw = cuts(base, births)
    labels = ("strict_both_cut_release" if own["exclusive_cuts"] == 2 else "both_cut_release_with_bypass" if own["restoring_cuts"] == 2
              else "one_cut_release" if own["restoring_cuts"] else "no_cut_release")
    require(sealed["lost_by_bin"] == own["lost"] == [sealed["word"], sealed["complement"]]
            and sealed["old_quartet_only_cuts"] == own["exclusive_cuts"]
            and sealed["old_quartet_restoring_cuts"] == own["cuts_with_a_restoration_using_old_q"]
            and sealed["restoring_cuts"] == own["restoring_cuts"] and sealed["outcome"] == labels,
            "An issued signed loss changes its joint route or exact reimposition verdict")
    for i, value in enumerate(own["lost"]):
        matching = own["literal_actual_witnesses"][value]
        pre = sealed["before_witnesses"][i]
        require(pre["bin_index"] == i, "An issued preceding witness changes complementary sectors")
        literal_state(pre, before, axes, value, erased=law)
        counts["published_lost_pre_states"] += 1
        surviving = sealed["intact_siblings"][i]
        require(surviving["bin_index"] == i and surviving["sibling_word"] == matching["sibling_word"]
                and bool(surviving["state"]) == bool(matching["surviving_sibling"]), "The surviving holder sign changes its exact local statement")
        if surviving["state"]:
            literal_state(surviving["state"], before + (law,), axes, matching["sibling_word"])
            counts["published_surviving_sibling_states"] += 1
    for key, item in own["cuts"].items():
        saved = sealed["cuts"][TRANSLATE[key]]
        roster, erased = raw[key]
        require(saved["both_restored"] == item["restores"] and saved["both_restore_only_through_Q"] == item["exclusive_old_q"]
                and tuple(saved["omitted_knot"]) == erased, "A reported physical cut changes the omitted law or eligibility")
        for sign in saved["signs"]:
            value = sign["reading_word"]
            independent = item["by_word"][value]
            require(sign["compatible_old_excluded_word"] == independent["compatible_missing_q"]
                    and sign["restores"] == independent["restores"] and sign["restores_via_old_quartet"] == independent["restores_via_old_q"]
                    and sign["still_possible_with_Q_reimposed"] == independent["reimposition_bypass"],
                    "The explicit clauses of old Q do not match the submitted signed return")
            counts["signed_cut_cases_checked"] += 1
            for key, claim in (("restored", sign["restores"]), ("via_old_quartet", sign["restores_via_old_quartet"]),
                               ("bypass", sign["still_possible_with_Q_reimposed"])):
                require(bool(sign[key]) == claim, "An issued restoration, via-Q witness, or allowed-Q bypass is missing")
                if claim:
                    state = literal_state(sign[key], roster + (law,), axes, value, erased=erased)
                    require(key == "restored" or (word(state, Q) in OLD_LOST) == (key == "via_old_quartet"),
                            "A full-state restoration has an incorrectly reported older Q word")
                    counts["published_cut_witnesses"] += 1
    return labels


def check_readings(issued, own, cases, base, births, counts):
    before, law, rank = base + births, own["knot"], own["rank"]
    require(issued["rank"] == issued["arm_rank"] == rank and tuple(issued["knot"]) == law
            and issued["parent_sha256"] == digest(before) and issued["complete_stage_sha256"] == digest(before + (law,)),
            "One lawful rank uses different complete raw rosters")
    cohort = Counter()
    raw_cut = cuts(base, births)
    closed = issued["funding"]
    common = [issued_paid_alias(closed["actual"], before, law, base, births, None)]
    for key, (stage, _) in raw_cut.items():
        skipped = ("birth", 27) if key == "omit_source" else ("start", LOWER_INDEX)
        common.append(issued_paid_alias(closed[TRANSLATE[key]], stage, law, base, births, skipped))
    require(closed["common_pairs"] == [list(x) for x in sorted(set.intersection(*common))], "The bare physical payer intersection differs")
    for row, local in zip(issued["readings"], own["readings"], strict=True):
        axes, slot, holder = local["axes"], local["replaced_slot"], local["holder"]
        initial, final = local["before"], local["after"]
        new = [w for w in initial if w not in final]
        new_knot = not canonical(initial) and canonical(final)
        require(row["holder"] == holder and row["replaced_slot"] == slot and row["replaced_name"] == Q[slot]
                and tuple(row["axes"]) == axes and row["retained_axes"] == list(Q[:slot] + Q[slot + 1:])
                and row["offer_contains_holder"] == (holder in law)
                and row["before_words"] == initial and row["after_words"] == final and row["newly_lost_words"] == new
                and row["before_mask"] == stamp(initial) and row["after_mask"] == stamp(final)
                and row["before_free"] == (len(initial) == 16) and row["before_is_knot"] == canonical(initial)
                and row["after_is_knot"] == canonical(final) and row["new_canonical_knot"] == new_knot
                and row["before_shape"] == shape(initial) and row["after_shape"] == shape(final), "An issued axis or exact reading shape differs")
        cohort["readings"] += 1
        cohort["readings_with_new_losses" if new else "unchanged_readings"] += 1
        cohort["before_free_readings"] += len(initial) == 16
        cohort["after_canonical_readings"] += canonical(final)
        cohort["new_canonical_knots"] += new_knot
        observed = [s for s in cases if s["reading_index"] == local["reading_index"]]
        for s, independent_loss in zip(row["losses"], observed, strict=True):
            label = check_loss(s, independent_loss, base, births, counts)
            cohort["newly_lost_word_pairs"] += 1
            cohort["new_canonical_knot_loss_pairs" if new_knot else "other_loss_pairs"] += 1
            cohort[label] += 1
            if label == "strict_both_cut_release":
                cohort["strict_new_canonical_word_pairs" if new_knot else "strict_other_word_pairs"] += 1
    require([((r["holder"], r["replaced_slot"]), r["word"]) for r in issued["candidates"]]
            == [((r["holder"], r["replaced_slot"]), r["lost"][0]) for r in cases if r["strict_raw_nominee"]]
            and all(cohort[k] == n for k, n in issued["counts"].items()), "A reached raw-candidate order or aggregate classification differs")
    with Project(before) as pre, Project(before + (law,)) as post:
        for phase, query in (("before", pre), ("after", post)):
            values = tuple("".join(w) for w in product("01", repeat=3))
            require(issued["actual_offer_words"][phase] == list(query.table(law, values)), "The actual literal offered tuple changes its exact table")
    return cohort


def check_payment_row(printed, local, source):
    law, pair, fresh = local["offer"], local["paid_pair"], local["introduced"] != []
    require(tuple(printed["held_pair"]) == pair and printed["fresh"] == fresh and printed["passes"] == local["passes"]
            and printed["third"] == next(v for v in law if v not in pair) and printed["next_name"] == max(x for k in source for x in k) + 1
            and printed["donors"] == [{"index": d["position"], "law": list(d["knot"])} for d in local["donors"]],
            "A paid stage names a different third distinction or native funding roster")


def gate_step(stage, law, pair, fresh, row, bank, used):
    local = funding(stage, law, pair, fresh)
    check_payment_row(row["payment"], local, stage)
    models = validate_paid_step(stage, law, pair, fresh, local, row, bank)
    used.add(row["gate_key"])
    return models


def verify_setup(issued, base, births, counts):
    check = issued["baseline"]
    fresh_steps = recipe(T, C)
    whole = base + births
    lower_stage, old_chronology = grown_context(base, births)
    own_stages, _ = arm_setup(base, births)
    chronology = check["reduced_chronology"]
    differences = [{"birth": r["original_birth"], "knot": list(r["law"]), "previous_payer": list(r["original_pair"]),
                    "alternative_payers": [list(p) for p in r["payers"]]} for r in old_chronology["reached_rows"][:-1]
                   if not r["original_pair_still_held"]]
    require(chronology["retained_gates_pass"] and chronology["chronological_with_available_payers"]
            and chronology["pre_sponsor_stage_sha256"] == digest(lower_stage)
            and chronology["different_historical_payments"] == differences and chronology["final_real_payer"] == list(UPPER_PAYER)
            and chronology["final_real_donors"] == [{"index": i, "origin": "birth", "knot": list(k)} for i, k in enumerate(births[:26], 1)
                                                    if set(UPPER_PAYER) <= set(k)], "The inherited compensated history changes the earlier payments or birth numbering")
    counts["reduced_setup_historical_gate_checks"] = 27
    require(check["common_starting_donor_deleted_index"] == LOWER_INDEX
            and check["earlier_source"] == "research/TWO-HIDDEN-LOWER-20261205-001/control_replay.json"
            and check["retained_partner"] == T and check["original_companion"] == C
            and check["private_names"] == [R, P, PRIVATE_Q] and check["private_pair"] == [P, PRIVATE_Q],
            "The fixed paid setup changes a genuine source or fresh distinction")
    bank = issued["gate_proofs"]
    steps = check["paid_steps"]
    used = set()
    counts["fixed_paid_bank_models"] += gate_step(lower_stage, LOWER, UPPER_PAYER, False, steps["D_repayment"], bank, used)
    options = {"D_omitted": lower_stage, "D_repaid": lower_stage + (LOWER,)}
    for label, rows in steps["sponsors"].items():
        stage = options[label]
        for (law, pair, fresh), row in zip(fresh_steps, rows, strict=True):
            counts["fixed_paid_bank_models"] += gate_step(stage, law, pair, fresh, row, bank, used)
            stage += (law,)
        options[label] = stage
    controls = {"paid_actual": ("D_repaid", SOURCE, UPPER_PAYER, "sponsored_actual"),
                "paid_omit_M": ("D_repaid", NEUTRAL, (27, PRIVATE_Q), "sponsored_omit_source"),
                "paid_omit_starting": ("D_omitted", SOURCE, UPPER_PAYER, "sponsored_omit_starting")}
    stages = {"actual": whole, **{TRANSLATE[k]: v[0] for k, v in cuts(base, births).items()}}
    for name, (before_key, law, pair, local_arm) in controls.items():
        stage = options[before_key]
        counts["fixed_paid_bank_models"] += gate_step(stage, law, pair, False, steps["switches"][name], bank, used)
        stages[name] = stage + (law,)
        require(stages[name] == own_stages[local_arm], "Independent and issued paid schedules reach different literal ordered rosters")
    require(set(issued["fixed_source_gate_keys"]) == used and len(used) == 12, "The baseline comparison has an omitted or extra unpinned gate certificate")
    counts["fixed_paid_positive_gates"] = len(used)
    private_masks = tuple(mask(k) for k, _, _ in fresh_steps)
    for row, real in zip(check["local_complete_extension_table"], product(range(2), repeat=3), strict=True):
        raw = sum(bit << v for bit, v in zip(real, (T, C, 27), strict=True))
        possible = []
        after_substitution = []
        for r, p, q in product(range(2), repeat=3):
            model = raw | (r << R) | (p << P) | (q << PRIVATE_Q)
            if obeys(model, private_masks):
                possible.append([r, p, q])
                if obeys(model, (mask(NEUTRAL),)):
                    after_substitution.append([r, p, q])
        extension = [1 - real[1], real[2], 1 - real[2]]
        require(row["real_t_c_27"] == list(real) and row["private_before"] == possible
                and row["private_after"] == after_substitution and row["one_extension"] == extension and extension in after_substitution
                and row["independent_q_lifts"] == [[1 - real[1], 1 - q, q] for q in (0, 1)],
                "The exact emitted local control extension table changes its private assignments")
        counts["universal_local_extension_rows"] += 1
    for name, values in check["initial_old_quartet_tables"].items():
        with Project(stages[name]) as check_q:
            require([w for w, s in values.items() if s] == list(check_q.table(Q)), "The setup changes an original source word")
        for w, state in values.items():
            if state:
                complete(state, stages[name], Q, w)
                counts["issued_initial_source_table_witnesses"] += 1
    return stages, bank, used


def sign_checks(control, stages, winner, counts):
    law, axes = winner["knot"], winner["axes"]
    signed = winner["lost"]
    for phase, matrix in control["tables"].items():
        extra = (law,) if phase == "after" else ()
        for name, row in matrix.items():
            stage = stages[name] + extra
            with Project(stage) as query:
                want = list(query.table(axes))
            require([w for w, model in row.items() if model] == want and list(row) == list(WORDS),
                    "A paid or bare final-word table changes an exact projected state")
            for value, certificate in row.items():
                if certificate:
                    complete(certificate, stage, axes, value)
                    counts["issued_full_paid_or_bare_table_witnesses"] += 1
                counts["issued_full_paid_or_bare_signed_cells"] += 1
    for phase, matrix in control["all_positive_table_witness_lifts"].items():
        extra = (law,) if phase == "after" else ()
        for dest, row in matrix.items():
            raw_key = dest.removeprefix("paid_")
            raw = {w: int(state, 16) for w, state in control["tables"][phase][raw_key].items() if state}
            require(set(raw) == set(row), "A projected positive bare witness has no paid lift")
            for value, certificate in row.items():
                visible = complete(certificate, stages[dest] + extra, axes, value)
                require(visible & OLD_MASK == raw[value] and visible == lift(raw[value], C, 1 - (raw[value] >> 27 & 1)),
                        "The constructive private lift changes a complete real state or fresh prescription")
                counts["certified_bare_to_paid_full_state_lifts"] += 1
    from physical28 import BLOCK_OLD
    for label, expected in control["Q_only_after_in_every_cut"].items():
        with Project(stages[label] + (law,), BLOCK_OLD) as query:
            require(expected == dict.fromkeys(signed) and all(query.obtain(axes, w) is None for w in signed),
                    "Exact reimposition of just Q lets a signed word return in a bare or paid cut")
    for label, by_word in control["fixed_real_switches"].items():
        on_stage = stages["paid_actual"] + (law,)
        off_stage = stages[f"paid_{label}"] + (law,)
        for value, row in by_word.items():
            raw = complete(row["real"], stages[label] + (law,), axes, value)
            erased = tuple(row["omitted_knot"])
            require(erased == (LOWER if label == "omit_starting" else SOURCE)
                    and word(raw, erased) == row["erased_knot_values"] and len(set(row["erased_knot_values"])) == 1
                    and word(raw, Q) == row["old_quartet"] and row["old_quartet"] in OLD_LOST,
                    "A paid control mismatches the full old assignment in the recorded cut")
            for key, stage in (("all_private_extensions_off", off_stage), ("all_private_extensions_on", on_stage)):
                allowed = {raw | (r << R) | (p << P) | (q << PRIVATE_Q) for r, p, q in product(range(2), repeat=3)
                           if obeys(raw | (r << R) | (p << P) | (q << PRIVATE_Q), tuple(map(mask, stage)))}
                found = {complete(s, stage, axes, value) for s in row[key]}
                require(found == allowed and len(found) == len(row[key]) and bool(found) == key.endswith("off"),
                        "The issued complete private states after the same next knot differ from enumeration")
                counts["exact_fixed_real_private_continuations"] += len(found)
            require(int(row["constructive_extension"], 16) == lift(raw, C, 1 - (raw >> 27 & 1))
                    and row["constructive_extension"] in row["all_private_extensions_off"], "Published signed fixed-state witness has the wrong extension")


def check_paid(control, bank_data, winner, base, births, counts):
    stages, bank, used = verify_setup(bank_data, base, births, counts)
    common = winner["private"]["selected_common_pair"]
    law = winner["knot"]
    require(control["passes"] and control["status"] == "both_paid_switches_match"
            and control["rank"] == winner["rank"] and tuple(control["axes"]) == winner["axes"]
            and [control["word"], control["complement"]] == winner["lost"] and tuple(control["knot"]) == law
            and control["chosen_payer"] == list(common) and control["common_payers"] == list(map(list, winner["private"]["common_pairs"])),
            "The submitted paid finish changes the chosen shared pair or selected word")
    for name, events in control["payer_by_arm"].items():
        stage = stages[name]
        for pair, event in zip(combinations(law, 2), events, strict=True):
            check_payment_row(event, funding(stage, law, pair, False), stage)
            counts["paid_or_unadorned_endpoint_payment_alias_checks"] += 1
    for name, row in control["next_gate_by_arm"].items():
        counts["next_paid_bank_models"] += gate_step(stages[name], law, common, False, row, bank, used)
        counts["next_paid_positive_gates"] += 1
    require(set(bank) == used and len(used) == 16, "The paid comparison leaves a final gate bank unchecked")
    sign_checks(control, stages, winner, counts)


def reconcile(science, implementation, registration, stop, expected):
    primary = read_at(science, f"{TARGET}/result.json", expected)
    direct = scan(registration, implementation, science, FAMILY, stop, compare, expected_sha=expected)
    hashes = {f"{TARGET}/result.json": expected}
    load = receipts(science, hashes)
    start = load(primary["start"])
    base, births, old = baseline()
    menu = [native_offer(r) for r in offer_menu(base, births)[:200]]
    require(start["menu"] == menu and start["nominee_order_sha256"] == digest(menu)
            and start["parent_stage_sha256"] == PARENT_STAGE_SHA and start["source_seal"] == PARENT_SEAL
            and tuple(map(tuple, start["base"])) == base and tuple(map(tuple, start["births"])) == births
            and start["whole_menu_size"] == 790 and start["whole_menu_alias_count"] == 969 and start["paying_aliases"] == 243
            and start["source_quartet"] == list(Q) and start["source_missing"] == list(OLD_LOST)
            and start["source_allowed"] == direct["registered_old_fixture"]["known_q_tables"]["intact"], "The issued prior roster or eligible syntax differs")
    for seen, row in zip(start["readings_at_parent"], direct["baseline_readings"], strict=True):
        require(seen["holder"] == row["holder"] and seen["replaced_slot"] == row["slot"] and tuple(seen["axes"]) == row["axes"]
                and seen["before_words"] == row["allowed"] and seen["before_free"] == (len(row["allowed"]) == 16),
                "A baseline reading changes the old marks or exact joint allowed words")

    counts, measured = Counter(), Counter()
    for a, b in zip(primary["trials"], direct["physical_cases"], strict=True):
        checked = load(a["gate"])
        require(a["rank"] == b["rank"] and tuple(a["knot"]) == b["knot"] and checked["offer"] == native_offer(b)
                and a["legal"] == checked["gate"]["passes"] == b["gate"]["passes"], "A rank, held pair, or gate verdict differs")
        category, size = verify_parent_to_offer(old, b["knot"], checked["gate"])
        counts[category] += 1
        counts[category + "_size"] += size
        if a["legal"]:
            measured["lawful"] += 1
            cases = [c for c in direct["complementary_loss_cases"] if c["rank"] == b["rank"]]
            measured.update(check_readings(load(a["readings"]), b, cases, base, births, counts))
            measured["paid_controls"] += len(a["controls"])
        else:
            measured["refused"] += 1
            require(not a["controls"], "An unconditional refusal opened a paid comparison")
    require(all(measured[k] == v for k, v in primary["counts"].items()), "The issued terminal counts differ from the independent replay")

    winner, w = direct["first_paid_match"], primary["witness"]
    require(primary["stop"] == "first_verified_paid_use" and winner["rank"] == primary["last_rank"] == stop
            and w["word"] == winner["lost"][0] and w["complement"] == winner["lost"][1]
            and tuple(w["axes"]) == winner["axes"] and tuple(w["knot"]) == winner["knot"] and w["holder"] == winner["holder"]
            and w["replaced_slot"] == winner["replaced_slot"] and w["after_words"] == winner["after"]
            and w["before_words"] == winner["before"] and tuple(map(tuple, w["base"])) == base
            and tuple(map(tuple, w["births"])) == births + (winner["knot"],),
            "The sealed selected reading diverges from the independent first positive")
    check_loss(w, winner, base, births, Counter())
    control_attached = primary["trials"][-1]["controls"]
    require(len(control_attached) == 1 and not any(row["controls"] for row in primary["trials"][:-1]), "The recorded paid stop or prefix order differs")
    check_paid(load(control_attached[0]), load(primary["control_gates"]), winner, base, births, counts)
    domains = complete_census(old, winner, load(primary["original_input_diagnostic"]))
    direct["same_input_independent_twin_diagnostic"] = read_case(old, winner)
    native = native_check(winner["axes"], winner["after"])
    require(native["is_knot"] == canonical(winner["after"]), "The native K1–K3 checker reports a different final literal relation")
    return direct, domains, {"scientific_seal": science, "input_revision": registration, "implementation_seal": implementation,
                             "reached_last_rank": stop, "counts": dict(counts), "scientific_census": dict(measured),
                             "hashes": hashes, "native_four_name_knot_check": native}


if __name__ == "__main__":
    from physical28 import HERE
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--freeze", default=REGISTRATION)
    args.add_argument("--implementation", default=IMPLEMENTATION)
    args.add_argument("--seal", default=SCIENCE)
    args.add_argument("--sha256", default=RESULT_SHA)
    args.add_argument("--rank", type=int, default=130)
    flags = args.parse_args()
    evidence, original_inputs, issued = reconcile(flags.seal, flags.implementation, flags.freeze, flags.rank, flags.sha256)
    for name, data in (("physical_replay.json", evidence), ("original_domains.json", original_inputs), ("sealed_replay.json", issued)):
        (HERE / name).write_text(json.dumps(data, indent=2 if name != "physical_replay.json" else None) + "\n")
    print(json.dumps(issued["counts"], indent=2))
