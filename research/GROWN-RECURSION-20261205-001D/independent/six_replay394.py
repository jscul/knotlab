"""Audit a sealed ordered six-birth journal through its witnessed or budget stop."""

import argparse
from collections import Counter
from fractions import Fraction
from hashlib import sha256
import json

from pilot394 import exact_fraction, output, raw_mass, spellings
from sweep394 import authenticate, native_static_introduction, offered, sequence_id
from third394 import MARKERS, ROUTES, examine_menu, original_cohort, reconstruct_62
from chronology370 import names, native_pairs
from origin387 import origin
from payment381 import audit_layout
from relations370 import Project, blocked, digest, git_bytes, literal_state, mask, read_at, require, word
from replay385 import equal
from transfer381 import ORIGINAL_MASK, reverse_at


INVERT = {v: k for k, v in MARKERS.items()}
NEUTRAL = {"fresh_null_second": "omit_second", "fresh_null_mark": "omit_mark", "fresh_null": "bare_K"}


def branches(previous):
    first = {(tuple(row["introduction"]["offer"]["held_pair"]), offered(dict(zip(("knot", "payer", "third"), mark["choice"])))): mark
             for row in previous["first"]["rows"] for mark in row["mark_preparations"]
             if mark["preparation"]["preparation_status"] == "funded_local_source"}
    out = []
    for branch in previous["second"]:
        first_key = sequence_id(branch["after_first_path"])
        mark1 = first[first_key]["mark"]
        for row in branch["sweep"]["rows"]:
            p2 = tuple(row["introduction"]["offer"]["held_pair"])
            for mark in row["mark_preparations"]:
                if mark["preparation"]["preparation_status"] != "funded_local_source":
                    continue
                u2 = offered(dict(zip(("knot", "payer", "third"), mark["choice"])))
                mark2 = mark["mark"]
                stable = (first_key[0], first_key[1][0], first_key[1][1], mark1["holder"], mark1["slot"],
                          p2, u2[0], u2[1], mark2["holder"], mark2["slot"])
                out.append((stable, first_key, (p2, u2)))
    return sorted(out)


def check_event(given, stage, age, law, payer, third):
    require(given["birth"] == given["absolute_birth"] == age and given["local_birth"] == age - 58 and given["birth_offset"] == 58
            and given["origin"] == "licensed_alternate" and given["drawn"] is False and given["raw_draw"] is None
            and given["verdict"] == "accepted" and tuple(given["held_pair"]) == payer and given["third"] == third
            and tuple(given["knot"]) == law and given["stage_sha256"] == digest(stage + (law,))
            and given["payer_roster_indices"] == spellings(stage)[payer],
            "An enumerated path invents an actual draw, changes a paid pair or moves the fresh chronology")


def age62_source(case, previous, key, first, second, header):
    stage, arms, settings, marks, weight = reconstruct_62(case, previous, first, second)
    equal((header["prepared_prefix_key"], header["base_stage_sha256"], header["path_raw_mass_through_four"], header["fresh_payers"]),
          (key, digest(stage), exact_fraction(weight), sorted(native_pairs(stage))), "the exact paid root, legal payer inventory and raw path denominator")
    # The recorded first four offers must encode the two separate introduction/use pairs.
    now = case["stage"]
    events = header["licensed_offers"]
    for i, (f, pair) in enumerate(((first, marks[0]), (second, marks[1]))):
        intro, close = f
        init_name = len(names(now))
        fresh = (*intro, init_name)
        check_event(events[2 * i], now, 59 + 2 * i, fresh, intro, init_name)
        now += (fresh,)
        check_event(events[2 * i + 1], now, 60 + 2 * i, *close)
        now += (close[0],)
    require(now == stage, "The issued root rosters or order change across marks")
    shown = header["disposition"]
    equal({k: shown["mark"][k] for k in marks[1]}, marks[1], "marked newest source and sign ordering")
    observed = shown["configuration"]
    equal({k: tuple(observed[k]) for k in settings["axes"]}, settings["axes"], "all four ancestral reading axes")
    equal((observed["T_words"], observed["alignment"], observed["h1"], observed["h2"], observed["slot"]),
          (settings["words"], settings["alignment"], settings["h1"], settings["h2"], settings["slot"]),
          "the signed lineage and remaining original position")
    require(shown["preparation_status"] == "funded_local_source" and shown["observed_mark"] is False,
            "The deterministic third root is not a fully paid and unobserved predecessor")
    return stage, arms, settings, weight


