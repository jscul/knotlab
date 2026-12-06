"""Independently replay the exact issued two- and four-birth censuses."""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from subprocess import run

from pilot394 import (
    ROOT, exact_fraction, fresh_obstruction, independent_arms, output, raw_mass, spellings,
)
from count import enumerate_menu, first_layout, second_layout
from chronology370 import names, native_pairs
from origin387 import MARK, OLD_STAGE, origin
from payment381 import audit_layout, matched_N
from relations370 import digest, git_bytes, read_at, require
from replay385 import equal
from retained_originals import Comparison, gate


def triple_offer(payer, third):
    return tuple(sorted((*payer, third)))


def offered(row):
    law, payer = tuple(row["knot"]), tuple(row["payer"])
    third, = set(law) - set(payer)
    require(row.get("third", third) == third, "A paid spelling changes the actual third")
    return law, payer, third


def panel(row):
    return row["holder"], row["holder_birth"], row["slot"], tuple(row["axes"]), tuple(sorted(row["lost"]))


def native_static_introduction(stage, arms, age, payer, issue, *, crosscheck_all):
    width = max(names(stage)) + 1
    law = triple_offer(payer, width)
    raw = raw_mass(stage, payer, width)
    actual = issue["offer"]
    equal((actual["knot"], actual["held_pair"], actual["third"], actual["birth"], actual["payer_roster_indices"]),
          (law, payer, width, age, raw["sponsors"]), "every exact fresh raw offer, native first supports and absolute birth")
    equal((actual["drawn"], actual["raw_draw"]), (False, None), "enumerated offers have no random-draw position")
    require(actual["stage_sha256"] == digest(stage + (law,)), "The enumerated introduction changes its physical predecessor")
    equal(issue["exact_raw_mass"], raw["raw_mass"], "the uniform fresh spellings")
    compare = {name: a.clone() for name, a in arms.items()}
    verdict = {}
    sat_checked = 0
    for label, arm in compare.items():
        found = issue["payments"][label]
        initial = arm.arm
        reduced, pay = initial.names(law), initial.names(payer)
        equal((found["mapped_knot"], found["mapped_payer"]), (reduced, pay), "the exact native payer inside each comparison")
        evidence = spellings(initial.paid)
        donors = evidence.get(pay, [])
        witnesses = fresh_obstruction(initial.paid, pay) if donors else []
        decision = bool(donors and not witnesses)
        if crosscheck_all or label == "physical":
            result = arm.write(age, law, payer, exact=True)
            require(result["passes"] == decision, "A whole-stage SAT calculation disagrees with the exact fresh-projection criterion")
            sat_checked += bool(donors)
        elif decision:
            arm.arm = initial.append(law)
        require(decision == found["passes"], "The issued fresh screen disagrees with the independent fresh-projection criterion")
        if not donors:
            require(found["reason"] == "same_payer_unavailable", "The omitted comparison silently substitutes another payer")
        else:
            equal(found["donor_indices"], donors, "all native payer occurrences before the fresh birth")
            if witnesses:
                require(found["reason"] == "required_mixed_word_lost",
                        "New-name gate refusal was confused with old-state projection or a payer failure")
                shown = []
                for item in found["obstruction"]:
                    x, y = item["common_pair"]
                    i, j = item["stage_indices"]
                    equal((initial.paid[i], initial.paid[j]), (tuple(sorted((x, y, pay[0]))), tuple(sorted((x, y, pay[1])))),
                          "both written old companion knots in every issued mixed-word obstruction")
                    shown.append((x, y))
                equal(sorted(shown), sorted(witnesses), "all exact paired ternary obstructions")
        verdict[label] = decision
    equal((issue["physical_legal"], actual["verdict"]),
          (verdict["physical"], "accepted" if verdict["physical"] else "rejected"), "every physical fresh gate and disposition")
    equal(issue["all_paid"], all(verdict.values()), "every eleven- or fourteen-history introduction eligibility")
    return law, raw, verdict, compare, sat_checked


