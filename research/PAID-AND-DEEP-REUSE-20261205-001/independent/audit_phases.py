"""Reconcile immutable donor and formation evidence using independent exact readings."""

import argparse
from collections import Counter
from itertools import combinations

from audit_inputs import (ARMS, ARTIFACT, GROUPS, audit_donor, contract_at, descendants, donors_equivalent,
                          free_trace, read_at, require, save)
from audit_readings import exact_sources
from chronology370 import native_pairs, names
from relations370 import digest, literal_state, mask, word


FREEZE = "360999ea067b8600305d8593a3e2b07616526e8a"


def artifact_name(kind, arm, group, *, zipped=False):
    return f"{ARTIFACT}/{kind}/{arm}-{group}.json" + (".gz" if zipped else "")


def counts_for_arms(rows):
    result = {}
    for arm in ARMS:
        total = Counter()
        for row in rows:
            if row["arm"] == arm:
                total.update(row["counts"])
        result[arm] = dict(total)
    return result


def all_donors(seal):
    descendants(FREEZE, seal)
    contract_at(FREEZE)
    indexed = read_at(seal, f"{ARTIFACT}/donor-summary.json")
    layers, given, rows = {}, {}, []
    for arm in ARMS:
        for i in GROUPS:
            record = read_at(seal, artifact_name("donors", arm, i))
            given[(arm, i)] = record
            lower, checked = audit_donor(arm, i, record)
            rows.append(checked)
            if lower is not None:
                layers[(arm, i)] = lower
    pairwise = donors_equivalent(layers)
    entries = indexed.get("donors", indexed.get("groups", ()))
    require({(r["arm"], r["group"]) for r in entries} == set(given) and len(entries) == len(given),
            "The donor rollup skips or repeats a registered group")
    for row in entries:
        local = given[(row["arm"], row["group"])]
        for key in ("seed", "outcome", "base_sha256", "seed_count"):
            require(key not in row or row[key] == local[key], "The donor rollup does not describe the sealed first eligible layer")
        require("knots" not in row or row["knots"] == len(local["base"] or ()), "The donor rollup has a different number of literal laws")
    issued_pairs = indexed["fresh_roster_comparisons"]
    if issued_pairs is not None:
        issued_pairs = [{k: tuple(row[k]) if k in ("left", "right") else row[k] for k in x} for x, row in zip(pairwise, issued_pairs, strict=True)]
        require(pairwise == issued_pairs, "Fresh donor relabelling checks differ from the independently enumerated pairs")
    return {"freeze": FREEZE, "donor_seal": seal, "registered_groups": len(given), "selected": len(layers),
            "attempts": sum(len(x["attempts"]) for x in rows), "check_against_prior_rosters": 179,
            "pairwise_comparisons": len(pairwise), "fresh_equivalences": [r for r in pairwise if r["isomorphic"]],
            "groups": rows, "typed_pair_checks": pairwise}


def assert_witness(saved, roster, axes, sign, removed=None, source=None):
    require(saved is not None, "An issued positive has no complete state")
    actual = int(saved["actual_state_hex"], 16)
    read = literal_state(actual, roster, axes, sign, removed)
    declared = names(roster) | set(axes) | set(range(27)) | set(removed or ())
    require(saved["reading_word"] == sign and int(saved["original_input_hex"], 16) == actual & mask(range(27))
            and actual >= 0 and not actual & ~mask(declared), "An issued witness changes readings or claims unheld distinctions")
    if source is not None:
        require(saved["old_quartet_word"] == word(actual, source), "An issued cut witness reports a different source word")
    return read


def named_source(age, law, axes, missing, index, lower):
    return {"source_birth": age, "source_knot": list(law), "quartet": list(axes), "old_excluded": list(missing),
            "starting_index": index, "starting_knot": list(lower)}