def compare_menu(own, issued):
    equal(own["necessary_offers"], issued["structural_candidates"], "all exact structurally available closing laws")
    equal(own["rejections"], issued["rejections"], "every structural exact-query rejection within the reached root")
    equal(own["raw_mass"], issued["exact_raw_mass"], "once-per-spelling weighted mass")
    equal(sorted(own["paid"]), sorted(offered(x) for x in issued["qualified"]), "all physically lawful fully paid six-birth options")
    equal(sorted(r["offer"] for r in own["refused"]), sorted(offered(x) for x in issued["refused_signed_spellings"]),
          "all gated rejected aliases on raw-literal options")
    declared = {tuple(q["knot"]): q["panels"] for q in issued["pure_signed"]}
    equal(sorted(declared), sorted(own["pure_signed"]), "the entire literal signed menu before payment")
    for law, group in own["pure_signed"].items():
        for a, b in zip(group, declared[law], strict=True):
            equal((a["axes"], a["words"], a["gates"], a["raw_core"], a["raw_primary"], a["raw_strongest"]),
                  (b["axes"], b["words"], b["gates"], b["raw_core"], b["raw_primary"], b["raw_strongest"]),
                  "earlier-source sign and fixed-original necessity of each six-birth candidate")
            for value, row in a["signed"].items():
                x = b["signed"][value]
                equal(row["source_sign"], x["source_sign"], "exact earlier sign with the last original unpinned")
                equal((row["intact_siblings"]["cohort"], row["intact_siblings"]["all_survive"]),
                      (x["intact_siblings"]["cohort"], x["intact_siblings"]["all_survive"]), "complete-original sibling cohort size")
                for label, evidence in row["restorations"].items():
                    target = x["restorations"][label]
                    equal((evidence["expected_source_word"], evidence["only_aligned"], sorted(evidence["originals"])),
                          (target["expected_source_word"], target["only_aligned"], sorted(target["originals"])),
                          "each literal omission's exact full original identities")
                for label, mates in row["fixed"].items():
                    equal(mates["count"], x["fixed_mates"][label]["counts"].get("same_h_reversal", 0),
                          "the old-holder-specific same-original reversal")
    return len(own["paid"])


def check_projection(after, arms, axes, relation, setting, shown):
    counts = Counter()
    live = {k: v.arm for k, v in arms.items()}
    universe = sorted(names(after))
    for label, row in shown.items():
        local = live[INVERT.get(label, label)]
        audit_layout(local)
        require(row["reached"], "A claimed winning spelling stops a paid arm")
        for sign, data in row["signed"].items():
            real, enrolled = original_cohort(local.bare, axes, sign), original_cohort(local.paid, local.names(axes), sign)
            equal(sorted(map(hex, real)), sorted(map(hex, enrolled)), "complete original domain preserved by the final prepared comparator")
            equal(sorted(map(hex, real)), sorted(data["originals"]), "every issued full original extension in the winning paid comparison")
            for u, v in data["originals"].items():
                a, b, c = (int(v[k], 16) for k in ("real", "paid_model", "paid_lift"))
                require(not (a & ~mask(universe)) and not ((b | c) & ~mask(names(local.paid)))
                        and a & ORIGINAL_MASK == b & ORIGINAL_MASK == int(u, 16)
                        and word(c, local.names(universe)) == word(a, universe)
                        and all(i == sign for i in (word(a, axes), word(b, local.names(axes)), word(c, local.names(axes)))),
                        "An issued comparator state changes a fixed original or a translated real distinction")
                literal_state(a, local.bare, axes, sign)
                literal_state(b, local.paid, local.names(axes), sign)
                literal_state(c, local.paid, local.names(axes), sign)
                counts["issued_signed_states_verified"] += 3
            if "paid_bypass" in data:
                label_actual = NEUTRAL.get(label, label)
                sign_source = relation["signed"][sign]["restorations"][label_actual]["expected_source_word"]
                read = setting["axes"][ROUTES[INVERT.get(label_actual, label_actual)]]
                with Project(local.paid, blocked(local.names(read), (sign_source,))) as board:
                    require(data["paid_bypass"] is None and board.obtain(local.names(axes), sign) is None,
                            "A winning matched reading supplies a bypass of its exact designated old word")
                counts["signed_paid_reimpositions_verified"] += 1
            counts["signed_paid_projections_verified"] += 1
    return counts


