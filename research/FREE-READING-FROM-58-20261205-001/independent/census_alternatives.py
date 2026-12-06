"""Independently certify the three signed and paid one-birth alternatives."""

import argparse
from hashlib import sha256
from itertools import combinations
import gzip
import json

from census387 import SCIENCE
from clock387 import path
from origin387 import HERE, MARK, Q, R, WORDS, digest, origin, read_at, require, save
from chronology370 import names
from original_domain import originals
from payment381 import exact_paid_read
from relations370 import FLIP, Project, held, literal_state, mask, obeys, word
from replay385 import NATIVE, equal
from score385 import born_clock, checked_candidate, omitted_rosters
from transfer381 import ORIGINALS, ORIGINAL_MASK, reverse_at


TARGETS = {(3, 65, (3, 44, 46)): ((3, 46),),
           (3, 102, (3, 44, 56)): ((3, 56),),
           (7, 95, (21, 25, 45)): ((21, 25), (25, 45))}
MODES = {"open": None, "R": (R, WORDS), "Q": (Q, WORDS)}
CUTS = {"omit_58": "immediate", "omit_D": "omit_D", "omit_J": "omit_J"}


def bytes_at(relative, expected_hash):
    data = (HERE.parent / relative).read_bytes()
    require(sha256(data).hexdigest() == expected_hash, f"The selected peer receipt changed: {relative}")
    return data


def scopes(signed_hash, paid_hash):
    signed = json.loads(bytes_at("one_birth/signed_counterfactual.json", signed_hash))
    paid = json.loads(bytes_at("one_birth_payment/result.json", paid_hash))["evidence"]
    counts = [r for r in paid["options"] if r["all_eleven"]]
    by_law = {}
    for row in counts:
        by_law.setdefault((row["stream"], row["before_actual_birth"], tuple(row["knot"])), []).append(row)
    logically_complete = {(row["stream"], row["before_birth"], tuple(row["law"])): row["panel"]
                          for row in signed["summary"]["raw_complete_cases"]}
    common = {k: tuple(sorted(tuple(v["payer"]) for v in rows)) for k, rows in by_law.items() if k in logically_complete}
    require(common == TARGETS and len(counts) == 40 and len(logically_complete) == 40 and signed["scientific_release"] == paid["release"] == SCIENCE,
            "The scientific claim changed its signed and independently paid intersection")
    evidence = signed["evidence"]
    require(evidence["file"] == "signed_counterfactual_evidence.json.gz", "The signed full-state evidence was renamed")
    literal = json.loads(gzip.decompress(bytes_at("one_birth/" + evidence["file"], evidence["sha256"])))
    signed_details = {}
    for record in literal["trials"]:
        key = record["stream"], record["before_birth"], tuple(record["proposed_filter"])
        if key not in common:
            continue
        matched, = [p for p in record["panels"] if p["pure_logical_pair"]]
        brief = logically_complete[key]
        equal(matched["axes"], brief["axes"], "detailed signed evidence reading identity")
        for s, entry in brief["signed"].items():
            equal(entry, {k: v for k, v in matched["signed"][s].items() if k != "original_sets_with_complete_witnesses"},
                  "detailed signed evidence counts and statuses")
        signed_details[key] = matched
    require(signed_details.keys() == TARGETS.keys(), "A detailed signed comparison is missing")
    detailed = gzip.decompress((HERE.parent / "one_birth_payment/receipts.json.gz").read_bytes())
    require(sha256(detailed).hexdigest() == paid["details_gzip_payload_sha256"], "The payment proof file differs from the selected record")
    payment_rows = {(r["stream"], r["before_actual_birth"], tuple(r["knot"]), tuple(r["payer"])): r["arms"]
                    for r in json.loads(detailed) if "control" not in r}
    return signed_details, payment_rows, evidence["sha256"], paid["details_gzip_payload_sha256"]


def prefixes(case, tape, ages):
    """Repeat each actual write on all eleven independently reconstructed rosters."""
    history = tuple(map(tuple, tape["births"]))
    need = set(ages)
    live = {k: v.clone() for k, v in case["roots"].items()}
    out, stages, previous = {}, [], case["stage"]
    for i, (law, e) in enumerate(zip(history, tape["accepted_events"], strict=True), MARK + 1):
        if i in need:
            out[i] = {k: v.clone() for k, v in live.items()}
        if i == max(need):
            break
        draw = tuple(e["held_pair"])
        payment = {k: v.write(i, law, draw, exact=True) for k, v in live.items()}
        require(all(v["uses_recorded_payer"] and v["gate"]["passes"] for v in payment.values())
                and e["birth"] == i and tuple(e["knot"]) == law and e["stage_sha256"] == digest(previous + (law,))
                and payment["physical"]["donors"] == e["payer_roster_indices"],
                "An inherited actual payer, whole-stage gate, or chronological law failed")
        previous += (law,)
        stages.append({"birth": i, "knot": law, "actual_payer": draw, "arms": payment})
    require(out.keys() == need and len(live) == 11, "A requested lawful before-stage is absent")
    return out, stages, history


