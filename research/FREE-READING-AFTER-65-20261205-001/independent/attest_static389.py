"""Compare all issued static verdicts and the single detailed witness to independent checks."""

import argparse
from collections import Counter
from hashlib import sha256
import gzip
import json

from clock389 import path
from origin389 import HERE, MARK, digest, origin, read_at, require, save
from payment381 import audit_layout
from relations370 import Project, held
from replay385 import equal
from replay389 import RENAMED, certificate_returns, certificate_siblings, certificate_switch, gates_of
from source389 import omit
from static389 import SCIENCE, snapshots


def bytes_at(file, expected_hash):
    contents = (HERE.parent / file).read_bytes()
    require(sha256(contents).hexdigest() == expected_hash, "A peer artifact changed after verification was requested")
    return contents


def arm_verdicts(papers, own):
    named = own["paid_stage_tip_checks"]
    for role, written in papers.items():
        k = RENAMED.get(role, role)
        exact = named[k]
        equal((written["mapped_knot"], written["mapped_payer"], written["before_sha256"], written["payer_donor_indices"], written["passes"]),
              (exact["law"], exact["payer"], exact["before_sha256"], exact["donors"], exact["passes"]),
              "every issued payer alias, stage identity, donor and verdict")


def joint_ledger(verified, funding, signed):
    fields = ("stream", "birth", "knot", "payer")

    def position(d):
        return d["stream"], d["birth"], tuple(d["knot"]), tuple(d["payer"])

    paid = {position(row): row for row in funding}
    measured = {position(row): row for row in signed["attempts"]}
    winners = []
    for x in verified:
        key = position(x)
        recorded = paid.pop(key)
        for label in ("physical", "governing_ten", "all_fourteen", "same_actual_pair"):
            equal(x[label], recorded[label], "all-issued payment census decisions")
        arm_verdicts(recorded["arms"], x)
        matches = [(r[0], r[2]) for r in x["actual_offers_on_that_law"] if tuple(r[2]) == key[-1]]
        require(len(matches) == len(recorded["recorded_matching_raw_draws"]), "A static paying option is attached to a different raw proposal")
        if not x["all_fourteen"]:
            continue
        tests = measured.pop(key)
        for checked, claimed in zip(x["exact"], tests["exact_cases"], strict=True):
            d = checked["data"]
            for k in ("holder", "holder_birth", "axes", "slot", "words", *fields):
                equal(claimed[k], x[k] if k in fields else d[k], "verified paid exact loss identity")
            equal(checked["gates"], claimed["gates"], "all signed and stronger paid outcomes")
            if checked["gates"]["primary"]:
                winners.append(x)
    require(not paid and not measured and len(winners) == len(signed["passing"]) == 1, "Some claimed options did not receive independent decisions")
    return winners[0]


def check_witness(case, verified, issue):
    g, age = verified["stream"], verified["birth"]
    claim = issue["case"]
    raw = read_at(SCIENCE, path(g, "physical"))
    reader = read_at(SCIENCE, path(g, "readings"))
    require((g, age) == (7, 99) and issue["inherited_source"] == raw["origin"]
            and digest(issue["real_prefix_before_tip"][:MARK]) == raw["origin"]["events_sha256"],
            "The detailed witness uses another licensed source or physical stage")
    equal(issue["lower"], case["base"], "fixed lower layer")
    equal(issue["real_prefix_before_tip"][MARK:], raw["accepted_events"][:age - MARK - 1], "every retained actual age before the tip")
    actual = raw["accepted_events"][age - MARK - 1]
    equal(issue["raw_before_tip"], raw["raw"][:actual["raw_draw"] - 1], "actual raw rows preceding the alternate write")
    offer = issue["alternative"]
    require(offer["birth"] == offer["absolute_birth"] == age and tuple(offer["held_pair"]) == tuple(actual["held_pair"]) == (25, 58)
            and tuple(offer["knot"]) == (25, 46, 58) and offer["third"] == 46 and actual["third"] == 34
            and verified["actual_offers_on_that_law"] == [],
            "The verified alternate is attached to a different or already drawn law")
    complete = issue["all_comparisons_after_65"]
    equal(complete[:-1], reader["retained_steps"][:age - MARK - 1], "all earlier paid stages in the issued witness")
    earlier = json.loads(gzip.decompress((HERE / f"stream-{g}-referee.json.gz").read_bytes()))
    old, snapshots_for_target = snapshots(case, raw, earlier, {age})[age]
    law, payer = tuple(offer["knot"]), tuple(offer["held_pair"])
    scopes = case["base"] + old
    tip = scopes + (law,)
    require(offer["stage_sha256"] == digest(tip) and offer["payer_roster_indices"] == [127],
            "The lawful alternate does not use the published native payer and donor")
    live = {name: variant.arm.append(law) for name, variant in snapshots_for_target.items()}
    expected = verified["paid_stage_tip_checks"]
    for label, compared in complete[-1]["arms"].items():
        pay = expected[RENAMED.get(label, label)]
        equal((compared["mapped_knot"], compared["required_payer"], compared["before_sha256"], compared["passes"]),
              (pay["law"], pay["payer"], pay["before_sha256"], pay["passes"]), "issued witness's complete fourteen-branch tip")
    layouts = {k: audit_layout(arm) for k, arm in live.items()}
    stage, raw_cuts = omit(case, old + (law,))
    selected, = verified["exact"]
    a = selected["data"]
    equal(a["axes"], claim["axes"], "witness target axes")
    equal(a["words"], claim["words"], "witness signed lost words")
    require(issue["canonical"]["is_knot"] and a["native_K1_K3"]["is_knot"], "The canonical allowed relation does not reproduce")
    checked = Counter()
    for s in a["words"]:
        d = issue["signed"][s]
        equal(gates_of(a, s), d["gates"], "every signed gate, including the stronger fixed h and 46 mate")
        certificate_siblings(d["intact_siblings"], a["intact_original_siblings"][s], stage, a["axes"], s, live, checked)
        certificate_returns(d["restorations"], a, stage, raw_cuts, a["axes"], s, live, checked)
        for mate, datum, recent in (("same_original_mates_65", "immediate_65_fixed_originals", True),
                                    ("older_same_original_mates_58", "older_58_fixed_originals", False)):
            certificate_switch(d[datum], a[mate][s], stage, a["axes"], s, a["slot"], live, raw_cuts, checked, recent)
    return {"complete_models_independently_verified": checked["states"], "actual_retained_b389_births_before_tip": len(complete) - 1,
            "exact_full_real_projections": layouts, "actual_drawn_pair": actual["held_pair"], "actual_drawn_third": actual["third"],
            "alternative_third": 46, "alternate_was_absent_at_that_stage": True}


