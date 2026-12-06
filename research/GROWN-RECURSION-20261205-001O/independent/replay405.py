"""Verify all released scheduled rungs, exact signed rows and private lifts."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from resource import RLIMIT_AS, RUSAGE_SELF, getrusage, setrlimit
from subprocess import run
from time import perf_counter

from source405 import AXES, ROOT, SIGNS, TICKET, archived_source, save, translated
from chronology370 import names
from panel405 import ANCESTRAL_MOVERS, RULES, axes_for, sign_pair, step_certificate
from relations370 import FLIP, digest, git_bytes, literal_state, mask, read_at, require, word
from replay385 import equal
from score398 import ORIGINAL_MASK, change


DESIGN = "2252150c8a7d38fd121e7d581e6925153ae6ccdf"
STANDARD = f"research/{TICKET}/finite/result.json.gz"


def verify_layout_union(current, given, actual):
    equal(sorted(current), sorted(given["layouts"]), "all registered chronological roles including each separately added fork")
    for role, a in current.items():
        stage = a.arm
        layout = given["layouts"][role]
        saved_cut = given["cuts"][role]
        keep = tuple(k for j, k in enumerate(actual) if j not in saved_cut)
        ids = sorted(names(actual))
        equal((stage.paid, stage.bare, stage.private_bits, stage.names(ids)),
              (layout["roster"], keep, layout["private_bits"], [translated(v, layout["shifts"]) for v in ids]),
              "full chronological paid roster, one declared literal erasure and private copy coordinate map")


def validate_model(hexstate, stage, axes, val, stats, input_id=None):
    state = int(hexstate, 16)
    require(state & ~mask(names(stage)) == 0 and (input_id is None or state & ORIGINAL_MASK == int(input_id, 16)),
            "An issued complete state uses the wrong stage or original assignment")
    literal_state(state, stage, axes, val)
    stats["full_state_models"] += 1
    return state


def check_payment(first, shown, persisted, stats):
    phase, law, payer = first
    equal((phase, law, payer), (shown["birth"], shown["knot"], shown["specified_payer"]), "every exact fixed owned law and its nominated paying pair")
    require(shown["observed_draw"] is False, "A deliberately specified continuation is labelled a raw draw")
    equal(sorted(persisted), sorted(shown["checks"]), "the complete paid chronology checked on this write")
    for role, own in persisted.items():
        archived = shown["checks"][role]
        require(own["passes"] == archived["passes"] and tuple(archived["mapped_knot"]) == own["law"]
                and tuple(archived["mapped_drawn"]) == own["payer"] and archived["before_sha256"] == own["before_sha256"],
                "A whole-stage payment reports a different law, pre-state or required pair")
        if own["passes"]:
            require(archived["specified_payer_used"] and archived["gate"]["passes"], "A registered successful transfer substituted an alternate payer")
            donors, = [q for q in archived["aliases"] if tuple(q["held_pair"]) == own["payer"]]
            equal([r["index"] for r in donors["donors"]], own["donors"], "every held paying knot occurrence")
        stats["direct_whole_stage_payments"] += 1


def compare_shape(own, offer, before, after, live, stats):
    given = offer["reading"]
    exact = own["exact_projection"]
    equal((given["axes"], given["newly_lost"], given["canonical"]["is_knot"], given["passes"]),
          (exact["axes"], exact["lost"], True, own["signed"]["all_primary_signed"]), "the complement-exclusion pair and canonical knot verdict")
    require(len(exact["pre"]) == 16 and len(exact["post"]) == 14, "A purported canonical rule alters more than the two ordered words")
    axes, shifted = tuple(given["axes"]), tuple(given["newly_lost"])
    lineage = ANCESTRAL_MOVERS | {f"omit_{66+2*i}": 48 + i for i in range(1, own["rung"])}
    for sign in shifted:
        raw, pub = own["signed"]["signs"][sign], given["signed"][sign]
        gate_rows = {"aligned": True, "all_original_siblings": raw["gates"]["all_original_siblings"]}
        gate_rows |= {label + "_only_aligned": row["exact"] for label, row in raw["ancestral_restorations"].items()}
        gate_rows |= {label + "_fixed_original_mate": row["matched_count"] > 0 for label, row in raw["paired"].items()}
        equal(pub["checks"], gate_rows, "all operative original-input, signed omission and matched-reversal gates")
        sib = pub["intact_siblings"]
        equal(sorted(q["original_input"] for q in sib["rows"]), sorted(raw["original_siblings"]), "all distinct complete original sibling assignments")
        for q in sib["rows"]:
            u = q["original_input"]
            validate_model(q["before"], before, axes, sign, stats, u)
            validate_model(q["after_sibling"], after, axes, change(sign, 1), stats, u)
        for role, clauses in pub["restorations"].items():
            previous = raw["ancestral_restorations"][role]
            roster = live[role].arm.bare
            equal((clauses["expected_source_word"], clauses["only_aligned"], clauses["count"], clauses["bypass"] is not None),
                  (previous["expected_earlier_word"], previous["exact"], previous["count"], previous["bypass"] is not None),
                  "the exact aligned source word, total original assignments and absence of any other return")
            witness = {}
            for u, q in clauses["originals"].items():
                x = validate_model(q["state"], roster, axes, sign, stats, u)
                require(word(x, previous["earlier_axes"]) == q["source_word"] == previous["expected_earlier_word"],
                        "A signed omitted-roster model disagrees with its designated earlier word")
                witness[u] = x
            equal(sorted(witness), previous["original_ids"], "complete original assignment identities of every literal signed restoration")
            if role not in lineage:
                continue
            here = raw["paired"][role]
            moved, reported = lineage[role], pub["fixed_mates"][role]
            require(reported["count"] == here["matched_count"], "The issued paired-state cohort count differs from separate exact projections")
            old_axis = previous["earlier_axes"]
            old_value = previous["expected_earlier_word"][old_axis.index(moved)]
            if moved in axes:
                proof = reported["proof"]["rows"]
                true_word = change(sign, axes.index(moved))
                output_name, pre_name = "same_h", None
            else:
                proof = reported["proof"]
                true_word = change(sign, 1)
                output_name, pre_name = "post_both_reversed", "pre_same_new_reversed_old"
                equal(reported["pre_same_holder_count"], here["pre_same_new_holder_count"], "separately applied prewrite older-value sensitivity")
            equal(sorted(proof), sorted(here["witnesses"]), "exact original input identities for each paired proof")
            for u, q in proof.items():
                claimed = q[output_name]
                independently = here["witnesses"][u]
                require((claimed is None) == (independently["intact_matched"] is None), "One signed old mover reversal mysteriously changes availability")
                x = validate_model(q["restored"], roster, axes, sign, stats, u)
                require(word(x, (moved,)) == old_value, "A claimed paired state fails first signed old-side polarity")
                if claimed is not None:
                    y = validate_model(claimed, after, axes, true_word, stats, u)
                    require(word(y, (moved,)) == old_value.translate(FLIP), "A claimed original-preserving mate fails the displaced name reversal")
                if pre_name and q[pre_name] is not None:
                    prior = validate_model(q[pre_name], before, axes, sign, stats, u)
                    require(word(prior, (moved,)) == old_value.translate(FLIP), "An earlier-state sensitivity changes its measured old polarity")
    for role, cover in offer["literal_to_paid"].items():
        arm = live[role].arm
        proof = cover["projection"]
        require(proof["full_projection_exact"] and tuple(proof["real_name_map"]) == arm.names(sorted(names(after))),
                "A claimed complete projection changes the real name map")
        matched = role
        if role.startswith("fresh_null"):
            matched = {"fresh_null": "bare_K", "fresh_null_mark": "omit_mark", "fresh_null_second": "omit_second"}.get(role, role.replace("fresh_null", "omit", 1))
        for sign, lifted in cover["paid_models"].items():
            roster = given["signed"][sign]["restorations"][matched]["originals"]
            equal(sorted(lifted), sorted(roster), "no original signature is lost during the full paid projection")
            for u, issued in lifted.items():
                physical = int(roster[u]["state"], 16)
                x = validate_model(issued, arm.paid, arm.names(axes), sign, stats, u)
                require(x == arm.lift(physical), "The paid witness changes a previously checked complete physical restoration")
                stats["private_or_identity_lifts"] += 1


def compact_hash(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def compare_compact(own, offer, before, after, live, stats):
    given = offer["reading"]
    independent = own["signed"]
    axes = tuple(given["axes"])
    equal((given["axes"], given["newly_lost"], given["canonical"]["is_knot"], given["strict_all_mates_pass"]),
          (independent["axes"], independent["missing"], True, independent["older_58_sensitivity"]),
          "exact complementary words and all applicable fixed-original mates in the compact 20-rung inventory")
    movers = ANCESTRAL_MOVERS | {f"omit_{66+2*i}": 48 + i for i in range(1, own["rung"])}
    for val, row in given["signs"].items():
        x = independent["signs"][val]
        checks = {"aligned": True, "all_original_siblings": x["gates"]["all_original_siblings"]}
        checks |= {role + "_only_aligned": v["exact"] for role, v in x["ancestral_restorations"].items()}
        checks |= {role + "_fixed_original_mate": v["matched_count"] > 0 for role, v in x["paired"].items()}
        equal(row["checks"], checks, "every old signed omission and same-original paired test")
        sib = row["siblings"]
        equal((sib["count"], sib["original_set_sha256"]), (len(x["original_siblings"]), compact_hash(sorted(x["original_siblings"]))),
              "complete original sets with an intact sibling at this compressed ledger row")
        u = sib["example"]["original_input"]
        validate_model(sib["example"]["before"], before, axes, val, stats, u)
        validate_model(sib["example"]["after_sibling"], after, axes, change(val, 1), stats, u)
        for label, shown in row["restorations"].items():
            q = x["ancestral_restorations"][label]
            equal((shown["count"], shown["earlier"], shown["only_aligned"], shown["bypass"] is not None, shown["original_set_sha256"]),
                  (q["count"], q["expected_earlier_word"], q["exact"], q["bypass"] is not None, compact_hash(q["original_ids"])),
                  "all projected original identities and absence of wrong words in separate omission histories")
            proof = shown["example"]
            u = proof["original"]
            require(u in q["original_ids"], "A compact example uses an original absent from the independently determined cohort")
            state = validate_model(proof["witness"]["state"], live[label].arm.bare, axes, val, stats, u)
            require(word(state, q["earlier_axes"]) == shown["earlier"], "A compact literal-return witness bypasses the correct ancestral sign")
        for label, shown in row["mates"].items():
            expected = x["paired"][label]
            old = x["ancestral_restorations"][label]
            move = movers[label]
            old_polarity = old["expected_earlier_word"][old["earlier_axes"].index(move)]
            equal(shown["count"], expected["matched_count"], "the exact fixed-original paired reversal cohort")
            sample = shown["example"]
            u = sample["original"]
            body = sample["witness"]
            restored = validate_model(body["restored"], live[label].arm.bare, axes, val, stats, u)
            require(word(restored, (move,)) == old_polarity and u in expected["witnesses"], "A compact old-moving example has the wrong aligned side")
            compare = body["same_h"] if move in axes else body["post_both_reversed"]
            require((compare is None) == (expected["witnesses"][u]["intact_matched"] is None), "A compact example wrongly asserts an unavailable intact mate")
            if compare is not None:
                actual_desired = change(val, axes.index(move) if move in axes else 1)
                state = validate_model(compare, after, axes, actual_desired, stats, u)
                require(word(state, (move,)) == old_polarity.translate(FLIP), "A compact paired example has the wrong older sign")
            if move not in axes:
                equal(shown["pre_same_new_count"], expected["pre_same_new_holder_count"], "the extra prewrite same-new-holder original count")
                if body["pre_same_new_reversed_old"] is not None:
                    state = validate_model(body["pre_same_new_reversed_old"], before, axes, val, stats, u)
                    require(word(state, (move,)) == old_polarity.translate(FLIP), "The archived prewrite example has the wrong earlier bit")
    for role, row in offer["paid_projections"].items():
        a = live[role].arm
        equal((row["stage_sha256"], row["private_bits"], row["unwritten_real_names"]),
              (digest(a.paid), a.private_bits, sorted(names(after) - names(a.bare))), "each independent paid projection, private assignments and exact ordered roster")
        stats["paid_projection_rosters"] += 1


def verify_rule(root, given, expected_rungs, counts):
    rule = tuple(given["partners_in_order"])
    steps = given["steps"]
    require(len(steps) == expected_rungs and given["first_failure"] is None and given["transfers_reached"] == expected_rungs,
            "This issued rule does not have the released successful prefix length")
    stage, arms = root["stage"], root["arms"]
    safe = []
    for j, claim in enumerate(steps, 1):
        own, following = step_certificate(root, arms, stage, *rule, j)
        require(following is not None and own["qualifies"], "An independently justified exact test fails inside an issued successful rule")
        recorded_source_age = claim.get("source_age", claim["introduction"]["birth"] - 1)
        equal((j, 47 + j, 48 + j, own["intro"][0] - 1), (claim["rung"], claim["retiring"], claim["incoming"], recorded_source_age),
              "every rung at the exact end of the earlier specified prefix")
        for measure, receipt, payments in (("intro", "introduction", "intro_payments"), ("close", "closing", "closing_payments")):
            check_payment(own[measure], claim[receipt], own[payments], counts)
        prior, after = stage + (own["intro"][1],), stage + (own["intro"][1], own["close"][1])
        fork = claim["new_source_fork"]
        if expected_rungs == 4:
            compare_shape(own, claim, prior, after, following, counts)
            selected = fork["preparation"]["selection"]
            expected_sha = fork["stage_sha256_by_new_role"]
        else:
            compare_compact(own, claim, prior, after, following, counts)
            selected = fork["selection"]
            expected_sha = fork["new_paid_stage_sha256"]
        actual = own["new_local_comparison"]["first_success"]
        equal((selected["rank"], selected["anchors"], selected["actual_third"]) if "actual_third" in selected else (selected["rank"], selected["anchors"], selected["drawn_third"]),
              (actual["rank"], actual["anchors"], actual["actual_third"]), "the same first lawful source-time local private fork")
        equal({name: digest(following[name].arm.paid) for name in fork["new_roles"]}, expected_sha,
              "all three newly prepared chronological comparison rosters")
        stage, arms = after, following
        signs = own["signed"]["signs"]
        safe.append({"rung": j, "end_birth": own["close"][0], "roster": digest(stage), "private_anchors": actual["anchors"],
                     "new_name": 48 + j, "omission_checks": len(signs[sign_pair(j)[0]]["ancestral_restorations"]),
                     "older_58_sensitivity": own["signed"]["older_58_sensitivity"],
                     "original_inputs": {val: len(r["original_siblings"]) for val, r in signs.items()},
                     "mate_counts": {val: {k: x["matched_count"] for k, x in r["paired"].items()} for val, r in signs.items()},
                     "final_axes": axes_for(48 + j), "excluded": sign_pair(j)})
        counts.update(complete_rungs=1, newly_prepared_forks=1)
    equal((digest(stage), len(arms), given["ending_birth"]), (given["issued_end_stage_sha256"], 23 + 3 * expected_rungs, 66 + 2 * expected_rungs),
          "exact final physical roster and all inherited plus fresh fork roles")
    verify_layout_union(arms, given["end_origin"], stage)
    return {"partners": rule, "certified_rungs": safe, "terminal_role_count": len(arms), "terminal_stage_sha256": digest(stage)}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--release", required=True)
    p.add_argument("--input", default=STANDARD)
    p.add_argument("--rungs", type=int, required=True, choices=(4, 20))
    opt = p.parse_args()
    setrlimit(RLIMIT_AS, (3 << 30, 3 << 30))
    start = perf_counter()
    run(["git", "merge-base", "--is-ancestor", DESIGN, opt.release], cwd=ROOT, check=True)
    raw = git_bytes(opt.release, opt.input)
    issued = read_at(opt.release, opt.input, sha256(raw).hexdigest())
    if opt.rungs == 4:
        design = issued["design"]
        rows = issued["rules"]
        no_draw = issued["new_draws"] == 0 and issued["new_source_trials"] == 0
    else:
        design = issued["authority"]["design"]
        for name in ("nine_rule_receipt", "replay_implementation"):
            q = issued["authority"][name]
            require(sha256(git_bytes(q["seal"], q["path"])).hexdigest() == q["sha256"], "The exact twenty-rung ledger changes its authorized earlier data or implementation")
        summ = issued["summary"]
        require(summ["completed_and_enrolled"] == summ["bound"] == 20 and summ["strict_all_mates_pass"] and summ["ending_paid_roles"] == 83,
                "The compact file lacks the full registered finite calibration")
        no_draw = summ["new_draws"] == 0 and summ["additional_rules"] == 0
        rows = [{"partners_in_order": summ["partners"], "transfers_reached": summ["completed_and_enrolled"], "ending_birth": summ["ending_birth"],
                 "steps": issued["steps"], "first_failure": summ["first_failure"], "issued_end_stage_sha256": summ["ending_stage_sha256"],
                 "end_origin": issued["end_origin"]}]
    require(design["seal"] == DESIGN and sha256(git_bytes(DESIGN, design["path"])).hexdigest() == design["sha256"]
            and no_draw, "The issued scheduled runs change the design or claim a new random history")
    root = archived_source()
    origin = issued["source"]
    equal((origin["birth"], origin["axes"], origin["words"], origin["stage"], origin["stage_sha256"]),
          (66, AXES, SIGNS, root["stage"], root["source_digest"]), "the first and only fixed b66 source shared by all schedules")
    verify_layout_union(root["arms"], origin, root["stage"])
    frozen_rules = RULES if opt.rungs == 4 else ((4, 44),)
    equal([tuple(k["partners_in_order"]) for k in rows], frozen_rules, "the exact released rules in their fixed numerical order")
    total = Counter()
    findings = []
    for rule in rows:
        result = verify_rule(root, rule, opt.rungs, total)
        findings.append(result)
        print(result["partners"], len(result["certified_rungs"]), result["terminal_role_count"], flush=True)
    out = {"science_seal": opt.release, "science_file": opt.input, "science_sha256": sha256(raw).hexdigest(),
           "closed_source": root["source_digest"], "new_draws": 0, "counts": total, "rule_outcomes": findings,
           "peak_KiB": getrusage(RUSAGE_SELF).ru_maxrss, "runtime_seconds": round(perf_counter() - start, 3)}
    if opt.rungs == 20:
        equal(total["direct_whole_stage_payments"], issued["summary"]["checked_paid_real_writes"], "every real matched write through the conservative bound")
    print(save(f"issued_{opt.rungs}_rungs405.json.gz", out, zipped=True))
    print(dict(total))