def menu_claims(stage, later, arms, meta, declared):
    got = enumerate_menu(stage, {later: meta["mark"] + 1}, arms, meta)
    equal((got["width"], got["pairs"], got["mass"], got["structural"]),
          (declared["width"], declared["distinct_held_pairs"], declared["exact_raw_mass"], declared["structural_candidates"]),
          "the complete signed structural and payer-weighted menu")
    equal(got["permanent_zero"], declared["permanent_zero"], "all irreversible source-menu closures")
    equal(sorted((tuple(x["knot"]), sorted(map(panel, x["panels"]))) for x in got["raw"]),
          sorted((tuple(x["knot"]), sorted(map(panel, x["panels"]))) for x in declared["pure_signed"]),
          "exact signed target loss, original sibling and omission eligibility for every contender")
    found = {offered(x): sorted(map(panel, x["panels"])) for x in got["qualified"]}
    shown = {offered(x): sorted(map(panel, x["panels"])) for x in declared["qualified"]}
    equal(sorted(found.items()), sorted(shown.items()), "all and only exact paid first- or second-transfer spellings")
    equal(sorted(offered(x) for x in got["refused"]), sorted(offered(x) for x in declared["refused_signed_spellings"]),
          "all monitoring failures among exact signed payer spellings")
    require(len(found) == len(got["qualified"]) == len(declared["qualified"]), "A raw pair/third offered once is counted once per panel")
    return got, found


def check_match(case, old, roster, law, payer, nominated, shown):
    stage = roster + (law,)
    fresh, log = matched_N(roster, law, payer, case["source"], case["repeated"], nominated["axes"])
    eligible, examples = log["ranked"], log["attempts"]
    equal(shown["eligible_anchor_count"], len(eligible), "eligible original pair count at the new mark")
    equal(len(shown["local_anchor_attempts"]), len(examples), "number of prespecified trials to prepare the mark")
    for a, b in zip(examples, shown["local_anchor_attempts"], strict=True):
        equal((a["rank"], a["anchors"], [x["passes"] for x in a["written"]]), (b["rank"], b["anchors"], [x["passes"] for x in b["writes"]]),
              "unchanged ordered sponsors and each whole-stage gate")
        if "fresh_true" in a:
            equal((a["fresh_true"]["passes"], a["fresh_null"]["passes"]),
                  (b["forks"]["fresh_true"]["passes"], b["forks"]["fresh_null"]["passes"]), "both fork gates after the same sponsors")
    expected = "funded_local_source" if fresh is not None else "all_local_pairs_refused" if eligible else "no_disjoint_held_original_pair"
    equal(shown["preparation_status"], expected, "new matched preparation outcome")
    if fresh is None:
        require(shown["local_preparation"] is None, "The issued enrollment reports a failed local comparison as qualified")
        return None
    chosen = log["first_success"]
    third = next(v for v in law if v not in payer)
    w = len(names(roster))
    equal(shown["local_preparation"],
          {"rank": chosen["rank"], "anchors": chosen["anchors"], "private_names": (w, w + 1), "drawn_third": third,
           "true_knot": law, "null_knot": (third, w, w + 1)},
          "first admissible private pair, unchanged actual third, and exact true/neutral forks")
    for label, row in fresh.items():
        audit_layout(row)
        require(row.bare == (stage if label == "fresh_true" else roster), "An enrolled comparison has the wrong complete real projection")
    labels = ("omit_use_two", "fresh_true_use_two", "fresh_null_use_two") if "omit_mark" in old else (
        "omit_mark", "fresh_true_mark", "fresh_null_mark")
    onward = old | {k: Comparison(fresh[v]) for k, v in zip(labels, ("omit_N", "fresh_true", "fresh_null"), strict=True)}
    require(len(onward) == len(old) + 3, "A new mark reused a previous role name")
    return onward


