"""Independently reproduce exactly the eight released physical streams and reads."""

import argparse
from collections import Counter
from hashlib import sha256
import json

from clock385 import checked_trace, frozen_inputs, path
from origin385 import ARTIFACT, GROUPS, MARK, OLD_STAGE, git_bytes, origin, read_at, require, save
from score385 import REQUIRED, scan


NATIVE = {"fresh_true": "framed_true", "fresh_null": "framed_neutral", "intact": "intact_ancestor",
          "omit_K": "older_omit_K"}
SOURCE_LABELS = {"bare_K": "immediate_R", "omit_D": "D_Q", "omit_J": "J_Q"}
CUT_LABELS = {"bare_K": "immediate", "omit_D": "omit_D", "omit_J": "omit_J"}


def equal(a, b, field):
    require(json.loads(json.dumps(a)) == json.loads(json.dumps(b)), f"Independent replay differs from the issued {field}")


def sign_gates(candidate, word):
    c = candidate["conditions"]
    paid = candidate["all_paid_at_candidate"]
    stay = candidate["same_original_h"][word]
    counts = stay["counts"]
    signed = {
        "all_intact_siblings": c["intact_siblings"], "immediate_only_R": c["local_signed"],
        "shared_original": counts["same_h"] + counts["only_other_h"] > 0, "fixed_h_switch": counts["same_h"] > 0,
        "all_intact_completions_force_retained_flip": bool(stay["force_retained_grown_to_reverse_with_h_released"]),
        "lower_only_Q": c["lower_only_via_Q"], "introducing_only_Q": c["introducing_only_via_Q"],
        "older_both_only_Q": c["both_older"], "both_mediation_families": c["local_signed"] and c["both_older"],
        "pure_logical": c["joint_raw"], "local_paid": c["local_signed"] and all(paid[k] for k in ("bare_K", "framed_true", "framed_neutral")),
        "older_paid": c["both_older"] and all(paid[k] for k in ("requested_intact", "omit_D", "omit_J")),
        "primary_paid": c["all_required_actual_pairs"]}
    return signed


def check_candidate(actual, issued):
    for key in ("birth", "knot", "payer", "holder", "holder_birth", "slot", "axes"):
        equal(actual[key], issued[key], key)
    equal(actual["lost"], issued["words"], "signed loss words")
    equal(actual["conditions"]["joint_paid"], issued["primary"], "primary status")
    signatures = {}
    for w, row in issued["signed"].items():
        expected = sign_gates(actual, w)
        signatures[w] = expected
        equal(expected, row["gates"], "signed test")
        old = actual["complete_intact_sibling_cohorts"][w]["original_classes"]
        cohorts = {r["original_input"]: r["class"] for r in row["intact_siblings"]["rows"]}
        # The two readers spell the same surviving classes differently.
        classes = {"same": "sibling", "changed_g_both_h": "requires_changed_retained_g", "changed_g_old_h": "requires_changed_retained_g",
                   "changed_g_opposite_h": "requires_changed_retained_g", "erased": "erased"}
        equal({u: classes[c] for u, c in old.items()}, cohorts, "pre-loss complete-original sibling classes")
        options = actual["same_original_h"][w]["allowed_intact_grown_pair_by_original"]
        equal(options, {v["original_input"]: sorted(v["intact_options_g_then_h"]) for v in row["restored_works_intact"]["rows"]},
              "exact intact retained/new holder options on the returning original")
        for raw_label, models in row["original_restorations"].items():
            equal(sorted(actual["literal_complete_original_restorations"][CUT_LABELS[raw_label]][w]),
                  sorted(models), "complete original identities in each literal return")
    both = {k: all(row[k] for row in signatures.values()) for k in next(iter(signatures.values()))}
    equal(both, issued["gates"], "complementary-pair test statuses")
    return both, signatures


