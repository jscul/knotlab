"""Replay and reconcile only complete, released B383 continuations."""

import argparse
from collections import Counter
from subprocess import check_output
import json

from fixed383 import ARTIFACT, FAMILY, GROUPS, MARK, OLD_STAMP, PARENT_SEAL, ROOT, fixed, locator, read_at, require, save, seed
from clock383 import check_phase
from intermediate381 import first_N
from mechanism383 import through_K
from read383 import proof_K
from records381 import ancestry, checked_inputs
from replay381 import compare_intermediate, compare_targets, match_fields, verify_request
from transfer381 import thereafter


DESIGN = "1a5d1821c3e9d65c6a3d7edd0b87a4aa9c227be7"


def terminal_groups(seal):
    paths = check_output(["git", "ls-tree", "-r", "--name-only", seal, "--", f"{ARTIFACT}/streams"], text=True, cwd=ROOT)
    endings = [line for line in paths.splitlines() if line.endswith("/stop.json")]
    indices = sorted(int(line.split("/")[-2].removeprefix("stream-")) for line in endings)
    require(indices == list(range(len(indices))) and 0 < len(indices) <= len(GROUPS), "A terminal tape release leaves an earlier stream unresolved")
    return indices


def read_phase(seal, group, label, predecessor=None):
    data = read_at(seal, locator(label, group))
    births, payers, clock = check_phase(group, label, data, predecessor)
    return data, births, payers, clock


def same_K(issued, recorded, selected, proofs):
    require(issued["K"] == recorded["decision"] and (selected is None) == (issued["K"] is None),
            "A sealed K marker differs from the first literal repeat")
    if selected is None:
        require(issued["first_K"] is None, "A capped K tape declares a repeated source")
        verify_request(issued["first_D_request"], proofs["first_D_request"], issued["prepared_pairs"]["dispositions"],
                       proofs["D_requests_prepared_at_M"])
        return
    same = proofs["first_K"]
    expected = {"birth": same["birth"], "knot": same["knot"], "payer": same["actual_payer"]}
    match_fields(issued["K"], expected, expected.keys(), "The K age, knot or actual payer differs")
    before = selected["last_M_omitted_releases"]
    first = issued["first_K"]
    require(first["birth"] == selected["birth"] and set(first["source_M_off_before"]) == set(before)
            and all(v is not None for v in first["source_M_off_before"].values())
            and all(v is None for v in first["source_M_off_after"].values()),
            "The two signed Q witnesses differ across the first literal repeat")


def recheck_stop_record(group, stopped, last, final_class):
    require(stopped["stream"] == group and stopped["seed"] == seed(group) and stopped["start"] == MARK
            and stopped["design_seal"] == DESIGN and stopped["new_births"] == last["terminal_local_birth"]
            and stopped["stage_sha256"] == last["stage_sha256"], "The terminal record points to another seeded prefix")
    require((stopped["end"], stopped["new_offers"]) == (last["terminal_absolute_birth"], len(last["raw"])),
            "Fresh raw or accepted clocks disagree at the final stop")
    require(final_class == stopped["stop"], "The terminal classification differs under independent replay")


