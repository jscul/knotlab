"""Compare the sealed scientific receipts with the independent physical and signed replay."""

import argparse
from collections import Counter
from copy import deepcopy
from hashlib import sha256
from itertools import combinations
from subprocess import run

from clock387 import ARTIFACTS, checked_trace, frozen_inputs, path
from origin387 import GROUPS, MARK, OLD_STAGE, OLD_WIDTH, ROOT, digest, git_bytes, origin, read_at, require, save
from attest385 import original_certificates, signed_tables
from chronology370 import names, native_pairs
from read387 import candidate_histogram, measured
from relations370 import Project
from replay385 import NATIVE, equal, unit_tallies
from score385 import REQUIRED


ADDED_TALLY = ("all_eleven_paid_births", "governing_seven_paid_births", "governing_seven_paid_and_source_sign_births",
               "governing_seven_complete", "governing_seven_only_complete")
ADDED_SIGN = ("all_eleven_paid", "governing_seven_paid", "governing_seven_complete", "governing_seven_only_complete")


def first_fork(case, claim):
    require(claim["start"] == MARK and claim["fork_stage_sha256"] == OLD_STAGE, "A reader uses a different fixed source")
    equal(tuple(NATIVE.get(k, k) for k in claim["governing_seven_roles"]), REQUIRED, "seven-arm B385 comparison list")
    equal(sorted(NATIVE.get(k, k) for k in claim["primary_paid_roles"]), sorted(case["roots"]), "eleven primary comparison roles")
    equal(sorted(NATIVE.get(k, k) for k in claim["older_mediation_diagnostic_roles"]), sorted(set(case["roots"]) - set(REQUIRED)),
          "four supplementary chronological controls")
    equal({k: digest(case["roots"][NATIVE.get(k, k)].arm.paid) for k in claim["initial_paid_stage_sha256"]},
          claim["initial_paid_stage_sha256"], "all eleven funded source-roster hashes")
    equal(sorted(claim["control_roles"]), sorted(claim["primary_paid_roles"]), "declared source comparisons")
    for role, detail in claim["control_roles"].items():
        reconstructed = case["roots"][NATIVE.get(role, role)].arm
        withdrawn = tuple(case["stage"][i] for i in detail["omitted_ordered_indices"])
        equal(withdrawn, detail["omitted_physical_knots"], "fixed omission identities")
        equal(tuple(k for k in case["stage"] if k not in withdrawn), reconstructed.bare, "literal projection of every fixed paid role")
        require(detail["required_for_all_eleven_stop"] and detail["governing_seven"] == (NATIVE.get(role, role) in REQUIRED),
                "A live role was reclassified at the fork")
    overlap = case["origin_evidence"]["compatible_retained_words"]["by_slot"]
    for key, cell in claim["fork"]["slots"].items():
        slot = int(key)
        expected = overlap[slot]
        equal(cell["retained_names"], expected["ordered_retained_names"], "signed fork's retained distinctions")
        equal(sorted(set().union(*map(set, cell["common_patterns_by_immediate_sign"].values()))), expected["all_three"],
              "the exact nonempty common retained-word support")


def normalized_gates(gates):
    out = {k: v for k, v in gates.items() if k not in ADDED_SIGN}
    out["primary_paid"] = gates["governing_seven_paid"]
    return out


def seven_view(issued):
    """Compare all native evidence using the original seven-arm reader's output format."""
    v = deepcopy(issued)
    for c in v["prefixes"]:
        c["all_primary_paid"] = c["governing_seven_paid"]
    for row in v["losses"]:
        row["primary"] = row["gates"]["governing_seven_complete"]
        row["gates"] = normalized_gates(row["gates"])
        for sign in row["signed"].values():
            sign["gates"] = normalized_gates(sign["gates"])
    v["tally"] = {k: n for k, n in v["tally"].items() if k not in ADDED_TALLY}
    v["tally"].update(paid_births=issued["tally"]["governing_seven_paid_births"],
                      paid_and_source_sign_births=issued["tally"]["governing_seven_paid_and_source_sign_births"],
                      primary=issued["tally"]["governing_seven_complete"],
                      primary_paid=sum(r["gates"]["governing_seven_paid"] for r in issued["losses"]))
    v["signed_tally"] = {k: n for k, n in v["signed_tally"].items() if k not in ADDED_SIGN}
    v["signed_tally"]["primary_paid"] = sum(s["gates"]["governing_seven_paid"] for r in issued["losses"] for s in r["signed"].values())
    return v


