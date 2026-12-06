"""Reconcile the sealed result with the separate census and evaluate its full certificates."""

import argparse
from collections import Counter
from fractions import Fraction
import gzip
from hashlib import sha256
import json
from resource import RLIMIT_AS, RUSAGE_SELF, getrusage, setrlimit
from subprocess import run
from time import perf_counter

from audit398 import closing_key, concise, without_zero
from source398 import HERE, H_SCIENCE, I, MARK, MOVED, NEUTRAL, ROOT, ROUTES, W, W_WORDS, exact_fraction, fresh_status, opening, raw_mass, save, spellings
from chronology370 import names
from relations370 import FLIP, Project, digest, git_bytes, literal_state, mask, obeys, read_at, require, word
from replay385 import equal
from score398 import ORIGINAL_MASK, PRIMARY, SLOT, change, loss, target


FAMILY = f"{I}-E001_next_grown"
PRIMARY_FILE = f"artifacts/{I}/{FAMILY}/census.json.gz"


def check_archive(audit, issue, issue_seal):
    design = audit["immutable_source_and_issue"]["design_commit"]
    auth = issue["authority"]
    contract_path = f"experiments/{I}/{FAMILY}/contract.json"
    equal((auth["contract"]["commit"], auth["contract"]["path"], auth["design"]["path"], auth["code"]["path"]),
          (design, contract_path, f"research/{I}/preregistration.md", f"experiments/{I}/{FAMILY}/census.py"), "frozen I authority and label")
    for ref in (*auth.values(), *issue["summary"]["frozen_source"]):
        raw = git_bytes(ref["commit"], ref["path"])
        require(sha256(raw).hexdigest() == ref["sha256"], "An exact issued input changes its committed content")
        run(["git", "merge-base", "--is-ancestor", ref["commit"], issue_seal], cwd=ROOT, check=True)
    contract = read_at(design, contract_path, auth["contract"]["sha256"])
    require(contract["status"] == "Frozen" and contract["input_revision"].startswith(H_SCIENCE)
            and issue["summary"]["new_draws"] == audit["new_draws"] == 0, "The sources or declared sampling authority differ")
    for path, expected in contract["input_sha256"].items():
        use = design if path == contract["preregistration"] else contract["input_revision"]
        require(sha256(git_bytes(use, path)).hexdigest() == expected, "A sealed H input differs from I's contract")
    return auth


def exact_event(given, start, law, payer, age, passes=True):
    require(given["origin"] == "finite_census" and given["drawn"] is False and given["raw_draw"] is None,
            "An enumerated spelling is presented as a free draw")
    equal((given["birth"], given["absolute_birth"], given["local_birth"], given["birth_offset"], given["held_pair"], given["knot"], given["third"],
           given["verdict"], given["payer_roster_indices"], given["stage_sha256"]),
          (age, age, age - 58, 58, payer, law, next(x for x in law if x not in payer), "accepted" if passes else "rejected",
           spellings(start)[payer], digest(start + (law,))), "the exact payer, old-or-fresh third, full roster and licensed timing")


def note_gate(vote, prior, offered, payer, expected, totals):
    raw = prior.paid
    law, pair = prior.names(offered), prior.names(payer)
    yes = vote["passes"]
    issued_pair = vote["mapped_pair"] if "mapped_pair" in vote else vote["mapped_drawn"]
    require(yes == expected and tuple(vote["mapped_knot"]) == law and tuple(issued_pair) == pair,
            "An issued gate isn't for the independently audited chronology")
    donors = spellings(raw).get(pair, [])
    has_payer = bool(donors)
    if "mapped_pair" in vote:
        equal(vote.get("donors") or [], donors, "the menu comparison's exact physical payer sponsorship")
    else:
        require(vote["drawn_held"] == has_payer and tuple(vote["required_payer"]) == pair
                and vote["before_sha256"] == digest(raw), "An arm's exact required payer or preceding roster is mislabelled")
    gate_row = vote.get("gate")
    if not has_payer:
        require(not yes and gate_row is None, "An unsupported comparison claims a whole-stage pass")
        totals["closing_payments_missing_exact_pair"] += 1
        return
    future = raw + (law,)
    require(gate_row is not None and gate_row["passes"] == yes and gate_row["ordered_stage_sha256"] == digest(future),
            "The issued compressed gate is not the exact roster queried independently")
    if not yes:
        axes, value = tuple(gate_row["missing_triple"]), gate_row["missing_word"]
        require(len(axes) == 3 and tuple(sorted(set(axes))) == axes and set(axes) <= names(future)
                and (axes not in future or len(set(value)) == 2), "An issued refusal cites a word the gate does not require")
        with Project(raw) as before, Project(future) as after:
            require(before.obtain(axes, value) is not None and after.obtain(axes, value) is None,
                    "The issued refusal's required word is not actually lost")
        totals["independently_tested_closing_missing_word_certificates"] += 1
    totals["closing_paid_whole_stage_successes"] += yes


