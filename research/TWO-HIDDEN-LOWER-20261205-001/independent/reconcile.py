"""Reconcile every sealed B366 offer, word, omission and matched control."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations, product
import json
import os
from subprocess import run
import sys

from fresh_control import Q, R, P, RAW_MASK, directions, lift, recipe
from gate_receipts import bank, complete, names, verify_parent_to_offer
from prefix_replay import FAMILY, RESULT, registered_cut_stages, replay
from visible_states import FLIP, HIDDEN, HERE, ROOT, digest, git_bytes, mask, menu, obeys, parent, read_at, require, table, word


DONOR = "artifacts/REPEAT-FREE-USE-20261204-001/REPEAT-FREE-USE-20261204-001-E001_independent_history/growth/origin.json"


def found_file(revision, hashes):
    def load(reference):
        path = f"artifacts/{FAMILY}/{reference['path']}"
        hashes[path] = reference["sha256"]
        return read_at(revision, path, reference["sha256"])
    return load


def catalogue(row):
    aliases = [{"held_pair": list(p["pair"]), "third": p["third"],
                "donors": [{"origin": k["origin"], "index": k["index"], "knot": list(k["law"])}
                           for k in p["donors"]]} for p in row["payers"]]
    return {"rank": row["rank"], "knot": list(row["knot"]), "aliases": aliases, "visible": list(row["axes"])}


def raw_state(record, roster, axes, value, erased=None):
    state = complete(record["actual_state_hex"], roster, axes, value)
    require(record["visible_word"] == value and record["hidden_word_27_30"] == word(state, HIDDEN)
            and int(record["starting_input_hex"], 16) == state & ((1 << 27) - 1)
            and (erased is None or not obeys(state, (mask(erased),))),
            "Issued signed state omits different values or fails to violate the single omitted knot")
    return state


def projection(saved, roster, axes, expected):
    require(saved["allowed"] == expected == list(saved["witnesses"])
            and saved["availability_mask"] == sum(1 << int(w, 2) for w in expected), "A sealed projected table differs")
    for value, certificate in saved["witnesses"].items():
        raw_state(certificate, roster, axes, value)
    return len(expected)


def cut(saved, exact, roster, axes, law, origin, clock):
    signed = [v for v, row in exact["states"].items() if row is not None]
    require(saved["origin"] == origin and saved["index"] == clock and tuple(saved["knot"]) == law
            and saved["restored_words"] == signed == list(saved["witnesses"])
            and saved["both_restored"] == (len(signed) == 2), "A literal single-deletion cell changes its signed verdict or law")
    for v, certificate in saved["witnesses"].items():
        raw_state(certificate, roster, axes, v, erased=law)
    return len(signed)


def funding_check(saved, entries, offer):
    source_laws = tuple(k for _, _, k in entries)
    due = [{"held_pair": list(p), "third": next(x for x in offer if x not in p),
            "donors": [{"index": i, "origin": role, "knot": list(k)} for role, i, k in entries if set(p) <= set(k)]}
           for p in combinations(offer, 2) if any(set(p) <= set(k) for k in source_laws)]
    require(due == saved["aliases"] and bool(due) == saved["funded"] and digest(source_laws) == saved["parent_sha256"],
            "A physical payer's original identity or chronology differs")


def physical_tables(independent, reported, base, births):
    findings = Counter()
    law, axes, rank = independent["knot"], independent["axes"], independent["rank"]
    before = base + births
    after = before + (law,)
    require((reported["rank"], tuple(reported["knot"]), tuple(reported["visible"])) == (rank, law, axes)
            and reported["parent_sha256"] == digest(before) and reported["complete_stage_sha256"] == digest(after),
            "A lawful rank's observations belong to another stage")
    expected = independent["visible_table"]
    findings["visible_complete_witnesses"] = projection(reported["before"], before, axes, expected["before_words"])
    findings["visible_complete_witnesses"] += projection(reported["after"], after, axes, expected["after_words"])
    a, b = (list(table(stage, law)) for stage in (before, after))
    require(reported["actual_offer_words"] == {"before": a, "after": b} and len(a) == 8 and len(b) == 6,
            "The offered ternary restriction fails its direct truth table")
    entries = [("start", i, k) for i, k in enumerate(base)] + [("birth", i, k) for i, k in enumerate(births, 1)]
    funded = reported["funding"]
    for label, j in (("actual", None), ("omit_J", 25), ("omit_L", 26)):
        funding_check(funded[label], [r for r in entries if (r[0], r[1]) != ("birth", j)], law)
    for i, saved in enumerate(funded["omit_starting"]):
        require(saved["index"] == i, "Static starting funding rows moved out of order")
        funding_check(saved, [r for r in entries if (r[0], r[1]) != ("start", i)], law)
    findings["physical_static_funding_records"] = 3 + len(base)
    nominees = []
    for saved, local in zip(reported["losses"], independent["new_pairs"], strict=True):
        actual = local["raw"]
        w = local["word"]
        require(saved["word"] == w and saved["complement"] == w.translate(FLIP)
                and saved["earlier_births_restoring"] == actual["earlier_releases"]
                and saved["starting_indices_restoring"] == actual["releasing_starts"], "The reached complementary deletion sets disagree")
        for name, i in (("omit_J", 25), ("omit_L", 26), ("omit_M", 27)):
            omitted = after[len(base) + i - 1]
            reduced = tuple(k for k in after if k != omitted)
            key = "omit_M" if i == 27 else f"omit_{i}"
            findings["single_deletion_complete_witnesses"] += cut(saved["cuts"][name], actual["actual_law_omissions"][key],
                                                                reduced, axes, omitted, "birth", i)
        for i, (cell, outcome) in enumerate(zip(saved["starting_cuts"], actual["lower_cuts"], strict=True)):
            omitted = base[i]
            findings["single_deletion_complete_witnesses"] += cut(cell, outcome, tuple(k for k in after if k != omitted),
                                                                axes, omitted, "start", i)
        findings["signed_single_deletion_cells"] += 2 * (3 + len(base))
        nominees.extend((w, e, i) for e, i in product(actual["earlier_releases"], actual["releasing_starts"]))
        has_upper, has_lower = bool(actual["earlier_releases"]), bool(actual["releasing_starts"])
        classification = "earlier_and_starting" if has_upper and has_lower else "earlier_only" if has_upper else "starting_only" if has_lower else "neither_earlier_nor_starting"
        require(saved["outcome"] == classification, "A reached word pair has an incorrect classification")
        findings[classification] += 1
        findings["lost_complementary_pairs"] += 1
        for age in (25, 26):
            findings[f"birth{age}_restored_pairs"] += age in actual["earlier_releases"]
        findings["starting_restored_word_index_pairs"] += len(actual["releasing_starts"])
    require(nominees == [(r["word"], r["earlier_birth"], r["starting_index"]) for r in reported["finalists"]]
            and len(nominees) == reported["finalist_count"]
            and all(findings[k] == count for k, count in reported["counts"].items()), "The reported paid candidate order or totals disagree")
    return findings


def signed_private_tables(selection, old, sponsors, offer, private, cuts, witnesses, axes, t, c):
    checked = 0
    for label, source in {"omit_M": old, **cuts}.items():
        baseline = source + sponsors
        for w, row in selection["signed_state_checks"][label].items():
            primary = raw_state(witnesses[label][w], source if label == "omit_M" else source + (offer,), axes, w)
            require(int(row["fixed_real"], 16) == primary and row["actual_27"] == primary >> 27 & 1
                    and row["retained_visible"] == primary >> t & 1, "Paid proof changes a single old value of the exact state")
            explicit = lift(primary, c, 1 - (primary >> 27 & 1))
            require(int(row["explicit_extension"], 16) == explicit, "The saved constructive lift is a different assignment")
            allowed = {}
            for key, stage in (("before", baseline), ("actual_M", baseline + (offer,)), ("substitute", baseline + (private,))):
                roster = tuple(map(mask, stage))
                expected = {primary | (r << R) | (p << P) | (q << Q) for r, p, q in product(range(2), repeat=3)
                            if obeys(primary | (r << R) | (p << P) | (q << Q), roster)}
                named = {complete(s, stage, axes, w) for s in row[key]}
                require(named == expected and len(named) == len(row[key]) and all(s & RAW_MASK == primary for s in named),
                        "The complete issued private extensions of a fixed raw state differ")
                allowed[key] = named
                checked += len(named)
            require(sorted({s >> Q & 1 for s in allowed["before"]}) == row["q_before"] == [0, 1]
                    and sorted({s >> Q & 1 for s in allowed["substitute"]}) == row["q_after_substitute"]
                    and explicit in allowed["substitute"] and bool(allowed["actual_M"]) == (label != "omit_M"),
                    "The substitute does not give the registered fixed-state sign switch")
    return checked


def chronology(control, independent, base, births, offer, issued_gates):
    verified = Counter()
    cases = {"intact": ("actual", None, None), "omit_earlier": ("earlier_cut", independent["earlier"], None),
             "omit_starting": ("lower_cut", None, independent["lower"])}
    mismatched_payments = []
    for label, (key, skip_birth, skip_start) in cases.items():
        own = independent["actual_vs_static_cut_chronology"][key]
        data = control["chronology"][label]
        require(data["chronological_with_alternate_payers"] == own["chronological_gate_and_some_pair_pass"]
                and data["all_original_payments_valid"] == own["all_historical_pairs_still_pay"], "The saved chronology changes its reachability")
        keep = tuple(k for i, k in enumerate(base) if i != skip_start)
        own_by_age = {r["original_birth"]: r for r in own["reached_rows"]}
        for age, row in enumerate(data["rows"]):
            expect_status = "start" if age == 0 else "omitted" if age == skip_birth else "retained"
            require(age == row["birth"] and row["status"] == expect_status
                    and row["knot"] == (list((births + (offer,))[age - 1]) if age else None), "The counterfactual reorders a literal historical knot")
            if age and row["status"] == "retained":
                actual_payment = own_by_age[age]
                paid = row["funding"]
                valid = [a["held_pair"] for a in paid["aliases"] if a["payable"]]
                require(valid == [list(p) for p in actual_payment["payers"]]
                        and paid["original_payer_legal"] == actual_payment["original_pair_still_held"]
                        and paid["recorded"]["payer"] == list(actual_payment["original_pair"]), "A retained knot changes its earliest funding")
                if not paid["original_payer_legal"]:
                    mismatched_payments.append({"arm": label, "birth": age, "possible_alternatives": valid})
                keep += (tuple(row["knot"]),)
            require(row["written_knots"] == len(keep) and row["gate"]["stage_sha256"] == digest(keep)
                    and row["gate"]["passes"] and (own_by_age[age]["passes"] if age in own_by_age else own["initial_gate"]["passes"]),
                    "A chronological gate replay does not match the recorded roster and accepted clock")
            verified["chronology_rows"] += 1
            if row["gate"]["method"] == "exact_cover":
                verified["chronology_exact_cover_states"] += bank(keep, issued_gates[row["gate"]["receipt"]]["result"])
        require(len(data["rows"]) == 28, "The stopped chronology is not complete through the saved candidate")
    return dict(verified), mismatched_payments


def compare_paid(control, independent, base, births, primary, issued_gates):
    w = independent["word"]
    axes, offer = independent["axes"], independent["offer"]
    signed_pair = [w, w.translate(FLIP)]
    earlier, lower = independent["earlier"], independent["lower"]
    old = base + births
    paid = independent["paid"]
    t, c = paid["chosen_t"], paid["chosen_c"]
    source = recipe(t, c)
    sponsors = tuple(law for law, _, _ in source)
    substitution = paid["private_replacement"]
    selected = control["selection"]
    require((t, c) == next(directions(old, offer, axes)) and len(control["attempts"]) == len(paid["attempts"]) == 1
            and control["status"] == "matched_and_decoupled" and control["passes"]
            and (control["rank"], tuple(control["knot"]), tuple(control["visible"]), control["signs"],
                 control["earlier_birth"], control["starting_index"]) == (independent["rank"], offer, axes, signed_pair, earlier, lower)
            and (selected["retained_partner"], selected["original_companion"]) == (t, c)
            and (selected["fresh_r"], selected["fresh_p"], selected["fresh_q"]) == (R, P, Q)
            and tuple(selected["actual_M"]) == offer and tuple(selected["private_M"]) == substitution
            and selected["genuinely_reused_private_pair"] == [P, Q] and selected["target_words_present_in_intact_substitution"] == signed_pair,
            "The guaranteed paid arm changes its ordered source or admitted signed words")
    schedule = (*source, (offer, paid["actual_paying_pair"], False), (substitution, (27, Q), False))
    issued_steps = control["attempts"][0]["steps"]
    old_steps = paid["attempts"][0]["trace"]
    own_banks = Counter()
    for i, ((law, pair, fresh), ours, given) in enumerate(zip(schedule, old_steps, issued_steps, strict=True)):
        prefix = old + sponsors[:min(i, 4)]
        own_banks["paid_exact_gate_states"] += validate_paid_step(prefix, law, pair, fresh, ours["funding"], given, issued_gates["private"])
        own_banks["paid_exact_gate_passes"] += 1
    require({s["gate_key"] for s in issued_steps} == set(issued_gates["private"]) == set(selected["gate_proofs"]),
            "A private gate receipt was skipped or a later one included")

    cuts = {"omit_earlier": base + births[:earlier - 1] + births[earlier:],
            "omit_starting": base[:lower] + base[lower + 1:] + births}
    for label, stage in cuts.items():
        diagnostic = selected["inner_omissions"][label]
        actual_diag = independent["static_cut_private_chronology_diagnostics"]["earlier_cut" if label == "omit_earlier" else "lower_cut"]
        erased = births[earlier - 1] if label == "omit_earlier" else base[lower]
        require(diagnostic["diagnostic_only"] and diagnostic["semantic_cut"], "The printed static-funding limitation changes its scope")
        require(selected["target_words_present_after_each_substituted_cut"][label] == signed_pair
                and selected["new_target_words_on_substituted_cut"][label] == [], "A signed target is incorrectly counted as newly released in the substitute")
        for i, ((law, pair, fresh), row, own) in enumerate(zip(schedule, diagnostic["four_sponsors_and_each_separate_final"], actual_diag, strict=True)):
            prefix = stage + sponsors[:min(i, 4)]
            require(tuple(row["law"]) == law and row["before_sha256"] == digest(prefix) and row["after_sha256"] == digest(prefix + (law,))
                    and row["names"] == names(prefix + (law,)) and tuple(row["erased_knot"]) == erased
                    and row["specified_payment"]["passes"] == own["specified_payment"]["passes"]
                    and row["all_available_pairs"] == [list(p) for p in own["all_available_payers"]]
                    and row["funded_on_some_pair"] == bool(own["all_available_payers"])
                    and row["unpinned_gate"] == own["whole_stage_gate"]["passes"] and row["inherited_intact_gate_key"] == issued_steps[i]["gate_key"],
                    "An omission-stage diagnostic changes the logical gate or the available payment")
            equal = row["both_equal_states"]
            signs = {word(complete(a, prefix + (law,)), erased) for a in equal}
            require(len(equal) == 2 and signs == {"000", "111"},
                    "An erased written knot lacks complete state witnesses for its equal values")
            own_banks["cut_diagnostic_gate_rows"] += 1
            own_banks["cut_diagnostic_equal_witnesses"] += 2
    exact_counts, alternatives = chronology(control, independent, base, births, offer, issued_gates["chronology"]["exact_gates"])
    return {**own_banks, **exact_counts, "alternate_payment_required": alternatives,
            "paid_fixed_old_state_private_witnesses": signed_private_tables(selected, old, sponsors, offer, substitution,
                                                                           cuts, primary["witnesses"], axes, t, c)}


def validate_paid_step(prefix, law, pair, fresh, independent, issued, gate_bank):
    payment = issued["payment"]
    observed = [{"index": d["position"], "law": list(d["knot"])} for d in independent["donors"]]
    key = f"{digest(prefix)}/{'-'.join(map(str, law))}"
    require(issued["gate_key"] == key and issued["before_sha256"] == digest(prefix)
            and issued["after_sha256"] == digest(prefix + (law,)) and tuple(issued["law"]) == law and issued["passes"]
            and payment["passes"] == independent["passes"] and payment["fresh"] == fresh and tuple(payment["held_pair"]) == pair
            and payment["third"] == next(v for v in law if v not in pair) and payment["donors"] == observed,
            "A private step changes its exact paid law, fresh identity, sponsor or parent")
    kind, result = verify_parent_to_offer(prefix, law, gate_bank[key])
    require(kind == "positive_model_banks", "The issued private arm fails the unpinned gate")
    return result


def native_check(axes, observed):
    known = tuple(f"v{i}" for i in axes)
    clauses = [" ".join(v if b == "0" else "-" + v for v, b in zip(known, bits, strict=True))
               for bits in map("".join, product("01", repeat=len(axes))) if bits not in observed]
    if not clauses:
        return {"is_knot": False, "allowed_count": len(observed), "all_words_allowed": True}
    response = run([sys.executable, "-B", "-m", "knotlab", "check", "--cnf", "; ".join(clauses),
                    "--loops", *known[:-1], "--contact", known[-1], "--erasure", "forgetting", "--json"],
                   cwd=ROOT, env={**os.environ, "PYTHONPATH": str(ROOT/"tools")}, capture_output=True, check=True)
    result = json.loads(response.stdout)
    position = [result["variables"].index(v) for v in known]
    require(sorted("".join(w[i] for i in position) for w in result["allowed"]) == observed,
            "The canonical checker reports a different allowed-state relation")
    return {"allowed_count": len(observed), "is_knot": result["is_knot"], "native_report": result}


def canonical_checks(independent):
    winner = independent["winner"]
    axes, visible = winner["axes"], winner["visible_table"]
    rows = [{"axes": axes, "phase": key, "is_knot": visible[f"{key}_canonical"], "words": visible[f"{key}_words"]}
            for key in ("before", "after")]
    for row in independent["endpoint_retrospective"]["proper_visible_projections"]:
        for phase in ("before", "after"):
            if row[f"{phase}_canonical"]:
                rows.append({"axes": [axes[i] for i in row["positions"]], "phase": phase,
                             "words": row[f"{phase}_words"], "is_knot": True})
    for row in rows:
        sample = native_check(row["axes"], row["words"])
        require(sample["is_knot"] == row["is_knot"], "Canonical literal test disagrees with the second path")
        row["native_checker"] = sample
    return rows


def minimal_readings(winner, base, births):
    stages = registered_cut_stages(base, births, winner["offer"], winner["lower"])
    axes = winner["axes"]
    by_stage = {name: list(table(roster, axes)) for name, roster in stages.items()}
    requirements = ("before_M_or_omit_M", f"omit_{winner['earlier']}_keeps_M", "omit_starting_keeps_M")
    qualified = []
    for width in range(1, len(axes) + 1):
        for positions in combinations(range(len(axes)), width):
            local_words = ["".join(a[i] for i in positions) for a in (winner["word"], winner["word"].translate(FLIP))]
            local_tables = {phase: sorted({"".join(a[i] for i in positions) for a in rows}) for phase, rows in by_stage.items()}
            if set(local_words).isdisjoint(local_tables["intact_after_M"]) and all(set(local_words) <= set(local_tables[p]) for p in requirements):
                if not any(set(row["positions"]) < set(positions) for row in qualified):
                    qualified.append({"positions": positions, "names": [axes[i] for i in positions],
                                      "signed_pair": local_words, "full_readings": local_tables})
    require(len(qualified) == 1 and qualified[0]["names"] == [5, 10, 15, 19],
            "The new exclusion with three erasures has a different set of minimal observed names")
    one = qualified[0]
    old = by_stage["before_M_or_omit_M"]
    post = by_stage["intact_after_M"]
    starting_factor = (0, 10, 19)
    indices = [axes.index(x) for x in starting_factor]
    factor_table = [w for w in map("".join, product("01", repeat=len(axes))) if len({w[i] for i in indices}) > 1]
    prefix_table = one["full_readings"]
    require(factor_table == old and [w for w in old if w[1:] not in one["signed_pair"]] == post
            and starting_factor in base and all(len(prefix_table[p]) == 16 for p in requirements)
            and prefix_table["omit_26_keeps_M"] == prefix_table["intact_after_M"],
            "The minimal four-name relation or precise five-name factorization differs")
    return {"unique_inclusion_minimum": one, "five_name_pre_factor": starting_factor,
            "additional_post_constraint_on": one["names"], "additional_post_missing_words": one["signed_pair"]}


def lower_provenance(base, i, hashes):
    donor_revision = "fb78ebe2d1bac96d21ab43bd0bb6ff06f0a61e53"
    data = read_at(donor_revision, DONOR)
    hashes[DONOR] = sha256(git_bytes(donor_revision, DONOR)).hexdigest()
    unit_count = data["attempts"][data["selected_index"]]["record"]
    grown, thinned = unit_count["knots list"], unit_count["thinned list"]
    require(unit_count["seed"] == data["selected_seed"] and data["base"] == thinned == list(map(list, base))
            and thinned == [k for k in grown if k in thinned] and list(base[i]) in grown,
            "The selected lower knot is not an exact retained donor knot")
    position = grown.index(list(base[i])) + 1
    count = 0
    for unit in unit_count["units"]:
        if count + unit["knots"] >= position:
            return {"source_revision": donor_revision, "donor_seed": data["selected_seed"], "knot": base[i],
                    "position_in_successfully_assembled_unthinned_order_one_based": position, "unthinned_knot_count": len(grown),
                    "donor_unit_zero_based": unit["unit"], "position_in_successful_unit_one_based": position - count,
                    "unit_successful_attempt_one_based": unit["attempts"], "thinned_index_zero_based": i}
        count += unit["knots"]
    raise AssertionError("The donor unit chronology does not cover its unthinned roster")


def main(freeze, implementation, science, cap, result_hash):
    issued = read_at(science, RESULT, result_hash)
    require(issued["last_rank"] == cap and issued["offered"] == cap, "The requested coverage differs from the issued stop")
    evidence = replay(freeze, implementation, science, cap, result_hash)
    hashes = {RESULT: result_hash}
    load = found_file(science, hashes)
    base, births, old = parent()
    frozen = load(issued["start"])
    menu_from_history = [catalogue(row) for row in menu(base, births)]
    require(frozen["base"] == list(map(list, base)) and frozen["births"] == list(map(list, births))
            and frozen["stage_sha256"] == digest(old) and frozen["menu"] == menu_from_history
            and len(menu_from_history) == issued["menu_size"] == frozen["whole_menu_size"]
            and frozen["nominee_order_sha256"] == digest(menu_from_history),
            "The sealed syntax roster differs in its old charges, order or source")
    tally = Counter()
    for case, trial in zip(evidence["physical_prefix"], issued["trials"], strict=True):
        attached = load(trial["gate"])
        gate = attached["gate"]
        require(attached["offer"] == catalogue(case) and trial["rank"] == case["rank"]
                and tuple(trial["knot"]) == case["knot"] and tuple(trial["visible"]) == case["axes"]
                and trial["legal"] == gate["passes"] == case["unconditional_gate"]["passes"], "A sealed offer or gate decision disagrees")
        verdict, n = verify_parent_to_offer(old, case["knot"], gate)
        tally[verdict] += 1
        tally[verdict + "_size"] += n
        if trial["legal"]:
            tally.update(physical_tables(case, load(trial["readings"]), base, births))
        else:
            require(not trial["controls"], "A refused proposal entered the control scan")
    winner, primary = evidence["winner"], issued["witness"]
    require(winner["rank"] == primary["rank"] == primary["arm_rank"] == cap and issued["stop"] == "first_controlled_case"
            and primary["word"] == winner["word"] and primary["complement"] == winner["word"].translate(FLIP)
            and tuple(primary["knot"]) == winner["offer"] and tuple(primary["visible"]) == winner["axes"]
            and primary["actual_before_allowed"] == winner["visible_table"]["before_words"]
            and primary["actual_after_allowed"] == winner["visible_table"]["after_words"]
            and primary["starting_index"] == winner["lower"] and primary["earlier_birth"] == winner["earlier"]
            and tuple(primary["starting_knot"]) == winner["lower_law"]
            and tuple(primary["earlier_knot"]) == births[winner["earlier"] - 1]
            and issued["actual_births_at_stop"] == list(map(list, births + (winner["offer"],)))
            and not any(row["controls"] for row in issued["trials"][:-1]), "The stop or selected signed witness differs from the independent chronology")
    for key in ("birth25_restored_pairs", "birth26_restored_pairs", "lost_complementary_pairs", "earlier_only", "earlier_and_starting",
                "starting_only", "neither_earlier_nor_starting", "starting_restored_word_index_pairs"):
        require(tally[key] == issued["counts"][key], f"The production subtotal {key} differs")
    control = load(primary["control"])
    private = compare_paid(control, winner, base, births, primary, load(issued["control_gates"]))
    return evidence, {"design": freeze, "implementation_seal": implementation, "scientific_seal": science,
                      "last_opened_rank": cap, "checks": dict(tally), "private_and_chronology_checks": private,
                      "canonical_checks": canonical_checks(evidence), "endpoint_minimal_reading": minimal_readings(winner, base, births),
                      "artifact_sha256": hashes,
                      "selected_lower_provenance": lower_provenance(base, winner["lower"], hashes),
                      "independent_backends": ["MiniSat22", "Glucose4", "direct state enumeration and RUP checking"]}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--freeze", required=True)
    cli.add_argument("--implementation", required=True)
    cli.add_argument("--seal", required=True)
    cli.add_argument("--rank", required=True, type=int)
    cli.add_argument("--sha256", required=True)
    args = cli.parse_args()
    output, result = main(args.freeze, args.implementation, args.seal, args.rank, args.sha256)
    (HERE/"prefix_replay.json").write_text(json.dumps(output, separators=(",", ":")) + "\n")
    (HERE/"sealed_replay.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"checks": result["checks"], "paid_and_chronology": result["private_and_chronology_checks"]}, indent=2))