def reconcile_count(issued, actual):
    counts, signs = unit_tallies(seven_view(issued), actual)
    d = actual["payment_denominators"]
    counts["paid_births"] = counts["all_eleven_paid_births"] = d["all_eleven"]
    counts["governing_seven_paid_births"] = d["governing_seven"]
    counts["paid_and_source_sign_births"] = d["eleven_and_source_words"]
    counts["governing_seven_paid_and_source_sign_births"] = d["seven_and_source_words"]
    for field in ("primary", "primary_paid", "governing_seven_complete", "governing_seven_only_complete"):
        counts[field] = 0
    for field in ("primary_paid", *ADDED_SIGN):
        signs[field] = 0
    for expected, issued_prefix in zip(actual["same_actual_payer_by_birth"], issued["prefixes"], strict=True):
        equal(expected["all_eleven_paid"], issued_prefix["all_primary_paid"], "eleven-arm prefix acceptance")
        equal(expected["all_eleven_paid"], issued_prefix["all_eleven_paid"], "eleven-arm flag")
    for expected, claimed in zip(actual["exact_rows"], issued["losses"], strict=True):
        x = expected["B387_eleven_primary"]
        paid = expected["all_eleven_paid"]
        seven = expected["conditions"]["all_required_actual_pairs"]
        old = expected["B385_seven_primary"]
        weaker = old and not x
        fields = {"governing_seven_complete": old, "governing_seven_only_complete": weaker, "all_eleven_paid": paid,
                  "governing_seven_paid": seven, "primary_paid": paid}
        for gate, value in fields.items():
            equal(value, claimed["gates"][gate], "candidate seven- and eleven-arm comparison gates")
            for sign in claimed["signed"].values():
                equal(value, sign["gates"][gate], "signed chronology scopes")
        equal(x, claimed["primary"], "all-eleven first witness rule")
        counts.update(primary=x, primary_paid=paid, governing_seven_complete=old, governing_seven_only_complete=weaker)
        for _ in expected["lost"]:
            signs.update(fields)
    equal(counts, issued["tally"], "the eleven-arm primary census")
    equal(signs, issued["signed_tally"], "its signed census")
    return counts, signs


def live_payment_records(case, suffix, issued, actual):
    """Check the issued literal/paid models and the provenance of every reached paid attempt."""
    live = {label: root.arm for label, root in case["roots"].items()}
    wanted = {}
    totals = Counter()
    for row in issued["losses"]:
        wanted.setdefault(row["birth"], []).append(row)
    for i, (step, trace) in enumerate(zip(issued["retained_steps"], actual["same_actual_payer_by_birth"], strict=True), 1):
        old, written = dict(live), suffix[i - 1]
        for label, claim in step["arms"].items():
            role = NATIVE.get(label, label)
            expected = trace["paid"][role]
            if role not in live:
                require(not claim["passes"] and not expected["passes"], "A failed paid comparison restarts")
                continue
            arm = live[role]
            proposal = arm.names(written)
            pays = sorted(set(combinations(proposal, 2)) & native_pairs(arm.paid))
            identities = [{"held_pair": pair, "third": next(iter(set(proposal) - set(pair))),
                           "donors": [{"index": j, "knot": k} for j, k in enumerate(arm.paid) if set(pair) < set(k)]}
                          for pair in pays]
            equal(identities, claim["aliases"], "actual private pair sponsors and all alternatives")
            require(claim["passes"] == expected["passes"] and tuple(claim["required_payer"]) == expected["payer"]
                    and expected["before_sha256"] == digest(arm.paid), "A paid event records another payer or projected stage")
            attempted = arm.paid + (proposal,)
            if "gate" in claim:
                read = claim["gate"]
                require(read["ordered_stage_sha256"] == digest(attempted), "A paid gate has a foreign roster")
                if not claim["passes"]:
                    w, t = read["missing_word"], tuple(read["missing_triple"])
                    require(set(t) <= names(attempted) and (t not in attempted or len(set(w)) == 2),
                            "A paid gate refusal names an unrequired word")
                    with Project(attempted) as solver:
                        require(solver.obtain(t, w) is None, "An independently refused paid event cites a possible gate word")
            if claim["passes"]:
                live[role] = arm.append(written)
            else:
                del live[role]
            totals["live_payment_attempts"] += 1
        births = case["births"] + suffix[:i]
        for row in wanted.get(MARK + i, ()):
            target, signs = tuple(row["axes"]), tuple(row["words"])
            data = row["paid_and_literal_tables"]
            signed_tables(data["before"], old, case, births[:-1], target, signs, totals)
            stage, cuts = signed_tables(data["after"], live, case, births, target, signs, totals)
            original_certificates(row, case, stage, cuts, live, totals)
            totals["exact_candidates_with_certificates"] += 1
    return totals


