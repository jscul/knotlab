"""Verify the sealed donor and enrollment phases without opening any continuation data."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations, product
import json
from subprocess import run
import sys

from chronology370 import replay
from donor370 import audit, matching_refs
from paid370 import ARMS, add_private_bits, matched_layout
from relations370 import HERE, ROOT, Project, alphabet, archived_fixture, digest, git_bytes, mask, obeys, read_at, require, word
from science370 import accepted_payers, first_enrollment

EARLIER_CERT = ROOT / "research/TWO-HIDDEN-LOWER-20261205-001/independent"
sys.path.insert(0, str(EARLIER_CERT))
from gate_receipts import bank, complete
sys.path.pop(0)


SCOPE = "PROSPECTIVE-LOWER-REUSE-20261205-001"
FAMILY = f"{SCOPE}/{SCOPE}-E001_fresh_growth"
ARTIFACT = f"artifacts/{FAMILY}"
DESIGN = "8890b45a7b4c9aea64d1dab45e7ebb22b2a29bdb"
PROGRAM = "fa0020f6a1ec4b5af4463d66aa6d063dbc6aaa73"
DONORS = "47b233dd26bdab60be153b6036b76995be80601a"
ENROLLMENT = "2bfb6fb1a614626637b3d75e3b395944482047d1"
LOADER_FIX = "f3f185f55a758b4f316de0ccc240f17732a73967"


def descends(new, old):
    run(["git", "merge-base", "--is-ancestor", old, new], cwd=ROOT, check=True)


def sealed_inputs():
    for prev, after in ((DESIGN, PROGRAM), (PROGRAM, DONORS), (DONORS, LOADER_FIX), (LOADER_FIX, ENROLLMENT)):
        descends(after, prev)
    contract = read_at(DESIGN, f"experiments/{FAMILY}/contract.json")
    for path, old in contract["input_sha256"].items():
        version = DESIGN if path == f"research/{SCOPE}/preregistration.md" else contract["input_revision"]
        require(sha256(git_bytes(version, path)).hexdigest() == old, f"A preregistered immutable input changed at {path}")
    return contract


def reference(ref, seal, expected=None):
    if expected is not None:
        require(ref["path"] == expected, "An issued evidence link moved to a different group or phase")
    return read_at(seal, ref["path"], ref["sha256"])


def donor_phase():
    summary = read_at(DONORS, f"{ARTIFACT}/donor-summary.json")
    cases = []
    groups = {}
    for i, issued in enumerate(summary["donors"]):
        data = read_at(DONORS, f"{ARTIFACT}/donors/group-{i}.json")
        cases.append(audit(data, i, DESIGN, PROGRAM))
        groups[i] = tuple(map(tuple, data["base"])) if data["base"] else None
        require(issued["group"] == i and issued["seed"] == cases[-1]["selected_seed"] and issued["knots"] == len(groups[i] or ())
                and issued["attempts"] == len(cases[-1]["independent_attempts"]), "The summary changes one actual donor selection")
    observed = []
    for (i, left), (j, right) in combinations((x for x in groups.items() if x[1] is not None), 2):
        matches = matching_refs(left, [(j, right)]).get(j, False)
        observed.append({"groups": [i, j], "ordered_equal": left == right, "same_named_laws": set(left) == set(right), "isomorphic": matches})
    got = [{k: r[k] for k in ("groups", "ordered_equal", "same_named_laws", "isomorphic")} for r in summary["pair_comparisons"]]
    require(observed == got and len(observed) == summary["compared_pairs"] and summary["isomorphic_pairs"] == [v["groups"] for v in observed if v["isomorphic"]],
            "The record of post-selection structural equivalence differs")
    return {"seal": DONORS, "groups": cases, "cross_fresh_typed_comparisons": observed}


def chronological_record(base, growth, group, phase):
    births = tuple(map(tuple, growth["births"]))
    exact = replay(base, births, growth["raw"], growth["refusals"], growth["seed"], 0.9)
    checkpoint = growth["checkpoint"]
    require(growth["authority"]["group"] == group and growth["authority"]["design"] == DESIGN and growth["authority"]["code"] == PROGRAM
            and growth["seed"] == 202612052370000 + group and growth["phase"] == phase
            and growth["raw_sha256"] == digest(growth["raw"]) and growth["stage_sha256"] == exact["terminal_roster_sha256"]
            and checkpoint["at_birth"] == growth["terminal_birth"] == len(births)
            and checkpoint["at_raw_draw"] == exact["raw_draws"]
            and checkpoint["rng_state_sha256"] == exact["rng_state_sha256"] == digest(checkpoint["rng_state"])
            and checkpoint["gate_bank_sha256"] == digest(checkpoint["gate_bank"]), "The executed seed, named history, or exact RNG checkpoint has changed")
    payers = accepted_payers(growth["accepted_events"], births)
    independent = [r for r in growth["raw"] if r[5] == "accepted"]
    for i, (event, row, law, pair) in enumerate(zip(growth["accepted_events"], independent, births, payers, strict=True)):
        old = base + births[:i]
        donors = [j for j, k in enumerate(old) if set(pair) <= set(k)]
        require(donors and event["raw_draw"] == row[0] and event["third"] == row[3] and list(pair) == row[2]
                and event["payer_roster_indices"] == donors and event["stage_sha256"] == digest(old + (law,))
                and event["gate_reason"] == row[6] and event["verdict"] == "accepted", "An accepted actual payment or earlier literal roster differs")
    exact["raw_accepted_event_payments_checked"] = len(births)
    return births, payers, exact


def source_id(raw):
    return {"source_birth": raw["birth"], "source_knot": list(raw["law"]), "quartet": list(raw["axes"]),
            "old_excluded": raw["forbidden"], "starting_index": raw["lower_index"], "starting_knot": list(raw["lower_law"])}


def check_census(issued, expected, x):
    by_q = [{"source_birth": r["birth"], "quartet": list(r["axes"]), "old_excluded": r["forbidden"],
             "starting_restorations": r["all_actual_starting_indices"]} for r in expected["all_formations"]]
    steps = [dict(source_id(r), status=r["paid"]["status"], private_templates_tested=len(r["paid"]["trials"]))
             for r in expected["chronological_paid_attempts"]]
    require(issued["canonical_sources"] == by_q and issued["attempts"] == steps
            and issued["summary"]["terminal_birth"] == x["terminal_birth"] and issued["summary"]["quartets_in_census"] == 17550,
            "An earlier original formation, exact lower deletion, or paid candidate retry has changed")
    for local, row in zip(expected["all_earlier_births"], issued["prefixes"], strict=True):
        require(local["birth"] == row["birth"] and local["lower_releases"] == row["source_candidates"],
                "A reached birth has different original quartet candidates")
        if "original_before" in local:
            require(local["original_before"] == 2 * row["before_original_pairs"] and local["original_after"] == 2 * row["after_original_pairs"],
                    "The exact underlying original counts differ at a source birth")
    totals = issued["summary"]["counts"]
    require(totals["source_canonical"] == len(by_q) and totals["source_lower_pairs"] == expected["raw_lower_qualified_count"],
            "The issued aggregate does not reconcile with the formation ledger")


def source_words(data, selected, counts):
    plan = selected["paid"]
    axes = selected["axes"]
    source = data["source"]
    actual = plan["bare_rosters"]
    for tag, value, ordinary, removed in (("omit_source_witnesses", "omit_M", actual["omit_M"], selected["law"]),
                                           ("omit_lower_witnesses", "omit_starting", actual["omit_starting"], selected["lower_law"])):
        for w, proof in zip(selected["forbidden"], source[tag], strict=True):
            raw = complete(proof["actual_state_hex"], ordinary, axes, w)
            require(not obeys(raw, (mask(removed),)), "An issued newly possible source word does not require its literal omission")
            counts["literal_source_cut_witnesses"] += 1
    issued = data["funded"]
    private = plan["paid_rosters"]
    choice = plan["selected"]
    w = choice["private_names"][0]
    for key, candidate in issued["signed_source_switches"].items():
        erased = selected["law"] if key == "omit_M" else selected["lower_law"]
        for value, row in candidate.items():
            raw = complete(row["real"], actual[key], axes, value)
            require(value in selected["forbidden"] and word(raw, erased) == row["erased_word"] and len(set(row["erased_word"])) == 1,
                    "A signed source switch reports a word that survives the literal erased constraint")
            for field, stage in (("private_off", private[key]), ("private_on", private["actual"])):
                possibilities = {raw | (private_assignment << w) for private_assignment in range(8)
                                 if obeys(raw | (private_assignment << w), tuple(map(mask, stage)))}
                given = {complete(hex_state, stage, axes, value) for hex_state in row[field]}
                require(given == possibilities and bool(given) == field.endswith("off"), "Source switch complete private states differ")
                counts["exact_private_source_extensions_checked"] += len(given)
            require(hex(add_private_bits(raw, choice["c"], choice["h"], w)) in row["private_off"],
                    "The claimed true full-state lift fails a fixed signed source state")
    for name, states in issued["source_tables"].items():
        phase = "omit_M" if name == "before_M" else name
        roster = actual[phase]
        with Project(roster) as solver:
            expected = list(solver.table(axes))
        require([w for w, s in states.items() if s] == expected, "A complete registered source truth table differs")
        for value, saved in states.items():
            if saved:
                complete(saved, roster, axes, value)
                counts["source_table_full_witnesses"] += 1


def source_gates(control, selection, counts):
    source = selection["paid"]
    own = source["selected"]
    declared = control["funded"]
    authority = control["receipts"]
    require(declared == authority["source"] and len(declared["attempts"]) == len(source["trials"]), "The selected source receipt alters its paid candidate roster")
    for key in ("t", "h", "c", "private_names", "sponsors", "substitute"):
        require(json.loads(json.dumps(own[key])) == declared["selection"][key], "The first fully matched private source differs")
    own_bare_lower_before = source["bare_rosters"]["omit_starting"][:-1]
    initial = {"D_repaid": own_bare_lower_before + (selection["lower_law"],), "D_omitted": own_bare_lower_before}
    all_steps = {}
    certs = authority["gate_proofs"]
    repay = declared["chronology"]["D_repayment_gate"]
    all_steps[repay["gate_key"]] = initial["D_repaid"]
    require(repay["before_sha256"] == digest(own_bare_lower_before) and tuple(repay["funding"]["chosen"]) == source["lower_chronology"]["D_payer"],
            "The source comparison re-adds D on an unavailable or later-born pair")
    for record, check in zip(declared["attempts"], source["trials"], strict=True):
        require((record["t"], record["h"], record["c"], record["passes"]) == (check["t"], check["h"], check["c"], check["passes"]),
                "A paid source template's ordinal or qualification differs")
        for label, saved in record["branches"].items():
            at = initial[label]
            for i, (r, local) in enumerate(zip(saved, check["steps"][label], strict=True)):
                law = local["law"]
                require(tuple(r["knot"]) == law and r["before_sha256"] == digest(at) and r["passes"] == local["passes"],
                        "A paid chronological gate changes its actual knot or initial history")
                if r["passes"]:
                    require(tuple(r["funding"]["chosen"]) == local["selected_payer"]
                            and local["donor_positions"] == [d["index"] for entry in r["funding"]["aliases"] if entry["held_pair"] == r["funding"]["chosen"] for d in entry["donors"]],
                            "The exact paid branch disagrees on an available earlier native pair")
                if "gate_key" in r:
                    all_steps[r["gate_key"]] = at + (law,)
                if i < 4 and r["passes"]:
                    at += (law,)
    require(set(all_steps) == set(certs), "A paid enrollment gate certificate was skipped or has no chronological law")
    for key, actual_stage in all_steps.items():
        canonical = tuple(sorted(actual_stage))
        proof = certs[key]
        require(key == digest(canonical), "A paid receipt key belongs to another exact old/private roster")
        if proof["passes"]:
            counts["paid_gate_confirming_models"] += bank(canonical, proof)
            counts["paid_positive_gate_proofs"] += 1
        else:
            axes, value = tuple(proof["missing_triple"]), proof["missing_word"]
            require(axes not in canonical or len(set(value)) == 2, "A paid failure claims a word outside the native requirement")
            with Project(canonical) as sat:
                require(sat.obtain(axes, value) is None, "Issued paid refusal is SAT under its own roster")
            counts["paid_negative_gate_proofs"] += 1


def enrollment_phase():
    contract = sealed_inputs()
    calibration = archived_fixture()
    rollup = read_at(ENROLLMENT, f"{ARTIFACT}/enrollment-summary.json")
    groups, counts = [], Counter()
    for group in range(len(contract["growth"]["upper_seeds"])):
        donor_path = f"{ARTIFACT}/donors/group-{group}.json"
        main_path = f"{ARTIFACT}/enrollment/group-{group}.json"
        donor = read_at(DONORS, donor_path)
        if not donor["base"]:
            continue
        base = tuple(map(tuple, donor["base"]))
        growth = read_at(ENROLLMENT, main_path)
        require(reference(growth["donor"], DONORS, donor_path) == donor and growth["donor_seal"] == DONORS, "The upper sampler has a different enrolled donor")
        births, payers, history = chronological_record(base, growth, group, "enrollment")
        own = first_enrollment(base, births, payers)
        expected = source_id(own["selected"]) if own["selected"] else None
        require(growth["decision"] == expected and growth["requested_absolute_cap"] == 64 and growth["terminal_birth"] <= 64,
                "The producer skipped an earlier funded source or stopped at another age")
        wire = read_at(ENROLLMENT, f"{ARTIFACT}/source-control/group-{group}.json.gz")
        require(wire["stage_sha256"] == history["terminal_roster_sha256"] and reference(wire["enrollment"], ENROLLMENT, main_path) == growth,
                "The private plan changed the phase-I roster before its future was sealed")
        formation = reference(wire["formation_readings"], ENROLLMENT, f"{ARTIFACT}/formation-readings/group-{group}.json.gz")
        check_census(formation, own, growth)
        if expected:
            require(all(wire["source"][k] == x for k, x in expected.items()), "The funded source uses another signed observation")
            source_words(wire, own["selected"], counts)
            source_gates(wire, own["selected"], counts)
        groups.append({"group": group, "history": history, "formation": own, "issued_enrollment_sha256": wire["enrollment"]["sha256"]})
        print(f"group {group}: {len(births)} births, {own['raw_formation_count']} original formations, {own['raw_lower_qualified_count']} starting cuts, {len(own['chronological_paid_attempts'])} paid candidates", flush=True)
    require(rollup["births"] == sum(g["history"]["absolute_births"] for g in groups)
            and rollup["draws"] == sum(g["history"]["raw_draws"] for g in groups)
            and rollup["funded"] == sum(g["formation"]["selected"] is not None for g in groups), "The enrollment seal's totals differ")
    return {"design": DESIGN, "implementation": PROGRAM, "enrollment_seal": ENROLLMENT, "pre_draw_loader_fix": LOADER_FIX,
            "groups": groups, "counts": dict(counts), "archived_calibration": calibration}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("phase", choices=("donors", "enrollment"))
    args = cli.parse_args()
    result = donor_phase() if args.phase == "donors" else enrollment_phase()
    (HERE / f"{args.phase}_reconciled.json").write_text(json.dumps(result, separators=(",", ":")) + "\n")
    print(json.dumps(result.get("counts", {"verified_donor_groups": len(result["groups"])}), indent=2))