def validate_state(state, roster, axes, value, counter, erased=None, original=None):
    n = int(state, 16)
    require(n & ~mask(names(roster)) == 0 and (original is None or n & ORIGINAL_MASK == int(original, 16)),
            "A model sets an absent distinction or reports a different complete original input")
    literal_state(n, roster, axes, value, erased)
    counter["issued_complete_state_payloads_checked"] += 1
    return n


def compare_panel(own, issued):
    equal((own["axes"], own["words"], own["gates"], own["raw_primary"], own["raw_strongest"]),
          (issued["axes"], issued["words"], issued["gates"], issued["raw_primary"], issued["raw_strongest"]),
          "both signs' independent exact decision and distinct old mate conditions")
    for val, case in issued["signed"].items():
        s = own["signed"][val]
        cohort = case["intact_siblings"]
        equal((s["source_sign"], s["gates"], s["intact_complete_original_count"], s["intact_complete_originals_sha256"], s["intact_complete_sibling_count"]),
              (case["source_sign"], case["gates"], cohort["cohort"], digest(sorted(int(row["original_input"], 16) for row in cohort["rows"])),
               sum(row["after_sibling"] is not None for row in cohort["rows"])), "the exact identities of all signed complete-original siblings")
        for role, v in case["restorations"].items():
            actual = s["restorations"][role]
            equal((actual["count"], actual["only_aligned"], actual["required_word"], actual["originals_sha256"], actual["bypass_example"] is not None),
                  (v["count"], v["only_aligned"], v["expected_source_word"], digest(sorted(int(u, 16) for u in v["originals"])), v["bypass"] is not None),
                  "the exact identities of all six released original cohorts and source-only reimposition")
        for role, detail in case["fixed_mates"].items():
            mate = s["fixed_mates"][role]
            count = detail["post_dual_reversal_count"] if role == "omit_64" else detail["counts"].get("same_h_reversal", 0)
            equal(mate["post_count"], count, "the true signed matched-original mate count")
            if role == "omit_64":
                equal(mate["pre_same_h_count"], detail["pre_same_h_count"], "the separate newest preuse sensitivity")