def unit_tallies(issued, read):
    condition = read["conditions_by_holder_scope"]["post_mark"]
    counts = Counter({k: 0 for k in issued["tally"]})
    counts.update(physical_births=len(read["same_actual_payer_by_birth"]), panels=condition["panels"],
                  changed=condition["changed"], exact=condition["exact"], primary=condition["joint_paid"],
                  watched_holder_births=condition["direct_births"])
    signed = Counter({k: 0 for k in issued["signed_tally"]})
    expected_closures = {}
    for actual, prefix, step in zip(read["same_actual_payer_by_birth"], issued["prefixes"], issued["retained_steps"], strict=True):
        age = actual["birth"]
        for key in ("birth", "knot", "payer"):
            equal(actual[key], prefix[key], "chronological panel prefix")
            equal(actual[key], step[key], "chronological payment prefix")
        equal([h for h, _ in actual["eligible_direct_holders"]], prefix["eligible_holders"], "eligible grown-name use")
        equal(actual["panels"], prefix["panels"], "full reached projected word masks")
        live_source = {}
        for name, spec in SOURCE_LABELS.items():
            live_source[name] = actual["source_words"][spec]
            if not live_source[name]:
                expected_closures.setdefault(name, age)
        equal(live_source, prefix["source_signs_open"], "availability of the two fixed source words")
        equal(actual["all_required_paid"], prefix["all_primary_paid"], "reached common actual-payer branch")
        counts.update(paid_births=actual["all_required_paid"], viable_source_sign_births=all(live_source.values()),
                      paid_and_source_sign_births=all(live_source.values()) and actual["all_required_paid"])
        for role, claim in step["arms"].items():
            native = actual["paid"][NATIVE.get(role, role)]
            equal(native["passes"], claim["passes"], "actual-payer acceptance of a comparison write")
            if "stopped_at" in native:
                equal(native["stopped_at"], claim["first_failure"]["birth"], "stopped comparison age")
                continue
            for k, expected in (("before_sha256", "before_sha256"), ("law", "mapped_knot"), ("payer", "required_payer"),
                                ("uses_recorded_payer", "drawn_used")):
                equal(native[k], claim[expected], f"paid step {k}")
            if native["passes"]:
                require(claim["gate"]["passes"], "An independently accepted comparison lacks its issued whole-stage result")
    equal(expected_closures, issued["source_word_first_closed"], "first closure of each compared source word")
    for r, entry in zip(read["exact_rows"], issued["losses"], strict=True):
        both, each = check_candidate(r, entry)
        counts.update(both)
        for sign in each.values():
            signed.update(sign)
    equal(counts, issued["tally"], "census tally")
    equal(signed, issued["signed_tally"], "signed census tally")
    for role, claimed in issued["first_failures"].items():
        actual = read["first_paid_failures"].get(NATIVE.get(role, role))
        equal(actual is None, claimed is None, "first absent-payer or gate failure")
        if actual:
            for native, expected in (("birth", "birth"), ("before_sha256", "before_sha256"), ("payer", "required_payer"),
                                     ("law", "mapped_knot")):
                equal(actual[native], claimed[expected], "first exact comparison refusal")
    return counts, signed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seal", required=True)
    parser.add_argument("--through", type=int, required=True, choices=GROUPS)
    args = parser.parse_args()
    stops = [read_at(args.seal, path(g, "stop")) for g in range(args.through + 1)]
    design, code = stops[0]["design_seal"], stops[0]["code_seal"]
    inputs = frozen_inputs(design, code, args.seal)
    case = origin()
    totals, signed_totals, streams, all_close = Counter(), Counter(), [], []
    for g, stop in enumerate(stops):
        require(stop["design_seal"] == design and stop["code_seal"] == code, "Fresh tapes use different registered code or design")
        physical = read_at(args.seal, path(g, "physical"))
        suffix, payers, clock = checked_trace(case, g, physical, stop)
        result = scan(case, suffix, payers)
        issued = read_at(args.seal, path(g, "readings"))
        require(issued["fork_stage_sha256"] == OLD_STAGE and issued["start"] == MARK and issued["end"] == MARK + len(suffix)
                and tuple(NATIVE.get(k, k) for k in issued["primary_paid_roles"]) == REQUIRED
                and issued["decision"] == stop["winner"], "An issued reader uses another source, payment set, or stop")
        count, signed = unit_tallies(issued, result)
        comparison = dict(result["decision"], words=result["decision"]["lost"]) if result["decision"] else None
        if comparison:
            del comparison["lost"]
            comparison["holder_birth"] = next(r["holder_birth"] for r in result["exact_rows"] if r["conditions"]["joint_paid"])
        equal(comparison, stop["winner"], "first stopped primary on the exact paid sequence")
        categorized = clock["dispositions"]
        count.update(new_offers=clock["raw_draws"], accepted=len(suffix), rejected=categorized.get("rejected", 0),
                     repeated_offers=categorized.get("repeat", 0), streams=1,
                     new_distinctions=max(x for k in case["stage"] + suffix for x in k) + 1 - 39,
                     births_with_exact_loss=len({r["birth"] for r in result["exact_rows"]}))
        totals.update(count)
        signed_totals.update(signed)
        for r in result["exact_rows"]:
            all_close.append({"stream": g, "birth": r["birth"], "holder_birth": r["holder_birth"], "knot": r["knot"], "axes": r["axes"],
                              "words": r["lost"], "conditions": r["conditions"],
                              "intact_cohorts": {w: v["counts"] for w, v in r["complete_intact_sibling_cohorts"].items()},
                              "immediate_cohorts": {w: v["counts"] for w, v in r["same_original_h"].items()},
                              "literal_cut_sizes": {a: {m: len(v) for m, v in b["signed"].items()} for a, b in r["literal_cuts"].items()}})
        byte_hashes = {loc: sha256(git_bytes(args.seal, loc)).hexdigest() for loc in
                       (path(g, "stop"), path(g, "physical"), path(g, "readings"))}
        saved = save(f"stream-{g}-referee.json.gz", {"science_seal": args.seal, "byte_hashes": byte_hashes, "clock": clock,
                     "stop": stop, "tally": count, "signed_tally": signed, "measured": result}, compressed=True)
        streams.append({"group": g, "stop": stop, "tally": count, "source_closures": result["first_literal_source_closures"],
                        "first_paid_failures": {k: {"birth": v["birth"], "payer": v["payer"], "reason": v["reason"]}
                                                for k, v in result["first_paid_failures"].items()}, "evidence": saved})
        print(json.dumps({"stream": g, "tally": count, "evidence": saved}), flush=True)
        if comparison:
            require(g == args.through, "A later physical stream was exposed after the first independent primary")
    if args.through == GROUPS[-1] or stops[-1]["winner"]:
        aggregate = read_at(args.seal, f"{ARTIFACT}/summary.json")
        equal(totals, aggregate["counts"], "terminal aggregate")
        equal(sum(s["stop"]["new_births"] for s in streams), totals["physical_births"], "counted reached birth window")
    receipt = {"design_seal": design, "code_seal": code, "science_seal": args.seal, "frozen_input_sha256": inputs,
               "physical_fork": case["origin_evidence"], "counts": totals, "signed_counts": signed_totals,
               "reached": streams, "exact_canonical_losses": all_close, "no_off_tape_draws": True}
    print(json.dumps(save("replay_referee.json", receipt)), flush=True)


if __name__ == "__main__":
    main()