def audit_formation(base, births, native, arm, census, issued_decision):
    source_rows = []
    raw_attempt_order = []
    totals = Counter()
    independent_prefixes = list(exact_sources(base, births, deep=arm == "deep"))
    source = None
    for given, local in zip(census["prefixes"], independent_prefixes, strict=True):
        age = local["birth"]
        law = local["law"]
        require(given["phase"] == "source" and given["birth"] == age and tuple(given["knot"]) == law,
                "Formation is recorded at another actual birth")
        totals["source_births"] += 1
        totals["source_canonical"] += len(local["formations"])
        totals["source_lower_quartets"] += sum(bool(q["starting_restorations"]) for q in local["formations"])
        if "original_before" in local:
            require(local["original_before"] == 2 * given["before_original_pairs"] and local["original_after"] == 2 * given["after_original_pairs"],
                    "The exact complete-original domain during source formation differs")
        if local.get("fresh_third_preserves_every_old_state"):
            require(given["fresh"] and given["before_original_pairs"] == given["after_original_pairs"],
                    "A fresh formation birth seems to add or remove an original word")
        totals["births_with_earlier_grown_operand"] += bool(local["physical_prior_introductions"])
        lower_hits = 0
        for q in local["formations"]:
            axes, lost = q["axes"], q["forbidden"]
            source_rows.append({"source_birth": age, "quartet": list(axes), "old_excluded": lost,
                                "starting_restorations": q["starting_restorations"]})
            for idx in q["starting_restorations"]:
                lower_hits += 1
                identity = named_source(age, law, axes, lost, idx, base[idx])
                if arm == "paid":
                    true_cut = base[:idx] + base[idx + 1:] + births[:age]
                    missing = [list(pair) for pair in combinations(base[idx], 2) if pair not in native_pairs(true_cut)]
                    raw_attempt_order.append({"key": identity, "missing_D_pairs": missing})
                else:
                    past = []
                    for j in q["prior_introductions"]:
                        born = j["birth"]
                        past.append({"founder_birth": born, "grown_name": j["holder"], "founder_knot": list(j["erased"]),
                                     "founder_payer": list(native[born - 1]), "raw_passes": j["both_restore"]})
                    raw_attempt_order.append({"key": identity, "founders": past})
        require(lower_hits == given["source_candidates"], "The number of required single starting-law removals differs")
        totals["source_lower_pairs"] += lower_hits
    require(census["canonical_sources"] == source_rows and census["summary"]["quartets_in_census"] == 17550
            and census["summary"]["terminal_birth"] == len(births), "A complete original quartet was missed, reordered or incorrectly restored")
    for key in ("source_births", "source_canonical", "source_lower_quartets", "source_lower_pairs"):
        require(census["summary"]["counts"].get(key, 0) == totals[key], "An enrollment count differs from exact source panels")
    attempted = census["attempts"]
    require(len(attempted) <= len(raw_attempt_order), "The issued source loop tests cases beyond its raw opportunities")
    for i, (row, case) in enumerate(zip(attempted, raw_attempt_order)):
        identity = case["key"]
        status = row["status"]
        require(all(row[key] == identity[key] for key in identity), "The chronological (M,Q,word,D) candidate order differs")
        if arm == "paid":
            missing = case["missing_D_pairs"]
            require(row["missing_D_pairs"] == missing and (len(missing) == 1 or status == f"missing_D_pairs_{len(missing)}"),
                    "The exact payment opportunity or its registered prefilter differs")
            totals[f"attempted_{len(missing)}_missing_D_pairs"] += 1
        else:
            require(len(case["founders"]) == len(row["founders"]) and all(all(p[k] == q[k] for k in p)
                    for p, q in zip(case["founders"], row["founders"], strict=True)), "The physical introducing births, actual payer, or literal J cut disagree")
            past = case["founders"]
            require(past or status == "no_earlier_grown_operand", "Control was attempted without an earlier physical holder")
            if past and not any(r["raw_passes"] for r in past):
                require(status == "J_not_essential", "A J cut without both signed restorations entered the private control")
            totals["tested_earlier_grown_operands"] += len(past)
            totals["signed_J_restorations"] += 2 * sum(r["raw_passes"] for r in past)
        if status == "selected":
            require(source is None and i + 1 == len(attempted) and issued_decision is not None
                    and identity == issued_decision["source"] and identity["source_birth"] == len(births),
                    "A source was selected away from the end of the sealed formation tape")
            prior = None
            if arm == "deep":
                founder = issued_decision["founder"]
                require(any(r["raw_passes"] and all(r[k] == v for k, v in founder.items()) for r in case["founders"]),
                        "The selected earlier birth fails the signed physical intervention")
                prior = {"birth": founder["founder_birth"], "holder": founder["grown_name"], "erased": tuple(founder["founder_knot"])}
            else:
                require(issued_decision["founder"] is None and len(case["missing_D_pairs"]) == 1,
                        "The revised-paid source has a different qualifying intervention")
            source = {"birth": identity["source_birth"], "law": tuple(identity["source_knot"]), "axes": tuple(identity["quartet"]),
                      "forbidden": identity["old_excluded"], "lower_index": identity["starting_index"],
                      "lower_law": tuple(identity["starting_knot"]), "prior_introduction": prior}
    if issued_decision is None:
        require(source is None and len(attempted) == len(raw_attempt_order) and len(births) == 64,
                "Formation exhausted early without an independently eligible stop")
    else:
        require(source is not None, "The stated selected source never passed raw qualification")
    totals["attempts"] = len(attempted)
    return {"counts": dict(totals), "selected": source, "phase_digests": [{"birth": s["birth"], "digest": digest(s)} for s in independent_prefixes],
            "attempts_in_order": [dict(case, status=case_row["status"]) for case, case_row in zip(raw_attempt_order, attempted)]}