def near77(case, own):
    observed = read_at(SCIENCE, path(7, "physical"))
    old = case["births"] + tuple(map(tuple, observed["births"][:77 - MARK - 1]))
    selected = [r for r in own if r["stream"] == 7 and r["birth"] == 77 and r["all_fourteen"]]
    require(len(selected) == 2 and {tuple(r["knot"]) for r in selected} == {(13, 44, 51), (13, 46, 51)},
            "The two same-payer near cases differ")
    result = {}
    for r in selected:
        match, = r["exact"]
        view = match["data"]
        law = tuple(r["knot"])
        result[str(law)] = reports = {}
        for when, births in (("before", old), ("counterfactual", old + (law,))):
            _, branches = omit(case, births)
            entry = reports[when] = {}
            for label in ("remove_65", "remove_58", "omit_D", "omit_J"):
                with Project(branches[label][0]) as read:
                    entry[label] = {s: [b for b in "01" if read.obtain(view["axes"], s, held((13,), b)) is not None]
                                    for s in view["words"]}
        for s in view["words"]:
            bit = s[view["slot"]]
            for earlier_cut in ("remove_58", "omit_D", "omit_J"):
                equal((reports["before"][earlier_cut][s], reports["counterfactual"][earlier_cut][s]), ([bit], []),
                      "all older routes already force the closed target's other partner")
            equal(reports["counterfactual"]["remove_65"][s], [str(1 - int(bit))], "local S-only return survives with 13 opposite h")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--payment", required=True)
    parser.add_argument("--signed", required=True)
    parser.add_argument("--witness", required=True)
    args = parser.parse_args()
    payment = json.loads(bytes_at("one_birth_payment/result.json", args.payment))["evidence"]
    signed = json.loads(bytes_at("one_birth/result.json", args.signed))
    witness, = json.loads(gzip.decompress(bytes_at("one_birth/witnesses.json.gz", args.witness)))
    uncompressed = gzip.decompress((HERE.parent / "one_birth_payment/receipts.json.gz").read_bytes())
    require(sha256(uncompressed).hexdigest() == payment["per_arm_receipts_sha256"], "The issued payer details fail their reference digest")
    ours = json.loads(gzip.decompress((HERE / "static_referee.json.gz").read_bytes()))
    require(ours["science_seal"] == payment["release"] == signed["release"] == SCIENCE, "A comparison certificate uses a different physical tape")
    got = joint_ledger(ours["alternative_receipts"], json.loads(uncompressed), signed)
    case = origin()
    proof = check_witness(case, got, witness)
    missed = near77(case, ours["alternative_receipts"])
    print(save("static_issued_referee.json", {"science_seal": SCIENCE, "inputs_sha256": vars(args),
          "all_56_payers_and_all_8_signed_rows_reconciled": True, "one_verified_retrospective_primary": witness["case"],
          "complete_witness_checks": proof, "same_actual_pair_b77_older_route_failure": missed, "no_additional_draws": True}))
    print(proof["complete_models_independently_verified"], missed)