def certificates(w, owner, source, intro_law, arms, stats):
    found = owner["fully_checked_closing"]
    knot, payer, _ = closing_key(found)
    before = source["stage"] + (intro_law,)
    after = before + (knot,)
    config = source["configuration"]
    exact_event(w["offer"], before, knot, payer, MARK + 2)
    require(w["observed_draw"] is False and w["participant_origins"] == {"original": [], "upper_grown": list(knot), "new_after_64": [48]},
            "A closing appearance uses original or mislabelled names")
    require(w["offer"]["payer_roster_indices"] == [len(before) - 1], "The required exact pair is not held by the fresh introduction alone")
    for role, a in arms.items():
        g = w["earlier_full_gates"][role]
        require(g["passes"] and g["ordered_stage_sha256"] == digest(a.arm.paid), "The winner's first full issued gate changes the independent roster")
        vote = w["closing_payments"][role]
        require(vote["specified_payer_used"], "A winning comparator substitutes the named chronological payer")
        note_gate(vote, a.arm, knot, payer, True, stats)
    row, = w["signed_readings"]
    mine, = found["panels"]
    compare_panel(concise(mine), row)
    require(row["all_twenty"] and row["primary"] and row["strongest"] and row["canonical"]["is_knot"] and found["canonical"]["is_knot"]
            and row["holder_birth"] == MARK + 1 and row["birth"] == MARK + 2 and row["holder"] == 48,
            "A new signed reading does not pass the full registered knot or chronology tests")
    az = tuple(row["axes"])
    for val, detail in row["signed"].items():
        sov = change(val, SLOT)
        for r in detail["intact_siblings"]["rows"]:
            u = r["original_input"]
            validate_state(r["before"], before, az, val, stats, original=u)
            validate_state(r["after_sibling"], after, az, sov, stats, original=u)
            validate_state(r["any_intact"], after, (), "", stats, original=u)
        for role, returns in detail["restorations"].items():
            original_cut = arms[role].arm.bare + (knot,)
            an, expected = config["axes"][ROUTES[role]], returns["expected_source_word"]
            omitted, = set(after) - set(original_cut)
            for u, model in returns["originals"].items():
                v = validate_state(model["state"], original_cut, az, val, stats, omitted, u)
                require(word(v, an) == expected == model["source_word"], "A restoring model bypasses the reported old sign")
            if role not in MOVED:
                continue
            raw_matches = detail["fixed_mates"][role]["rows"]
            own_matches = mine["signed"][val]["fixed_mates"][role]["states"]
            equal(sorted(raw_matches), sorted(own_matches), "every complete original eligible for the fixed mate comparison")
            for u, r in raw_matches.items():
                validate_state(r["restored"], original_cut, az, val, stats, omitted, u)
                own_mate = own_matches[u]
                if role == "omit_64":
                    expected_47 = change(detail["source_sign"], SLOT)[SLOT]
                    for key, expected_word, roster, own_key in (("post_both_reversed", sov, after, "post"), ("pre_same_h_reversed_47", val, before, "pre")):
                        state = r[key]
                        require((state is None) == (own_mate[own_key] is None), "The paired-word record misstates an independent original's feasibility")
                        if state is not None:
                            v = validate_state(state, roster, az, expected_word, stats, original=u)
                            require(word(v, (47,)) == expected_47, "The newest original-matched state did not also reverse 47")
                else:
                    state = r["same_h"]
                    require((state is None) == (own_mate["post"] is None), "An older mate changes its complete original input feasibility")
                    if state is not None:
                        validate_state(state, after, az, change(val, az.index(MOVED[role])), stats, original=u)
        for role, view in row["paid_projections"].items():
            a = arms[role].arm.append(knot)
            paid = view["full_projection"]
            require(view["reached"] and paid["full_projection_exact"] and paid["real_name_map"] == list(a.names(range(49))),
                    "An issued match changes the complete real coordinate map")
            base_route = NEUTRAL.get(role, role)
            if base_route not in ROUTES:
                require(not view["restoring_paid_models"], "An intact arm with no omission claims a release")
                continue
            real_models = detail["restorations"][base_route]["originals"]
            lifted = view["restoring_paid_models"][val]
            equal(sorted(real_models), sorted(lifted), "all complete signed original inputs appear in the funded comparison")
            for u, did in lifted.items():
                full = validate_state(did, a.paid, a.names(az), val, stats, original=u)
                require(full == a.lift(int(real_models[u]["state"], 16)), "An issued private completion changes a retained full physical state")
    return (w["offer"]["birth"], az, row["words"])


