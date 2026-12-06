"""Collect exact refusals and capped outcomes without broadening their verdict."""

from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import gzip
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def checked(path):
    raw = path.read_bytes()
    return json.loads(gzip.decompress(raw)), sha256(raw).hexdigest()


def collect(directory):
    manifest = (HERE / "zero_step_plan.json").read_bytes()
    plan = json.loads(manifest)
    digest = sha256(manifest).hexdigest()
    ac_audit, ac_audit_sha = checked(directory / "zero_step_ac_audit.json.gz")
    if not ac_audit["all_three_exact"]:
        raise ValueError("Missing independent mixed-case proof")
    tail = {x["ordinal"]: x for x in ac_audit["cases"]}
    labels = Counter()
    proof_modes = Counter()
    calculation = Counter()
    paid_rows = []
    cases = []
    for row in plan["cases"]:
        ordinal = row["ordinal"]
        a, b = row["hidden_roles"]
        same = sorted(set(a) & set(b))
        if not same or same != row["repeated_hidden"]:
            raise ValueError("The all-seven proof requires the exact same hidden original")
        name = directory / f"zero_step_{ordinal:02d}.json.gz"
        evidence = {"ordinal": ordinal, "case_id": row["case_id"], "draw": row["source_rank"], "family": row["family"],
                    "unreversed_seven_impossible_on_shared_original": same}
        preflight_path = directory / f"zero_step_{ordinal:02d}_preflight.json.gz"
        preflight_refuses = False
        method = None
        if preflight_path.exists():
            preflight, preflight_sha = checked(preflight_path)
            if preflight["ordinal"] != ordinal or preflight["docket_sha256"] != digest or preflight["source"]["sha256"] != row["sha256"]:
                raise ValueError("A preflight proof names a different sampled case")
            preflight_refuses = preflight["exact_family_refusal"]
            evidence["bound_free_necessary_proof"] = {"receipt": preflight_path.name, "sha256": preflight_sha,
                                                       "exact_family_refusal": preflight_refuses}
            if preflight_refuses:
                static = preflight["older_projection_or_original_payer_refusal"]
                if static:
                    method = static["outcome"]
                else:
                    fail = next(p for p in preflight["joint_original_context_sweeps"] if p["exact_impossibility_for_this_side"])
                    method = ("joint_word_after_required_lower_cut" if fail["joint_word_counts"].get("paid_pairs_necessary_pass")
                              else "sign_and_required_earlier_payer")
        if not name.exists():
            disposition = "exact_family_refusal" if preflight_refuses else "registered_case_not_completed"
        else:
            ans, ans_sha = checked(name)
            if ans["frozen_plan_sha256"] != digest or ans["case_id"] != row["case_id"]:
                raise ValueError("A paid receipt did not use its frozen docket case")
            baseline = ans["baseline"]
            outcome = baseline["outcome"]
            if outcome == "paid_top":
                if preflight_refuses:
                    raise ValueError("A certified top contradicts the whole menu proof")
                top = baseline["replay"]["results"][0]["top"]["winner"]
                if not top["raw"]["passes"] or not top["paid"]["passes"] or not top["independent"]["passes"]:
                    raise ValueError("The paid outcome lacks a complete witness")
                paid_rows.append(ordinal)
                disposition = "paid_witness"
            elif ordinal in tail:
                if ordinal != 2:
                    ext = directory / f"zero_step_{ordinal:02d}_ac_tail.json.gz"
                    longer, longer_sha = checked(ext)
                    if longer_sha != tail[ordinal]["receipt_sha256"] or longer["paid_top"] or not longer["all_registered_spellings_settled"]:
                        raise ValueError("The independently audited AC tail is inconclusive")
                    evidence["exact_tail_receipt"] = {"name": ext.name, "sha256": longer_sha}
                method = "all_A_spellings_have_an_older_improper_parent_projection" if ordinal == 2 else "sign_and_required_earlier_payer"
                disposition = "exact_family_refusal"
            elif ans["all_registered_spellings_settled"] or preflight_refuses:
                disposition = "exact_family_refusal"
                if ans["all_registered_spellings_settled"]:
                    method = outcome
            else:
                disposition = "paid_caps_leave_unopened_spellings"
                for suffix in ("necessary", "joint_pins"):
                    necessary = directory / f"zero_step_{ordinal:02d}_{suffix}.json.gz"
                    if not necessary.exists():
                        continue
                    proof, proof_sha = checked(necessary)
                    if proof["ordinal"] != ordinal or proof["bounded_C_receipt_sha256"] != ans_sha:
                        raise ValueError("A necessary sign-and-payment proof names a different bounded C comparison")
                    evidence[suffix + "_proof"] = {"receipt": necessary.name, "sha256": proof_sha,
                                                   "exact_family_refusal": proof["exact_family_refusal"]}
                    if proof["exact_family_refusal"]:
                        disposition = "exact_family_refusal"
                        method = "joint_word_after_required_lower_cut" if suffix == "joint_pins" else "sign_and_required_earlier_payer"
            evidence["primary"] = {"receipt": name.name, "sha256": ans_sha, "outcome": outcome, "seconds": ans["seconds"]}
            raw = baseline.get("replay", {}).get("results", [{}])[0]
            parents = [dict(p["counts"]) for p in raw.get("parent_sides", [])]
            top_counts = raw.get("top", {}).get("counts", {})
            if parents:
                evidence["parent_counts"] = parents
            if top_counts:
                evidence["top_counts"] = top_counts
            calculation["actual_parent_spellings_opened"] += sum(s.get("opened_raw_spelling", 0) for s in parents)
            calculation["actual_parent_controls_opened"] += sum(s.get("used_paid_budget", 0) for s in parents)
            calculation["actual_top_spellings_opened"] += top_counts.get("opened_raw_spelling", 0)
            calculation["actual_top_controls_opened"] += top_counts.get("used_paid_budget", 0)
        labels[disposition] += 1
        if method is not None:
            proof_modes[method] += 1
            evidence["exact_refusal_method"] = method
        cases.append(evidence | {"disposition": disposition})
    sample, sample_sha = checked(ROOT / plan["source"])
    if sample_sha != plan["source_sha256"]:
        raise ValueError("The complete signed draw ledger changed")
    all_zero = Counter()
    for raw in sample["signed_draws"]:
        if raw["steps"] != 0:
            continue
        if sample["original_projections"][raw["projection_index"]]["status"] == "missing":
            all_zero["older_original_word_already_missing"] += 1
        elif not raw["A_old_context_both_signs_live"]:
            all_zero["unavailable_earlier_A_context"] += 1
        else:
            all_zero["in_this_docket"] += 1
    if all_zero["in_this_docket"] != len(cases) or sum(proof_modes.values()) != labels["exact_family_refusal"]:
        raise ValueError("An exact docket or proof-mode denominator changed")
    one_path = directory / "zero_step_one_step_native.json.gz"
    one_step, one_sha = checked(one_path) if one_path.exists() else (None, None)
    return {"authority": "Frozen 42 sampled signed zero-step controls under the named C grammar",
            "docket_sha256": digest, "independent_AC_audit_sha256": ac_audit_sha, "counts": labels, "paid_baseline_ordinals": paid_rows,
            "primary_C_openings": calculation, "primary_C_receipts_completed": sum("primary" in x for x in cases), "exact_proof_modes": proof_modes,
            "all_signed_zero_step_slots": all_zero, "native_one_step_comparator_sha256": one_sha,
            "native_one_step_in_both_grades": bool(one_step and len(one_step["all_sixteen_strong_cut_states"]) == 2),
            "all_seven_unreversed_refusals_exact": len(cases), "new_growth_draws": 0, "cases": cases}


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("input", type=Path)
    p.add_argument("--output", type=Path)
    args = p.parse_args()
    result = collect(args.input)
    raw = (json.dumps(result, separators=(",", ":")) + "\n").encode()
    if args.output:
        with args.output.open("xb") as f:
            f.write(raw)
    print(json.dumps({k: v for k, v in result.items() if k != "cases"}), sha256(raw).hexdigest())