def inspect_window(case, root, arms, config, issued):
    require(issued["phase"] == config["phase"] and issued["source_birth"] == config["mark"]
            and issued["source_stage_sha256"] == digest(root), "The proposed census opens an alternate source or mark")
    payers = sorted(native_pairs(root))
    equal(len(payers), issued["fresh_spellings"], "all native fresh proposals at the root of this minimum window")
    raw_counts, obs = Counter(), []
    raw_total = Fraction()
    prepared_total = Fraction()
    continued = {}
    resolved = defaultdict(int)
    for i, (payer, row) in enumerate(zip(payers, issued["rows"], strict=True)):
        age = config["mark"] + 1
        check_all = config["phase"] == 1 or i in (0, len(payers) - 1) or bool(row["mark_preparations"])
        intro, first_mass, v, prepared, sat = native_static_introduction(root, arms, age, payer, row["introduction"], crosscheck_all=check_all)
        resolved["fresh_stage_sat_crosschecks"] += sat
        resolved["fresh_stage_exact_arm_decisions"] += len(v)
        raw_counts.update(fresh_spellings=1, physical_fresh_spellings=v["physical"], paid_fresh_spellings=all(v.values()))
        missing = sorted(k for k, flag in v.items() if not flag)
        if missing:
            require(row["next_use_menu"] is None and not row["mark_preparations"], "A stopped introductory comparison scores a prospective mark")
            obs.append({"introduction": intro, "payer": payer, "physically_accepted": v["physical"], "failing_arms": missing})
            continue
        before = root + (intro,)
        menu, observed = menu_claims(before, intro[-1], prepared, config, row["next_use_menu"])
        marks = {tuple((tuple(ask["choice"][0]), tuple(ask["choice"][1]), ask["choice"][2])): ask for ask in row["mark_preparations"]}
        equal(sorted(marks), sorted(observed), "sealed mark/preparation entries for every exact payable offer")
        native = row.get("native_introduction_gates", {})
        if marks:
            equal(sorted(native), sorted(arms), "native replay of qualifying h introduction through every earlier comparison")
            for label, vote in native.items():
                a = prepared[label].arm
                equal((vote["passes"], vote["mapped_knot"], vote["required_payer"], vote["gate"]["ordered_stage_sha256"]),
                      (True, a.names(intro), a.names(payer), digest(a.paid)), "the exact chronological native introduction on each live arm")
        for spelling, panels in sorted(observed.items()):
            law, drawn, third = spelling
            mark = marks[spelling]
            holder, born, slot, axes, lost = min(panels)
            rank = {"birth": age + 1, "knot": law, "payer": drawn, "holder": holder, "holder_birth": born, "slot": slot,
                    "axes": axes, "words": lost}
            equal({k: mark["mark"][k] for k in rank}, rank, "earliest chronological holder and slot order and all current sign pins")
            if config["phase"] == 1:
                require(mark["mark"]["all_eleven_paid"] and mark["mark"]["governing_seven_paid"],
                        "A registered first mark lacks its inherited payments")
            else:
                require(mark["mark"]["all_fourteen_paid"] and mark["mark"]["governing_ten_paid"],
                        "A registered second mark lacks its inherited payments")
                voted = next(p for choice in menu["qualified"] if offered(choice) == spelling
                             for p in choice["panels"] if panel(p) == min(panels))
                expected_stronger = all(v["older_58_mate"] for v in voted["signed"].values())
                equal(mark["mark"]["stronger_older"], expected_stronger, "the older-58 fixed-original sensitivity")
            comp = {label: p.clone() for label, p in prepared.items()}
            require(all(p.write(age + 1, law, drawn, exact=True)["passes"] for p in comp.values()),
                    "A menu's exact lawful payer does not replay in every chronological arm")
            second_mass = raw_mass(before, drawn, third)
            path_mass = Fraction(*first_mass["raw_mass"]) * Fraction(*second_mass["raw_mass"])
            equal(mark["consecutive_raw_sequence_mass"], exact_fraction(path_mass), "the exact consecutive raw probability of this spelling history")
            next_arms = check_match(case, comp, before, law, drawn, rank, mark["preparation"])
            raw_total += path_mass
            prepared_total += path_mass if next_arms is not None else Fraction()
            resolved["marked"] += 1
            resolved["prepared"] += next_arms is not None
            if next_arms is not None and config["phase"] == 1:
                key = payer, spelling
                next_config = second_layout(axes, lost, holder, age + 1)
                continued[key] = {"stage": before + (law,), "arms": next_arms, "config": next_config, "mass": path_mass}
            obs.append({"introduction": intro, "payer": payer, "physically_accepted": True, "failing_arms": [], "next_mark": rank,
                        "raw_mass": exact_fraction(path_mass), "locally_prepared": next_arms is not None})
        if not observed:
            obs.append({"introduction": intro, "payer": payer, "physically_accepted": True, "failing_arms": [], "empty_monitored_menu": True})
    equal({k: issued[k] for k in raw_counts}, dict(raw_counts), "every fresh physical and monitored census count")
    equal((issued["qualified_consecutive_raw_sequence_mass"], issued["prepared_consecutive_raw_sequence_mass"]),
          (exact_fraction(raw_total), exact_fraction(prepared_total)), "unique raw probabilities and local preparation subtotals")
    return {"counts": dict(raw_counts), "mark_counts": dict(resolved), "raw_total": exact_fraction(raw_total),
            "prepared_raw_total": exact_fraction(prepared_total), "rows": obs}, continued