def closed_source(arm, group, donor, enrollment_seal):
    endpoint = artifact_name("enrollment", arm, group)
    readouts = artifact_name("formation-readings", arm, group, zipped=True)
    control = read_at(enrollment_seal, artifact_name("source-control", arm, group, zipped=True))
    require(control["enrollment"]["path"] == endpoint and control["readings"]["path"] == readouts,
            "A source comparison is tied to a different physical history or formation read")
    history = read_at(enrollment_seal, endpoint, control["enrollment"]["sha256"])
    formation = read_at(enrollment_seal, readouts, control["readings"]["sha256"])
    base, births, payers, chronology = free_trace(arm, group, donor, history, "enrollment")
    require(control["stage_sha256"] == history["stage_sha256"] and formation["arm"] == arm and formation["group"] == group,
            "The formation artifacts use a different source roster or arm")
    exact = audit_formation(base, births, payers, arm, formation, history["decision"])
    selected = exact["selected"]
    checks = 0
    if selected is not None:
        require(history["stop"] == "observer" and control["source_decision"] == history["decision"],
                "An observed source was advanced before its seal or changes across files")
        q, signs = selected["axes"], selected["forbidden"]
        d, m = selected["lower_index"], selected["birth"]
        given = control["source"]
        require(given["stage_sha256"] == digest(base + births) and given["base"] == donor["base"] and given["births"] == history["births"]
                and given["source_offer"] == history["accepted_events"][-1] and given["quartet"] == list(q)
                and given["old_excluded"] == signs and given["starting_index"] == d, "The saved source changes the actual physical prefix")
        for key, erased, stage in (("omit_source_witnesses", births[m - 1], base + births[:m - 1]),
                                   ("omit_lower_witnesses", base[d], base[:d] + base[d + 1:] + births)):
            for value, w in zip(signs, given[key], strict=True):
                assert_witness(w, stage, q, value, erased)
                checks += 1
    else:
        require(history["stop"] == "cap" and "source" not in control, "No enrolled source should have its own paid control")
    return history, {"arm": arm, "group": group, "enrollment_seal": enrollment_seal, "exact_free_trace": chronology,
                     "issued_source_state_checks": checks, **exact}


def all_formation(donors_seal, enrollment_seal, only_arm=None):
    descendants(FREEZE, donors_seal, enrollment_seal)
    contract_at(FREEZE)
    index = read_at(enrollment_seal, f"{ARTIFACT}/enrollment-summary.json")["groups"]
    published = {(r["arm"], r["group"]): r for r in index}
    require(len(published) == len(index) == 16, "Formation disposition is absent for one or more predeclared groups")
    rows, summary = [], []
    for arm in ARMS if only_arm is None else (only_arm,):
        for i in GROUPS:
            given = published[(arm, i)]
            donor = read_at(donors_seal, artifact_name("donors", arm, i))
            if donor["outcome"] == "exhausted":
                require(not given.get("selected"), "A group without a donor appears as enrolled")
                summary.append({"arm": arm, "group": i, "status": "no eligible lower layer"})
                continue
            expected = {artifact_name("enrollment", arm, i), artifact_name("formation-readings", arm, i, zipped=True),
                        artifact_name("source-control", arm, i, zipped=True)}
            require({r["path"] for r in given["records"]} == expected and len(given["records"]) == 3,
                    "Enrollment rollup references another group or misses a sealed artifact")
            for ref in given["records"]:
                read_at(enrollment_seal, ref["path"], ref["sha256"])
            history, receipt = closed_source(arm, i, donor, enrollment_seal)
            require(given["births"] == history["terminal_birth"] and given["raw_draws"] == len(history["raw"])
                    and given["selected"] == history["decision"], "A rollup changes the physical enrollment or frozen source")
            rows.append(receipt)
            summary.append({"arm": arm, "group": i, "status": "enrolled" if receipt["selected"] else "no eligible source by cap",
                            "births": len(history["births"]), "source": receipt["selected"], "counts": receipt["counts"],
                            "raw_draws": len(history["raw"])})
            print(f"{arm} {i} formation through {len(history['births'])}", flush=True)
    suffix = f"_{only_arm}" if only_arm else ""
    details = save(f"formation_details{suffix}.json.gz", rows, compressed=True)
    return {"freeze": FREEZE, "donor_seal": donors_seal, "enrollment_seal": enrollment_seal,
            "groups": summary, "totals_by_arm": counts_for_arms(rows), "formation_receipts": details,
            "control_scope": "Raw prerequisites and selected source identity checked here. The private eligibility has a separate referee."}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("phase", choices=("donors", "formation"))
    cli.add_argument("--donors", required=True)
    cli.add_argument("--enrollment")
    cli.add_argument("--arm", choices=ARMS)
    args = cli.parse_args()
    if args.phase == "formation":
        require(args.enrollment is not None, "The separate enrollment commit is required")
        result = all_formation(args.donors, args.enrollment, args.arm)
    else:
        result = all_donors(args.donors)
    suffix = f"_{args.arm}" if args.arm else ""
    print(save(f"{args.phase}{suffix}_verified.json", result))


if __name__ == "__main__":
    main()