def named_diagnostic(src, before, arms, issue, compiled):
    law, az = (12, 47, 48), target(48)
    payers = [pair for pair in spellings(before) if set(pair) < set(law)]
    if law in before or not payers:
        expect = "written_by_introduction" if law in before else "no_held_payer"
        equal(issue, {"status": expect}, "the archived H alternative's separate mechanical disposition")
        return expect
    after = before + (law,)
    with Project(before) as trial, Project(after) as next_trial:
        w0, w1 = trial.table(az), next_trial.table(az)
    removed = sorted(w0.keys() - w1.keys())
    equal((sum(1 << int(w, 2) for w in w0), sum(1 << int(w, 2) for w in w1), removed, sorted(payers)),
          (issue["before_mask"], issue["after_mask"], issue["lost"], sorted(map(tuple, issue["payers"]))), "the named unoffered H knot's exact table across alternate donors")
    if len(w0) != 16 or len(w1) != 14:
        equal(issue["status"], "no_exact_16_to_14", "the nominated H near case stays outside this study's exact target")
        return issue["status"]
    raw = {role: a.arm.bare + (law,) for role, a in arms.items() if role in ROUTES}
    exact = loss(before, after, raw, az, tuple(removed), src["configuration"])
    matched = [choice["payer"] for choice in compiled["qualifying"] if tuple(choice["knot"]) == law]
    expected = "qualified" if matched else "raw_only" if exact["raw_primary"] else "signed_miss"
    equal((issue["status"], issue["gates"], issue["qualified_payers"]), (expected, exact["gates"], matched), "the nominated H case across all eligible introductions")
    for val, s in exact["signed"].items():
        got = issue["signed"][val]
        equal((got["original_sibling_count"], got["all_siblings"], got["origins_by_omission"], got["newest"]["post_dual_reversal_count"], got["newest"]["pre_same_h_count"]),
              (s["intact_siblings"]["cohort"], s["intact_siblings"]["all_survive"], {k: r["count"] for k, r in s["restorations"].items()},
               s["fixed_mates"]["omit_64"]["count"], s["fixed_mates"]["omit_64"]["pre_same_h_count"]), "the independent signed near-case counts on each donor")
    return expected


