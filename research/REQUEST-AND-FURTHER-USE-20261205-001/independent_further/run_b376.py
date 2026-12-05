"""Regenerate the sealed further-use replay and compact independent results."""

import argparse
from collections import Counter
import gzip
from itertools import product
import json
import os
from subprocess import run
import sys

from fresh_control import first_template, mapped
from further_audit import audit_release, path
from further_inputs import HERE, ROOT, save
from further_reading import AGE, R, Project, digest, known_parent, literal_state, read_at, require


OUTCOME = "1bf063ebf602413cba3251bb4f72175bc6d577b6"


def native_check(axes, words):
    symbols = [f"v{v}" for v in axes]
    allowed = sorted(words)
    excluded = sorted({"".join(x) for x in product("01", repeat=len(axes))} - set(allowed))
    cnf = [" ".join(v if s == "0" else f"-{v}" for v, s in zip(symbols, value, strict=True)) for value in excluded]
    shell = run([sys.executable, "-B", "-m", "knotlab", "check", "--cnf", "; ".join(cnf), "--loops", *symbols[:-1],
                 "--contact", symbols[-1], "--erasure", "forgetting", "--json"], cwd=ROOT, capture_output=True,
                env={**os.environ, "PYTHONPATH": str(ROOT / "tools")}, check=True)
    report = json.loads(shell.stdout)
    order = [report["variables"].index(v) for v in symbols]
    require(sorted("".join(row[i] for i in order) for row in report["allowed"]) == allowed, "The native checker changes the projected words")
    return {"is_knot": report["is_knot"], "allowed_count": len(allowed), "native_report": report}


def null_gate_example():
    p = known_parent()
    paid = first_template(p)
    outcome = read_at(OUTCOME, path("physical", 1))
    explanation = read_at(OUTCOME, path("readings", 1))["fresh_pair"]["first_refusal"]["null"]
    require(explanation["birth"] == 75 and explanation["status"] == "whole_stage_gate_failed" and explanation["funding"]["original_pair_retained"],
            "The independent global-word example is not a gate refusal retaining its drawn payer")
    suffix = tuple(map(tuple, outcome["births"][:75 - AGE]))
    stage = paid["root_rosters"]["null"] + tuple(mapped(law) for law in suffix[:-1])
    law = mapped(suffix[-1])
    gate = explanation["gate"]
    key = tuple(gate["missing_triple"])
    lost = (gate["missing_word"], gate["missing_word"].translate(str.maketrans("01", "10")))
    tiny = ((4, 40, 41), (32, 40, 41), (4, 32, 42))
    require(law == tiny[-1] and key == (40, 41, 42) and all(t in stage + (law,) for t in tiny)
            and digest(stage + (law,)) == gate["ordered_stage_sha256"], "The missing word is absent from a different fixed roster")
    with Project(stage) as pre, Project(stage + (law,)) as post:
        witness = {v: literal_state(pre.obtain(key, v), stage, key, v, law) for v in lost}
        require(all(post.obtain(key, v) is None for v in lost), "An allegedly refused required word has a real extension")
    domain = sorted({x for t in tiny for x in t})
    allowed = set()
    for row in product((0, 1), repeat=len(domain)):
        bits = dict(zip(domain, row, strict=True))
        if all(len({bits[x] for x in t}) == 2 for t in tiny):
            allowed.add("".join(str(bits[x]) for x in key))
    require(allowed.isdisjoint(lost), "Three local knots do not explain both lost words")
    return {"group": 1, "absolute_birth": 75, "raw_physical_knot": suffix[-1], "mapped_attempt": law,
            "missing_required_triple": key, "forbidden_by_augmentation": lost,
            "independent_full_words_before": witness, "three_law_explanation": tiny,
            "three_law_projected_allowed_words": sorted(allowed), "actual_pair_held": explanation["drawn_real_pair"],
            "real_bare_omission_reached_cap": True}


def compact_conclusions():
    detail_dir = HERE
    summary = json.loads((detail_dir / "further_checked.json").read_text())
    parent = known_parent()
    native = native_check(R, parent["source_reading"]["after"])
    require(native["is_knot"] and native["allowed_count"] == 14, "The fixed birthday-51 reading fails the canonical finite knot criterion")
    native_checks = [{"role": "fixed_birth_51", "axes": R, **native}]
    births, refusal_counts, evidence_count = Counter(), Counter(), Counter()
    near, changed = [], []
    for g in summary["groups"]:
        i = g["group"]
        exact = json.loads(gzip.decompress((detail_dir / g["group_detail"]["file"]).read_bytes()))
        refusal_counts.update(exact["native_physical_replay"]["dispositions"])
        evidence_count.update(exact["issued_complete_states_checked"])
        local = exact["exact_replay"]
        panels = {(x["birth"], q["holder"], q["slot"]): q for x in local["reading_panels"] for q in x["readings"] if q["lost_representatives"]}
        for case in local["all_complementary_losses"]:
            if case["exact_16_to_14"]:
                j = (case["birth"], case["holder"], case["replaced_slot"])
                q = panels[j]
                signed = native_check(tuple(q["axes"]), q["after"])
                require(signed["is_knot"] and signed["allowed_count"] == 14 and len(q["before"]) == 16,
                        "An exact finite post-birth relation differs in the canonical checker")
                native_checks.append({"group": i, "absolute_birth": case["birth"], "axes": case["axes"], **signed})
            births[(i, case["birth"], "all")] += 1
            if case["direct"]:
                births[(i, case["birth"], "direct")] += 1
            if case["ancestral_raw_pass"]:
                births[(i, case["birth"], "stronger_ancestry")] += 1
            for v, cohort in case["both_signed_intact_cohorts"].items():
                if cohort["classifications"]["original_lives_with_changed_retained_32"]["count"]:
                    changed.append({"group": i, "birth": case["birth"], "axes": case["axes"], "sign": v,
                                    "initial": cohort["supporting_originals"], "changed_32_fates": cohort["holder_fates_requiring_changed_32"],
                                    "erased_originals": cohort["classifications"]["original_erased"]})
            omitted = case["literal_51_omission"]
            if omitted["both_restore"]:
                near.append({"group": i, "birth": case["birth"], "holder": case["holder"], "first_birth_of_holder": case["holder_first_birth"],
                             "axes": case["axes"], "direct": case["direct"], "exclusive_via_R": omitted["exclusive_via_R"],
                             "all_support_confirmed": case["all_originals_same_retained"], "ancestral_raw_pass": case["ancestral_raw_pass"]})
    require(len(native_checks) == 1 + summary["counts"]["exact"], "The exact canonical reading audit misses a tested relation")
    return {"outcome_seal": OUTCOME, "distinct_loss_births": {f: sum(m == f for _, _, m in births) for f in ("all", "direct", "stronger_ancestry")},
            "all_suffix_dispositions": dict(refusal_counts), "full_signed_and_original_state_checks": dict(evidence_count),
            "changed_retained_32_signed_evidence": changed, "all_readings_returning_in_literal_51_omission": near,
            "independently_replayed_null_gate_obstruction": null_gate_example(), "canonical_finite_checks": native_checks}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("phase", choices=("verify", "aggregate"))
    args = ap.parse_args()
    if args.phase == "verify":
        result = audit_release(OUTCOME, complete=True)
        name = "further_checked.json"
    else:
        result = compact_conclusions()
        name = "aggregate_checked.json"
    print(save(name, result))