def winner(actual):
    w = actual["first_eleven_winner"]
    if w is None:
        return None
    return {k: v for k, v in w.items() if k != "lost"} | {"words": w["lost"], "governing_seven_paid": True, "all_eleven_paid": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seal", required=True)
    parser.add_argument("--through", type=int, choices=GROUPS, required=True)
    args = parser.parse_args()
    stops = [read_at(args.seal, path(g, "stop")) for g in range(args.through + 1)]
    design, code = stops[0]["design_seal"], stops[0]["code_seal"]
    frozen = frozen_inputs(design, code, args.seal)
    case = origin()
    totals, sign_totals, evidence_totals, streams = Counter(), Counter(), Counter(), []
    for g, stop in enumerate(stops):
        require(stop["design_seal"] == design and stop["code_seal"] == code, "The stopped physical stream uses a different executable seal")
        raw = read_at(args.seal, path(g, "physical"))
        suffix, payers, clock = checked_trace(case, g, raw, stop)
        actual = measured(case, suffix, payers)
        said = read_at(args.seal, path(g, "readings"))
        first_fork(case, said)
        require(said["end"] == stop["end"] and said["decision"] == stop["winner"], "The issued reader and physical observer disagree about their stop")
        counts, signs = reconcile_count(said, actual)
        certificate_totals = live_payment_records(case, suffix, said, actual)
        w = winner(actual)
        equal(w, stop["winner"], "earliest actual eleven-arm witness")
        require(w is None or g == args.through, "A later seed advanced past a confirmed ordered stop")
        disp = clock["dispositions"]
        counts.update(new_offers=clock["raw_draws"], accepted=len(suffix), rejected=disp.get("rejected", 0), repeated_offers=disp.get("repeat", 0),
                      streams=1, new_distinctions=len(names(case["stage"] + suffix)) - OLD_WIDTH,
                      births_with_exact_loss=len({row["birth"] for row in actual["exact_rows"]}))
        refs = {p: sha256(git_bytes(args.seal, p)).hexdigest()
                for p in (path(g, "physical"), path(g, "readings"), path(g, "stop"))}
        saved = save(f"stream-{g}-referee.json.gz", {"stream": g, "source_release": args.seal, "refs": refs, "stopped": stop,
                     "clock": clock, "measured": actual, "counts": counts, "signs": signs, "certificates": certificate_totals}, compressed=True)
        totals.update(counts)
        sign_totals.update(signs)
        evidence_totals.update(certificate_totals)
        streams.append({"g": g, "evidence": saved, "stop": stop, "scientific_tally": counts, "exact_physical_projection_counts": candidate_histogram(actual),
                        "source_closures": actual["first_literal_source_closures"], "first_payment_refusals": actual["first_paid_failures"],
                        "seven_only": actual["seven_only_candidates"], "canonical_candidates": [
                            {k: r[k] for k in ("birth", "knot", "axes", "lost", "conditions", "extra_unpaid_roles")} for r in actual["exact_rows"]]})
        print(g, counts, certificate_totals, saved, flush=True)
    aggregate = f"{ARTIFACTS}/summary.json"
    if run(["git", "cat-file", "-e", f"{args.seal}:{aggregate}"], cwd=ROOT, capture_output=True).returncode == 0:
        full = read_at(args.seal, aggregate)
        if len(full["streams"]) == len(stops):
            equal(full["counts"], totals, "aggregate census over the stopped tapes")
    print(save("replay_referee.json", {"science_seal": args.seal, "design_seal": design, "executable_seal": code, "source_input_sha256": frozen,
                                         "counts": totals, "signed_counts": sign_totals, "witness_audit": evidence_totals,
                                         "streams": streams, "bounded_physical_replay": True}))


if __name__ == "__main__":
    main()
