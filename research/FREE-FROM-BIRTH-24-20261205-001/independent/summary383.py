"""Reconcile the terminal aggregate against the hashed independent receipts."""

import argparse
from collections import Counter
import gzip
from hashlib import sha256
import json
from subprocess import check_output

from fixed383 import ARTIFACT, HERE, MARK, PARENT_SEAL, ROOT, read_at, require, save, seed
from replay381 import match_fields
from replay379 import native


N_NAMES = {"N_actual_payment_prefixes": "actual_payment_prefixes", "N_Q_live_prefixes": "Q_live_prefixes",
           "N_actual_payment_and_Q_live_prefixes": "actual_payment_and_Q_live_prefixes", "N_births": "accepted_after_K",
           "N_direct_panels": "direct_panels", "N_exact": "canonical_panels", "N_raw_full": "raw_complete"}


def reconciled(index):
    seal = index["seal"]
    claimed = read_at(seal, f"{ARTIFACT}/summary.json")
    count, exact_rows = Counter(), []
    require(index["parent_seal"] == PARENT_SEAL and index["fixed_paid_source_births_counted_once"] == MARK
            and index["fixed_physical_raw_draws_counted_once"] == claimed["shared_upper_offers"] == 73
            and claimed["shared_lower_layers"] == 1 and claimed["shared_lower_knots"] == 34
            and claimed["shared_originals"] == 27 and claimed["shared_upper_births"] == MARK
            and claimed["registered_streams"] == 8 and claimed["streams_reached"] == len(index["groups"])
            and claimed["first_repeats"] == index["K_selected"] and claimed["intermediates"] == index["N_selected"],
            "The sealed aggregate changes the fixed origin or reached group denominator")
    for expected, issued in zip(index["groups"], claimed["streams"], strict=True):
        i = expected["group"]
        cert = expected["receipt"]
        blob = (HERE / cert["file"]).read_bytes()
        require(sha256(blob).hexdigest() == cert["sha256"], "One independent group record changed before rollup")
        checked = json.loads(gzip.decompress(blob))
        markers = {label: mark["birth"] for label, mark in checked["stop_record"]["marks"].items()}
        require((issued["stream"], issued["seed"], issued["marks"], issued["stop"], issued["end"]) ==
                (i, seed(i), markers, checked["result"], checked["reached_absolute_birth"]),
                "A group stop or source marker differs in the terminal aggregate")
        stages = expected["accepted_by_phase"]
        dispositions = expected["raw_dispositions"]
        local = Counter({"K_window_births": stages["K"], "N_window_births": stages["N"],
                         "new_births": expected["fresh_accepted"], "new_offers": expected["fresh_draws"],
                         "refused": dispositions["rejected"], "repeats": dispositions["repeat"]})
        near = checked.get("N")
        if near is not None:
            actual_K = checked["K"]["first_K"]
            source_at_K = {k: all(actual_K["literal_signed_cuts"][k].values()) for k in ("omit_M_K", "omit_D", "omit_J")}
            require(issued["Q_live_at_K"] == source_at_K, "The exact availability of both signed words at K differs")
            local.update({"K_all_three_deletions_live": int(all(source_at_K.values())),
                          "K_introducing_live": int(source_at_K["omit_J"]), "K_lower_live": int(source_at_K["omit_D"])})
            local.update({a: near["totals"].get(b, 0) for a, b in N_NAMES.items()})
            local["N_all_original_siblings"] = sum(r["raw"]["all_originals_survive_each_sign"] for r in near["trials"])
            prefix = {r["birth"]: r for r in near["prefixes"]}
            for row in near["trials"]:
                panel, cuts = row["panel"], row["raw"]["cuts"]
                native(panel["axes"], panel["after"], panel["slot"])
                exact_rows.append({"stream": i, "birth": row["birth"], "holder": panel["holder"], "slot": panel["slot"],
                                   "knot": row["knot"], "payer": row["payer"], "axes": panel["axes"], "words": panel["losses"],
                                   "all_survive": row["raw"]["all_originals_survive_each_sign"], "raw_full": row["raw"]["raw_full_direct"],
                                   "counts_per_sign": [[c["inputs_before"], c["surviving_inputs"]] for c in row["raw"]["cohorts"].values()],
                                   "cuts": {label: {"restores": c["both_restore"], "only_Q": c["exclusive_via_Q"]} for label, c in cuts.items()},
                                   "common_endpoint_payer": prefix[row["birth"]]["common_actual_payment"], "passes": row["status"] == "enrolled_N"})
            closes = near["first_Q_closure_on_literal_cuts"]
            request = near["first_requested_D_pair"]
        else:
            closes = checked["K"]["known_closures_with_complete_before_states"]
            request = checked["K"]["first_D_request"]
        require(Counter(issued["counts"]) == local and
                {k: v["birth"] for k, v in issued["first_Q_closures"].items()} == {k: v["birth"] for k, v in closes.items()},
                "A global phase denominator or earliest closure differs")
        asked = issued["first_D_request"]
        require((asked is None) == (request is None), "The terminal D request is attached to another physical phase")
        if asked:
            require((asked["birth"], asked["payer"], asked["both_shadows_paid_actual"]) ==
                    (request["birth"], request["pair"], request["shadow_reached"] and
                     all(x.get("drew_actual", False) for x in request["selected_first_write"].values())),
                    "The rollup changes the first accepted D request or the exact shadow payment")
        occurrence = checked["signed_28_mechanism"]["first_later_incidence"]
        saved = issued["earliest_post_M_28_through_K_or_cap"]
        require((saved is None) == (occurrence is None) and
                (saved is None or (saved["birth"], saved["knot"]) == (occurrence["birth"], occurrence["physical_knot"])),
                "The first accepted incidence of distinction 28 differs")
        count.update(local)
    require(Counter(claimed["counts"]) == count, "The independent raw and accepted totals disagree with the sealed aggregate")
    for actual, issued in zip(exact_rows, claimed["N_exact_candidates"], strict=True):
        match_fields(issued, actual, actual.keys(), "An independently checked N loss, signed cohort or paid endpoint differs")
    if index["N_selected"] == 0:
        ls = check_output(["git", "ls-tree", "-r", "--name-only", seal, "--", f"{ARTIFACT}/streams"], cwd=ROOT, text=True)
        require(all(not p.endswith(("/use.json", "/transfer.json.gz")) for p in ls.splitlines())
                and claimed["final_exact_candidates"] == [] and claimed["winner"] is None,
                "The no-N seal contains an opened final window")
    return {"sealed_terminal_aggregate_sha256": sha256(check_output(
                ["git", "show", f"{seal}:{ARTIFACT}/summary.json"], cwd=ROOT)).hexdigest(),
            "verified_independent_counts": count, "all_exact_N_candidates_checked": len(exact_rows),
            "native_K1_K3_candidates_checked": len(exact_rows),
            "final_window_unopened": index["N_selected"] == 0}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--seal", required=True)
    args = cli.parse_args()
    receipt = json.loads((HERE / "referee.json").read_bytes())
    require(receipt["seal"] == args.seal, "The existing independent receipt belongs to another release")
    receipt["agrees_with_scientific_summary"] = reconciled(receipt)
    print(save("referee.json", receipt))