def full_words(stage, axes):
    with Project(stage) as solver:
        return tuple(sorted(solver.table(axes)))


def cite_peer_originals(exact, declared, stage, cuts):
    """Check issued original identities and every signed complete witness at the three tips."""
    axes, slot, g = exact["axes"], exact["slot"], exact["axes"][2]
    count = 0
    for s in exact["lost"]:
        row = declared["signed"][s]
        eligible = exact["complete_intact_sibling_cohorts"][s]["original_classes"]
        fixed = exact["same_original_h"][s]
        sibling, old_g = reverse_at(s, slot), s[2]
        cohorts = row["original_sets_with_complete_witnesses"]
        require(row["complete_signed"] and all(row["gates"].values()) and set(eligible.values()) == {"same"},
                "The signed claim does not preserve all pre-loss originals")
        require(set(cohorts["intact_support"]) == set(cohorts["intact_sibling"]) == {hex(x) for x in eligible}
                and len(eligible) == row["counts"]["intact_support"] == row["counts"]["preserved_sibling"],
                "The independent and issued all-original siblings differ")
        for role, view, label in (("intact_support", stage[:-1], s), ("intact_sibling", stage, sibling),
                                  ("immediate_same_h_switched_44", stage, reverse_at(s, 2))):
            for u, x in cohorts[role].items():
                model = int(x, 16)
                require(model & ORIGINAL_MASK == int(u, 16), "An issued complete state misidentifies its original assignment")
                literal_state(model, view, axes, label)
                count += 1
        for label, reported in cohorts["restorations"].items():
            bare, removed = cuts[CUTS[label]]
            equal(sorted(reported), sorted(exact["literal_complete_original_restorations"][CUTS[label]][s]),
                  "complete restored original identities")
            for old, full in reported.items():
                recovered = int(full, 16)
                require(recovered & ORIGINAL_MASK == int(old, 16), "A restored model changes its original values")
                literal_state(recovered, bare, axes, s, removed[0])
                count += 1
        preserved = {u for u, mode in fixed["originals_and_status"].items() if mode == "same_h"}
        equal(sorted(preserved), sorted(cohorts["immediate_same_h_switched_44"]), "direct fixed-new-holder restoration cohort")
        equal(sorted(fixed["force_retained_grown_to_reverse_with_h_released"]), sorted(cohorts["44_forced_even_when_h_released"]),
              "all-extensions forced retained switch")
        require(all(old_g not in tuple(w[0] for w in values) for values in fixed["allowed_intact_grown_pair_by_original"].values())
                and g == 44, "A complete original has an intact return with retained distinction 44 unchanged")
    return count


def check_lifts(exact, before, after):
    axes, h, slot, words = exact["axes"], exact["holder"], exact["slot"], exact["lost"]
    matched = {}
    for s in words:
        losing = exact["literal_complete_original_restorations"]["immediate"][s]
        physical_originals = {hex(u) for u in exact["complete_intact_sibling_cohorts"][s]["original_classes"]}
        true_before, true_after = (p["framed_true"].arm for p in (before, after))
        null_after = after["framed_neutral"].arm
        with Project(true_before.paid) as p0, Project(true_after.paid) as p1, Project(null_after.paid) as p2:
            before_paid = originals(p0, true_before.names(axes), s)
            restored_paid = originals(p2, null_after.names(axes), s)
            require({hex(u) for u in before_paid} == physical_originals and {hex(u) for u in restored_paid} == set(losing),
                    "The matched true or neutral before/after original domain differs")
            for u in before_paid:
                pins = held(ORIGINALS, word(u, ORIGINALS))
                require(p1.obtain(true_after.names(axes), reverse_at(s, slot), pins) is not None,
                        "A whole-original sibling lacks a matched true completion")
            fixed_44 = 0
            for u, null_model in restored_paid.items():
                pins = held(ORIGINALS, word(u, ORIGINALS))
                fixed = p1.obtain(true_after.names((44, h)), s[2].translate(FLIP) + s[slot], pins)
                require(fixed is not None and fixed & ORIGINAL_MASK == u
                        and p1.obtain(true_after.names((44,)), s[2], pins) is None,
                        "A fresh-null original does not keep the returned h and reverse retained 44 in the matched true arm")
                require(obeys(null_model, tuple(map(mask, null_after.paid))),
                        "A projected matched neutral original lacks a full neutral witness")
                fixed_44 += 1
        matched[s] = {"same_complete_original_intact_siblings": len(before_paid), "matched_fresh_null_original_returns": len(restored_paid),
                      "same_new_h_44_forced_to_reverse": fixed_44}
    return matched