def sequence_id(record):
    first, close = record
    knot, payer, third = close
    return tuple(first), (tuple(knot), tuple(payer), third)


def authenticate(receipt, revision):
    design = receipt["seals"]["design"]
    revision_order = [design["commit"]]
    for ref in (design, *receipt["seals"]["code"]):
        data = git_bytes(ref["commit"], ref["path"])
        require(sha256(data).hexdigest() == ref["sha256"], "A frozen calibration, design or implementation identity moved")
        if ref != design:
            revision_order.append(ref["commit"])
    for a in set(revision_order):
        run(["git", "merge-base", "--is-ancestor", a, revision], check=True, cwd=ROOT)
    require(receipt["mode"] == "registered_census" and receipt["draws"] == 0, "A minimum-prefix study calls the physical sampler")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--seal", required=True)
    cli.add_argument("--artifact", required=True)
    opts = cli.parse_args()
    receipt = read_at(opts.seal, opts.artifact)
    authenticate(receipt, opts.seal)
    case = origin()
    require(digest(case["stage"]) == OLD_STAGE == receipt["source"]["stage_sha256"], "The issued cumulative probability starts from a different source")
    first, follow = inspect_window(case, case["stage"], independent_arms(case, 1), first_layout(), receipt["first"])
    require(first["counts"]["fresh_spellings"] == 176 and len(follow) == receipt["total_prepared_first_spellings"],
            "The root enumerator does not cover all of the 176 fresh paying-pair labels or dispositions")
    entries, total = [], Fraction()
    require(len(receipt["second"]) == min(len(follow), receipt["second_max_sources"]),
            "The released second-window ledger is neither complete nor the full frozen ordered prefix")
    for record, key in zip(receipt["second"], follow, strict=False):
        equal(sequence_id(record["after_first_path"]), key, "deterministic second-phase coverage order")
        data = follow[key]
        equal(record["raw_first_path_mass"], exact_fraction(data["mass"]), "precise first-path weighting")
        second, nothing = inspect_window(case, data["stage"], data["arms"], data["config"], record["sweep"])
        require(not nothing, "A third stage was run before release")
        total += data["mass"] * Fraction(*second["raw_total"])
        entries.append(second)
    expected = list(follow)[len(entries):]
    equal([sequence_id(row["path"]) for row in receipt["unrun_second_sources"]], expected, "auditable second windows omitted by the declared cap")
    for key, shown in zip(expected, receipt["unrun_second_sources"], strict=True):
        equal(shown["introductory_spellings"], len(native_pairs(follow[key]["stage"])), "width of the unrun paired continuations")
    equal(exact_fraction(total), receipt["second_source_sequence_mass"], "the extant or bounded four-birth weighted raw probability")
    require(receipt["third_phase"] == "not_run", "A third-generation count is outside the frozen bounded scope")
    basis = {"seal": opts.seal, "input": opts.artifact, "sha256": sha256(git_bytes(opts.seal, opts.artifact)).hexdigest(),
             "chronology": {"phase1_earliest": 60, "phase2_earliest": 62, "phase3_earliest": 64},
             "first": first, "second": entries, "unrun_second": expected, "second_raw_mass": exact_fraction(total),
             "new_random_draws": 0}
    print(output("sweep_referee.json", basis))
    print(first["counts"], first["mark_counts"], first["raw_total"], len(entries), exact_fraction(total), len(expected))


if __name__ == "__main__":
    main()