def witness_proof(root, pre, arms, intro, row, result, setting, base_mass):
    summary, witness = row["next_use_menu"], row["witness"]
    first = min(offered(q) for q in summary["qualified"])
    require(first in result["paid"] and witness is not None, "A certified first six-birth choice is absent from the independent menu")
    law, payer, third = first
    check_event(witness["closing_offer"], pre, 64, law, payer, third)
    require(not witness["observed_mark"] and witness["new_draws"] == 0, "The selected six-birth history claims an actual sampled draw")
    after = pre + (law,)
    paid = {k: v.clone() for k, v in arms.items()}
    final = {k: v.write(64, law, payer, exact=True) for k, v in paid.items()}
    require(all(local["passes"] for local in final.values()), "The stopped six-birth direct gate fails after the exact earlier accepted choices")
    signed = result["paid"][first]["signed_candidate"]
    mark = witness["mark"]
    equal((mark["birth"], mark["knot"], mark["payer"], mark["holder"], mark["holder_birth"], mark["axes"], mark["slot"],
           sorted(mark["words"]), mark["strongest"], mark["observed_draw"]),
          (64, law, payer, intro[-1], 63, signed["axes"], setting["slot"], sorted(signed["words"]), signed["raw_strongest"], False),
          "the first six-birth determinate marking and its optional oldest fixed-original reversal")
    proofs = witness["native_receipts"]
    equal((proofs["start"], proofs["end"], proofs["fork_stage_sha256"], proofs["decision"]), (62, 64, digest(root), mark),
          "the independently reproduced final two-write chronology")
    require(len(proofs["retained_steps"]) == 2, "The witnessed prefix has additional accepted births")
    for step, age, check in ((proofs["retained_steps"][0], 63, arms), (proofs["retained_steps"][1], 64, paid)):
        require(step["birth"] == age and len(step["arms"]) == 17, "A witness failed to keep all 17 lineage roles at both accepted births")
        for label, panel in step["arms"].items():
            a = check[INVERT.get(label, label)].arm
            require(panel["passes"] and panel["drawn_used"] and panel["gate"]["ordered_stage_sha256"] == digest(a.paid),
                    "A reported whole-stage chronological payment differs from the exact independent arm")
    loss, = [q for q in proofs["losses"] if q["primary"]]
    counts = check_projection(after, paid, signed["axes"], signed, setting, loss["paid_projections"])
    weight = base_mass * Fraction(*row["introduction"]["exact_raw_mass"]) * Fraction(*raw_mass(pre, payer, third)["raw_mass"])
    equal(row["certified_stop_path_raw_mass"], exact_fraction(weight), "the six exact raw spelling product")
    return mark, signed, counts, weight


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--seal", required=True)
    cli.add_argument("--folder", required=True)
    cli.add_argument("--positive-only", action="store_true", help="reconstruct the recorded witness root, not all earlier scored menus")
    opts = cli.parse_args()
    seal, folder = opts.seal, opts.folder.rstrip("/")
    stop = read_at(seal, f"{folder}/stop.json")
    require(stop["new_draws"] == stop["observed_marks_from_census"] == 0, "A shortest six-birth enumeration introduced fresh RNG histories")
    refs = stop["seals"]
    prior = refs["four_birth_receipt"]
    previous = read_at(prior["commit"], prior["path"], prior["sha256"])
    require(not previous["unrun_second_sources"], "The six-birth ledger omits some predecessor roots without disclosure")
    authenticate(previous, prior["commit"])
    for x in refs["third_level_code"]:
        require(sha256(git_bytes(x["commit"], x["path"])).hexdigest() == x["sha256"], "A released six-stage receipt changes executable code")
    order = branches(previous)
    equal(len(order), stop["prepared_depth_four_paths"], "all qualified four-birth predecessor spellings")
    case = origin()
    history, hit = [], None
    combined, assessed, actual = Fraction(), 0, 0
    reached = list(enumerate(stop["scanned_roots"], 1))
    if opts.positive_only:
        require(stop["full_witness"] is not None, "A bounded positive replay needs a sealed positive")
        reached = [r for r in reached if r[0] == stop["full_witness"]["root_rank"]]
        require(len(reached) == 1, "The independently selected winner root is absent from its sealed journal")
    for idx, scores in reached:
        key, first, second = order[idx - 1]
        equal((scores["rank"], scores["candidate_shortest_prefix"]), (idx, key), "the uninterrupted lexicographic four-spelling root order")
        target = f"{folder}/prefix-{idx:03d}"
        header = read_at(seal, f"{target}/source.json")
        stage, arms, settings, branch_mass = age62_source(case, previous, key, first, second, header)
        offers = sorted(native_pairs(stage))
        rows = [json.loads(x) for x in git_bytes(seal, f"{target}/stages.jsonl").splitlines()]
        eligible = 0
        roots_raw, root_laws, payer_tally, old_spelling_count = Fraction(), 0, 0, 0
        for ordinal, (payer, row) in enumerate(zip(offers[:len(rows)], rows, strict=True), 1):
            require(row["ordinal"] == ordinal and hit is None, "The issued journal runs past the first verified witness")
            issued = dict(row["introduction"])
            issued["payments"] = {INVERT.get(k, k): v for k, v in issued["payments"].items()}
            check_all = ordinal in (1, len(rows)) or row["witness"] is not None
            law, raw, flags, local, sat = native_static_introduction(stage, arms, 63, payer, issued, crosscheck_all=check_all)
            assessed += len(flags)
            actual += sat
            root_laws += flags["physical"]
            increment = Fraction()
            if all(flags.values()):
                eligible += 1
                old = stage + (law,)
                show = row["next_use_menu"]
                equal((show["next_birth"], show["pre_stage_sha256"], show["width"], show["distinct_held_pairs"]),
                      (64, digest(old), len(names(old)), len(native_pairs(old))), "the fully lawful paid predecessor for each closing option")
                native_old = len(native_pairs(old)) * (len(names(old)) - 2) - 3 * len(old)
                equal(show["old_payable_aliases"], native_old, "old-name raw spellings at each fully paid predecessor")
                old_spelling_count += native_old
                result = examine_menu(old, local, settings, law[-1])
                passed = compare_menu(result, show)
                increment = branch_mass * Fraction(*raw["raw_mass"]) * Fraction(*result["raw_mass"])
                payer_tally += passed
                if passed:
                    mark, signed, proof, weight = witness_proof(stage, old, local, law, row, result, settings, branch_mass)
                    hit = {"root_rank": idx, "fresh_intro_rank": ordinal, "mark": mark, "branch": key, "all_four_real_signed": signed,
                           "full_state_verification": proof, "raw_mass": exact_fraction(weight)}
            else:
                require(row["next_use_menu"] is None and row["witness"] is None, "A comparison that lost the drawn payer opens a later signed menu")
            equal((row["qualified_menu_raw_mass"], row["witness"] is not None), (exact_fraction(increment), hit is not None),
                  "the exact licensed and observed scope of each reached closing menu")
            roots_raw += increment
        complete_count = len(rows)
        equal((scores["offered_fresh_payers"], scores["licensed_fresh_payers"], scores["complete"], scores["physical_fresh_payers"],
               scores["fully_paid_fresh_payers"], scores["paid_qualified_closings_in_reached_menus"],
               scores["old_spelling_aliases_in_reached_paid_menus"]),
              (complete_count, len(offers), complete_count == len(offers), root_laws, eligible, payer_tally, old_spelling_count),
              "per-root offered, physical, paid and fully signed denominators")
        require(complete_count == len(offers) or idx == len(stop["scanned_roots"]), "A subsequent root starts before an earlier root is exhausted")
        history.append({"rank": idx, "key": key, "fresh_candidates": complete_count, "physical_fresh": root_laws,
                        "all_paid_fresh": eligible, "closing": payer_tally, "complete": complete_count == len(offers),
                        "old_name_spelling_exposure": old_spelling_count, "reached_menu_mass": exact_fraction(roots_raw)})
        combined += roots_raw
    if not opts.positive_only:
        equal(stop["qualified_raw_mass_in_reached_menus"], exact_fraction(combined), "the exact aggregate weight in reached signed menus")
    equal(stop["verified_first_stop_raw_mass"], [0, 1] if hit is None else hit["raw_mass"], "the exact individual stop-witness mass")
    if not opts.positive_only:
        equal(stop["untouched_roots"], len(order) - len(history), "unrun predecessor roots")
        equal(stop["exhaustive_without_witness"], hit is None and len(history) == len(order) and all(q["complete"] for q in history),
              "the distinction between complete exclusion and a stopped prefix")
    else:
        require(hit is not None, "The independently scored stopped root contains no verified positive")
    if hit is not None:
        equal((stop["full_witness"]["root_rank"], stop["full_witness"]["fresh_intro_rank"], stop["full_witness"]["mark"]),
              (hit["root_rank"], hit["fresh_intro_rank"], hit["mark"]), "first independently verified shortest six-birth stopping path")
    else:
        require(stop["full_witness"] is None, "A purported six-birth witness fails the signed independent reconstruction")
    result = {"seal": seal, "output_family": folder, "new_random_draws": 0, "root_reports": history, "fresh_arm_decisions": assessed,
              "fresh_full_sat_gate_crosschecks": actual, "covered_raw_mass": exact_fraction(combined), "witness": hit,
              "untouched_roots": stop["untouched_roots"], "stop_reason": stop["stop_reason"],
              "full_independent_menu_scope": "recorded winner root only" if opts.positive_only else "all reached roots",
              "producer_roots_reached": len(stop["scanned_roots"])}
    print(output("six_referee.json", result))
    print({k: result[k] for k in ("covered_raw_mass", "untouched_roots", "fresh_arm_decisions", "fresh_full_sat_gate_crosschecks")})
    if hit:
        print(hit["root_rank"], hit["fresh_intro_rank"], hit["mark"], hit["full_state_verification"])


if __name__ == "__main__":
    main()