def local_tip(case, key, payers, snapshot, history, tape, signed, issued_arms):
    g, age, offer = key
    issued = signed[key]
    axis, slot, h = tuple(issued["axes"]), issued["slot"], issued["holder"]
    raw_births = case["births"] + history[:age - MARK - 1]
    pre = case["base"] + raw_births
    actual = tape["accepted_events"][age - MARK - 1]
    allowed_payers = tuple(pair for pair in combinations(offer, 2) if any(set(pair) < set(k) for k in pre))
    require(allowed_payers == payers and tuple(actual["knot"]) != offer and set(offer) <= names(pre)
            and offer not in pre and MARK < born_clock(case["base"], raw_births)[h] < age and h in offer,
            "A reported alternative changes the old-name paying pair, use age, or actual physical tape")
    repeats = [row for row in tape["raw"] if tuple(row[4]) == offer]
    require(all(row[1] + MARK != age for row in repeats), "A hypothetical option was actually offered on its stated prefix")
    X, Y = full_words(pre, axis), full_words(pre + (offer,), axis)
    equal(X, issued["before_words"], "exact before target word table")
    equal(Y, issued["after_words"], "exact after target word table")
    require(len(X) == 16 and len(Y) == 14, "An all-eleven signed alternative does not form the canonical reading")
    trials, details = {}, None
    for pair in payers:
        branches = {k: v.clone() for k, v in snapshot.items()}
        tip = {k: v.write(age, offer, pair, exact=True) for k, v in branches.items()}
        require(len(tip) == 11 and all(row["uses_recorded_payer"] and row["gate"]["passes"] for row in tip.values()),
                "An advertised all-eleven payer fails a whole-stage gate")
        peer = issued_arms[(*key, pair)]
        for official, r in peer.items():
            exact = tip[NATIVE.get(official, official)]
            equal((r["mapped_knot"], r["mapped_payer"], r["before_sha256"], r["payer_donor_indices"], r["passes"]),
                  (exact["law"], exact["payer"], exact["before_sha256"], exact["donors"], exact["passes"]),
                  "exact mapped payer, previous roster, and whole-stage disposition")
            equal(r["gate"]["ordered_stage_sha256"], digest(branches[NATIVE.get(official, official)].arm.paid), "verified complete post-tip roster")
        if details is None:
            details = checked_candidate(case, raw_births + (offer,), pair, h, slot, X, Y, born_clock(case["base"], raw_births)[h], branches)
            require(details["conditions"]["joint_paid"] and all(details["all_paid_at_candidate"].values()),
                    "An announced intersection fails the independent signed or original-input primary")
            current, cuts = omitted_rosters(case, raw_births + (offer,))
            details["all_actual_or_erased_states_exactly_lift"] = exact_paid_read({k: v.arm for k, v in branches.items()},
                                                                                axis, details["lost"], MODES, only_states=False)
            details["matched_complete_originals"] = check_lifts(details, snapshot, branches)
            details["issued_raw_complete_state_instances_checked"] = cite_peer_originals(details, issued, current, cuts)
        for role, branch in branches.items():
            equal(branch.arm.paid, snapshot[role].arm.paid + (tip[role]["law"],), "single hypothetical write to each matched roster")
        trials[str(pair)] = tip
    return {"stream": g, "before_actual_birth": age, "counterfactual_law": offer, "actual_archived_law": actual["knot"],
            "prior_gate_and_sponsor_roster_sha256": {k: digest(v.arm.paid) for k, v in snapshot.items()},
            "no_raw_proposal_for_counterfactual_at_same_prefix": True,
            "same_written_name_tuple_at_others_ages_in_this_tape": [(r[1] + MARK, r[0], r[5]) for r in repeats],
            "payer_spellings": trials, "exact_signed": details}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--signed", required=True)
    p.add_argument("--paid", required=True)
    inputs = p.parse_args()
    logical, paid_rows, signed_detail_sha, paid_detail_sha = scopes(inputs.signed, inputs.paid)
    root = origin()
    selected, chronology = [], {}
    for g in sorted({key[0] for key in TARGETS}):
        tape = read_at(SCIENCE, path(g, "physical"))
        areas = {key[1] for key in TARGETS if key[0] == g}
        index, chronology[g], history = prefixes(root, tape, areas)
        for key, all_payers in TARGETS.items():
            if key[0] != g:
                continue
            result = local_tip(root, key, all_payers, index[key[1]], history, tape, logical, paid_rows)
            selected.append(result)
            print(key, all_payers, result["exact_signed"]["matched_complete_originals"], flush=True)
    print(save("census_alternatives_referee.json.gz", {"science_seal": SCIENCE, "signed_sha256": inputs.signed, "paid_sha256": inputs.paid,
          "signed_details_sha256": signed_detail_sha, "paid_unpacked_details_sha256": paid_detail_sha,
          "fixed_origin": digest(root["stage"]), "independently_replayed_actual_paid_prefixes": chronology,
          "all_verified_joint_alternatives": selected, "fresh_rng_draws": 0}, compressed=True), flush=True)