def stream(group, seal):
    origin = fixed()
    base, src = origin["base"], origin["source"]
    stop = read_at(seal, locator("stop", group))
    ancestry(DESIGN, stop["code_seal"], seal)
    issued = read_at(seal, locator("source", group, compressed=True))
    require(issued["M"]["birth"] == MARK and issued["M"]["stage_sha256"] == OLD_STAMP,
            "A fresh stream changed the inherited source")
    require(stop["marks"] == {label: issued[label] for label in ("M", "K", "N") if issued[label] is not None},
            "The frozen terminal stop reports different M, K or N marks")
    k, births, payers, kc = read_phase(seal, group, "K")
    repeated, first_proof = proof_K(births, payers)
    same_K(issued, k, repeated, first_proof)
    result = {"group": group, "K": first_proof, "K_clock": kc, "stop_record": stop,
              "signed_28_mechanism": through_K(births, repeated)}
    stage = k
    final_class = "no_K"
    if repeated:
        n, births, payers, nc = read_phase(seal, group, "N", k)
        mark, paid, evidence = first_N(base, births, payers, src, repeated, origin["roots"])
        result["N_K1_K3"] = compare_intermediate(issued, evidence, mark, base, births, src, repeated)
        require(n["decision"] == issued["N"], "The stopped N tape and reported source disagree")
        result.update(N=evidence, N_clock=nc)
        stage = n
        final_class = "no_N"
        if mark:
            used, births, payers, uc = read_phase(seal, group, "use", n)
            later = thereafter(base, births, payers, src, repeated, mark, paid)
            claimed = read_at(seal, locator("transfer", group, compressed=True))
            result["target_K1_K3"] = compare_targets(claimed, later, used["decision"])
            result.update(transfer=later, transfer_clock=uc)
            stage = used
            final_class = "provisional_transfer" if later["first_qualifying_transfer"] else "no_transfer"
    recheck_stop_record(group, stop, stage, final_class)
    result.update(physical_terminal_stage=stage["stage_sha256"], result=final_class,
                  reached_absolute_birth=stage["terminal_absolute_birth"], fresh_accepted=stage["terminal_local_birth"],
                  fresh_draws=len(stage["raw"]), terminal_stop=stage["stop"],
                  final_clock=(result.get("transfer_clock") or result.get("N_clock") or kc))
    return result


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--seal", required=True)
    cli.add_argument("--group", type=int)
    args = cli.parse_args()
    ancestry(PARENT_SEAL, DESIGN, args.seal)
    checked_inputs(DESIGN, f"experiments/{FAMILY}/contract.json")
    scheduled = terminal_groups(args.seal)
    if args.group is not None:
        require(args.group in scheduled, "This stream has no released complete stop")
        scheduled = [args.group]
    kept, nearest = [], []
    for i in scheduled:
        result = stream(i, args.seal)
        receipt = save(f"stream-{i}-refereed.json.gz", result, compressed=True)
        stop = {"group": i, "decision": result["result"], "K": result["K"]["first_K"], "receipt": receipt,
                "terminal_absolute_birth": result["reached_absolute_birth"], "fresh_accepted": result["fresh_accepted"],
                "fresh_draws": result["fresh_draws"], "raw_dispositions": result["final_clock"]["dispositions"],
                "N_counts": result.get("N", {}).get("totals"), "transfer_counts": result.get("transfer", {}).get("counts_by_holder"),
                "first_28_use": (result["signed_28_mechanism"]["first_later_incidence"] or {}).get("birth"),
                "signed_Q_closures": result.get("N", {}).get("first_Q_closure_on_literal_cuts", {}),
                "accepted_by_phase": {"K": result["K_clock"]["absolute_end"] - MARK,
                    "N": result["N_clock"]["absolute_end"] - result["K_clock"]["absolute_end"] if "N_clock" in result else 0,
                    "use": result["transfer_clock"]["absolute_end"] - result["N_clock"]["absolute_end"] if "transfer_clock" in result else 0}}
        for row in result.get("N", {}).get("trials", ()):
            reading = row["raw"]
            tagged = {"group": i, "birth": row["birth"], "knot": row["knot"], "payer": row["payer"], "panel": row["panel"],
                      "intact_supporting_counts": [[c["inputs_before"], c["surviving_inputs"]] for c in reading["cohorts"].values()],
                      "all_originals_survive": reading["all_originals_survive_each_sign"], "status": row["status"],
                      "individual_releases": {label: [c["both_restore"], c["exclusive_via_Q"]] for label, c in reading["cuts"].items()}}
            nearest.append(tagged)
        kept.append(stop)
        print(json.dumps(stop), flush=True)
    if args.group is not None:
        return
    require(len(kept) == len(GROUPS) or kept[-1]["decision"] == "provisional_transfer", "The released tape is incomplete")
    require(all(r["decision"] != "provisional_transfer" for r in kept[:-1]), "A later stream starts after an earlier verified stop")
    out = {"seal": args.seal, "design": DESIGN, "physical_origin": OLD_STAMP, "parent_seal": PARENT_SEAL,
           "groups": kept, "fresh_actual_draws": sum(s["fresh_draws"] for s in kept),
           "fresh_accepted_births": sum(s["fresh_accepted"] for s in kept),
           "fixed_paid_source_births_counted_once": MARK, "fixed_physical_raw_draws_counted_once": fixed()["old_gate_replay"]["raw_draws"],
           "fresh_accepted_by_phase": dict(sum((Counter(s["accepted_by_phase"]) for s in kept), Counter())),
           "fresh_raw_dispositions": dict(sum((Counter(s["raw_dispositions"]) for s in kept), Counter())),
           "K_selected": sum(s["K"] is not None for s in kept),
           "K_with_joint_M_K_D_J_signed_liveness": sum(bool(s["K"] and s["K"]["complete_D_and_J_liveness"]) for s in kept),
           "N_selected": sum(s["transfer_counts"] is not None for s in kept),
           "first_physical_winners": sum(s["decision"] == "provisional_transfer" for s in kept),
           "overall_N_counts": dict(sum((Counter(x["N_counts"] or {}) for x in kept), Counter())),
           "exact_N_signed_cases": nearest,
           "complete_physical_gate_and_rng_replay": True, "fixed_origin_lower_D_replacement": fixed()["inherited_D_b7"]}
    print(save("referee.json", out))


if __name__ == "__main__":
    main()