def compare_all(src, audit, issue):
    master, checks, named, winners = src["stage"], Counter(), Counter(), []
    marked = {(r["intro_rank"], closing_key(r["fully_checked_closing"])): r for r in audit["qualified"]}
    official = issue["summary"]
    counts = audit["census_counts"]
    equal((len(issue["all_donors"]), official["introductions"], official["physical_introductions"], official["all_twenty_introductions"],
           official["all_twenty_intro_reuse_universe"], official["physical_nonsyntax_old_reuse_spellings"], official["qualified_spellings"],
           official["distinct_qualified_knot_paths"], official["conditional_consecutive_raw_mass"], official["qualified_closing_participant_counts"]),
          (188, counts["payers"], counts["physical_intros"], counts["all_twenty_intros"], audit["menu_direct_offer_counts"]["available_old_third_spellings"],
           counts["physical_intros"] * 279, counts["matching_spellings"], audit["qualifying_distinct_two_knot_histories"], audit["complete_two_consecutive_raw_offer_mass"], {"3": 6}),
          "the full sealed authority, one-root width, lawful denominators, all positives and probability")
    total = Fraction()
    for own, row, payer in zip(audit["entries"], issue["all_donors"], sorted(spellings(master)), strict=True):
        intro = row["introduction"]
        law, arms, findings, _ = fresh_status(src, payer)
        exact_event(intro["offer"], master, law, payer, MARK + 1, own["physical"])
        equal((own["rank"], own["payer"], own["knot"], own["physical"], own["all_twenty"], own["first_spelling_raw_mass"]),
              (row["rank"], payer, law, intro["physical_legal"], intro["all_paid"], intro["exact_raw_mass"]), "the complete payer-sorted introduction order and gates")
        for role, q in intro["payments"].items():
            independent = findings[role]
            equal((q["mapped_payer"], q["mapped_knot"], q["passes"], q.get("donor_indices", [])),
                  (independent["mapped_payer"], independent["mapped_knot"], independent["passes"], independent["donor_indices"]), "each mapped introductory exact-payer vote")
            if q.get("obstruction"):
                equal(sorted(v["common_pair"] for v in q["obstruction"]), sorted(independent["obstructions"]), "every claimed fresh-name gate obstruction")
            checks["intro_payments_compared"] += 1
        require(own["physical"] == (row["old_reuse_spellings"] == 279), "An illegal branch consumes the physical offer denominator")
        produced, compiled = row["menu"], own.get("menu")
        if not own["all_twenty"]:
            require(produced is None and compiled is None and not row["witnesses"] and row["qualified_consecutive_raw_mass"] == [0, 1],
                    "The issued result continues after a failed exact introduction")
            continue
        before = master + (law,)
        eq = (digest(before), len(spellings(before)), len(names(before)), [48])
        equal(tuple(produced[k] for k in ("pre_stage_sha256", "held_pairs", "width", "eligible_holders")), eq, "the funded stage and one new, actually reused eligible name")
        equal((produced["structural_candidate_knots"], without_zero(produced["signed_counts"]), without_zero(produced["rejections"]), produced["exact_raw_mass"]),
              (len(compiled["structural_closing_knots"]), without_zero(compiled["signed_counts"]), without_zero(compiled["rejections"]),
               compiled["exact_raw_mass_at_this_stage"]), "each old-only closing menu and every signed rejection count")
        branch = Fraction(*intro["exact_raw_mass"]) * Fraction(*compiled["exact_raw_mass_at_this_stage"])
        equal(exact_fraction(branch), row["qualified_consecutive_raw_mass"], "each branch's raw mass under the native weighting")
        total += branch
        named[named_diagnostic(src, before, arms, row["named_12_47_48"], compiled)] += 1
        by_exact = {(tuple(q["knot"]), tuple(q["words"])): q for q in compiled["exact"]}
        if miss := produced["nearest_signed_miss"]:
            compare_panel(by_exact[tuple(miss["knot"]), tuple(miss["words"])], miss)
            checks["per_intro_nearest_exact_signed_panels_checked"] += 1
        for field, own_field in (("qualified", "qualifying"), ("raw_signed_but_unpaid", "raw_signed_unpaid")):
            original_by_key = {closing_key(q): q for q in compiled[own_field]}
            shown = produced[field]
            equal(sorted(original_by_key), sorted(map(closing_key, shown)), "all signed terminal physical spellings including aliases and failures")
            for choice in shown:
                key = closing_key(choice)
                item = original_by_key[key]
                equal({k: v["passes"] for k, v in choice["arms"].items()}, item["exact_whole_stage_passes"], "every signed candidate's twenty chronological gates")
                for role, result in choice["arms"].items():
                    note_gate(result, arms[role].arm, key[0], key[1], item["exact_whole_stage_passes"][role], checks)
                for p in choice["panels"]:
                    compare_panel(by_exact[key[0], tuple(p["words"])], p)
        for w in row["witnesses"]:
            event = w["offer"]
            k2, p2 = tuple(event["knot"]), tuple(event["held_pair"])
            key = (row["rank"], (k2, p2, event["third"]))
            entry = marked.pop(key)
            facts = certificates(w, entry, src, law, arms, checks)
            prob = Fraction(*raw_mass(master, payer, 48)["raw_mass"]) * Fraction(*raw_mass(before, p2, event["third"])["raw_mass"])
            equal(exact_fraction(prob), entry["two_consecutive_raw_offer_mass"], "each independent raw path probability")
            winners.append({"birth65_payer": payer, "birth66_payer": p2, "birth66_knot": k2, "reading": facts, "raw_probability": exact_fraction(prob)})
        checks["full_signed_menus_compared"] += 1
    equal(named, official["named_counts"], "the H named-closure counterfactual measured across all funded intros")
    require(not marked and len(winners) == 6 and exact_fraction(total) == [27, 87514000] and sum(Fraction(*w["raw_probability"]) for w in winners) == total,
            "The issued census skips conditional certified paths or double counts spellings")
    return {"new_draws": 0, "base_checksum": digest(master), "checks": checks, "named_H_near_case": named,
            "qualified_paths": winners, "raw_two_offer_mass": exact_fraction(total)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seal", required=True)
    opt = parser.parse_args()
    setrlimit(RLIMIT_AS, (3 << 30, 3 << 30))
    began = perf_counter()
    local_bytes = (HERE / "census66_referee.json.gz").read_bytes()
    own = json.loads(gzip.decompress(local_bytes))
    issued_raw = git_bytes(opt.seal, PRIMARY_FILE)
    issue = json.loads(gzip.decompress(issued_raw))
    authority = check_archive(own, issue, opt.seal)
    report = compare_all(opening(), own, issue)
    report["sealed_scientific_result"] = {"commit": opt.seal, "file": PRIMARY_FILE, "sha256": sha256(issued_raw).hexdigest(), "authority": authority}
    report["independent_census_sha256"] = sha256(local_bytes).hexdigest()
    report["elapsed_seconds"] = round(perf_counter() - began, 3)
    report["peak_resident_KiB"] = getrusage(RUSAGE_SELF).ru_maxrss
    print(save("issued_referee.json", report))
    print(dict(report["checks"]))
