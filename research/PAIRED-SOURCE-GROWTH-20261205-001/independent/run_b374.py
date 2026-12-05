"""Rebuild the independent prospective phase receipts and final aggregate."""

import argparse
from collections import Counter
import gzip
import json
from itertools import combinations

from paired_inputs import ARTIFACT, HERE, donors, path, read_at, require, write
from paired_later import endpoints
from paired_phases import repeats, sources
from audit_later import read_selected_source
from canonical370 import native_check
from chronology370 import names, native_pairs
from paid370 import PaidSourceAudit, aliases, choose, gate, renamed
from relations370 import digest, stages


DESIGN = "28a624135df28ececc62a16b935475b630a71b5f"
DONORS = "89ea3155a063b30952846670e4765a7aa3dd2ad2"
SOURCES = "beb10acf04e50b442364660be9ece2a5e0d7a828"
REPEATS = "581a98ef4b4ea8eab826f8fdfe0fd73ef6487d7b"
LATER = "55734fa180593362cf7ee8ef0c31ce4f3a72f5ad"


def check_receipt(rel):
    raw = (HERE / rel).read_bytes()
    return json.loads(gzip.decompress(raw) if rel.endswith(".gz") else raw)


def tally(data, keep):
    xs = [(group, v) for group, v in data if keep(v)]
    return {"readings": len(xs), "births": len({(group, v["birth"]) for group, v in xs}), "histories": sorted({group for group, _ in xs})}


def identity_receipt(ids):
    nums = sorted(int(label, 16) for label in ids)
    return {"count": len(nums), "min": hex(nums[0]) if nums else None, "max": hex(nums[-1]) if nums else None,
            "sha256_of_ordered_integer_ids": digest(nums)}


def paid_obstruction():
    """Literal funding check for the only raw full N; no repair or new branch."""
    base = tuple(map(tuple, read_at(DONORS, path("donors", 1))["base"]))
    s = read_selected_source(read_at(SOURCES, path("enrollment", 1)))
    physical = read_at(LATER, path("later", 1))
    births = tuple(map(tuple, physical["births"]))
    age = 41
    d, law = s["lower_index"], births[age - 1]
    pair = tuple(physical["accepted_events"][age - 1]["held_pair"])
    true_prior = base + births[:age - 1]
    raw = base[:d] + base[d + 1:] + births[:age - 1]
    usable = sorted(set(combinations(law, 2)) & native_pairs(raw))
    supporters = [i for i, older in enumerate(true_prior) if set(pair) < set(older)]
    require(pair == (9, 22) and law == (9, 22, 36) and supporters == [d] and not usable,
            "The whole raw obstruction is not the loss of the sole actual payer through D")
    m = s["birth"]
    payers = tuple(tuple(row["held_pair"]) for row in physical["accepted_events"])
    paid = PaidSourceAudit(base, births[:m], payers[:m]).first_paid(s["axes"], d)
    require(paid["passes"], "The frozen D-omitted comparison does not qualify at source formation")
    before = paid["paid_rosters"]["omit_starting"]
    width = paid["selected"]["private_names"][0]
    prefix = []
    for age_now in range(m + 1, age):
        proposal = renamed(births[age_now - 1], width)
        actual = renamed(payers[age_now - 1], width)
        possible = aliases(before, proposal, max(names(before)) + 1)
        choice = choose(possible, actual)
        before += (proposal,)
        require(choice is not None and gate(before)["passes"], "The fixed private D history fails before the published payment boundary")
        prefix.append({"birth": age_now, "chosen_private_pair": choice})
    final_aliases = aliases(before, renamed(law, width), max(names(before)) + 1)
    require(not final_aliases, "A private D sponsor supplies a hidden legal payer at the declared failing step")
    return {"physical_group": 1, "first_unpaid_D_comparison_at": age, "actual_offer": law, "actual_drawn_pair": pair,
            "third_was_fresh": bool(set(law) - names(true_prior)), "only_actual_donor_index": d, "raw_starting_knot_D": base[d],
            "available_real_aliases_if_D_is_omitted": usable, "all_reached_lawful_private_D_steps_after_M": prefix,
            "all_private_aliases_at_failed_write": list(final_aliases)}


def aggregate():
    lower = check_receipt("donors_checked.json")
    m_source = check_receipt("sources_checked.json")
    k_source = check_receipt("repeats_checked.json")
    n_outcome = check_receipt("later_checked.json")
    stored = read_at(LATER, f"{ARTIFACT}/result.json")
    cases, final_dispositions, native_checks, strong_originals = [], {}, [], []
    for x in m_source["groups"]:
        if x["M"] is None:
            continue
        i = x["group"]
        raw = check_receipt(x["receipt"]["file"])
        final_dispositions[i] = raw["physical_trace"]["dispositions"]
        roster = tuple(map(tuple, read_at(DONORS, path("donors", i))["base"]))
        source = read_at(SOURCES, path("enrollment", i))
        bodies = tuple(map(tuple, source["births"]))
        target = tuple(x["M"]["axes"])
        observed = stages(roster + bodies[:-1], bodies[-1], target)
        checked = native_check(target, observed["after"])
        require(checked["is_knot"] and len(observed["before"]) == 16 and checked["allowed_count"] == 14, "A selected original reading fails the canonical finite knot criterion")
        native_checks.append({"group": i, "birth": len(bodies), "axes": target, **checked})
    for x in k_source["groups"]:
        if "receipt" in x:
            proof = check_receipt(x["receipt"]["file"])
            final_dispositions[x["group"]] = proof["physical_trace"]["dispositions"]
    raw_vars_by_group = {}
    for x in n_outcome["groups"]:
        i = x["group"]
        proof = check_receipt(x["details"]["file"])
        final_dispositions[i] = proof["physical_chronology"]["dispositions"]
        cases.extend(((i, r) for r in proof["raw_readings"]["losses"]))
        raw_vars_by_group[i] = proof["direct_payer_receipt"]
        for case in x["best_reached_cases"]:
            raw = case["physical"]
            if raw["joint_D_J_exclusive"]:
                checked = native_check(tuple(raw["axes"]), raw["after"])
                require(checked["is_knot"] == raw["exact_16_to_14"], "A strongest candidate's physical knot check differs")
                native_checks.append({"group": i, "birth": raw["birth"], "axes": raw["axes"], **checked})
                original_rows = {}
                for sign, row in raw["distinct_intact_and_restored_originals"].items():
                    original_rows[sign] = {"intact": identity_receipt(row["intact_full_originals"]),
                                           "restored": {label: identity_receipt(cut["ids"]) for label, cut in row["restored"].items()}}
                strong_originals.append({"group": i, "birth": raw["birth"], "axes": raw["axes"], "originals_by_sign": original_rows})
    group_trace = Counter()
    for stats in final_dispositions.values():
        group_trace.update(stats)
    counts = n_outcome["counts"]
    exact = {"later_births": counts["later_births"], "later_draws": sum(group_trace.values()) - sum(x["raw_draws"] for x in m_source["groups"] if "raw_draws" in x)
             - sum(x["draws"] for x in k_source["groups"] if "draws" in x), "readings": counts["scored_reading_panels"],
             "direct_readings": counts["direct_opportunities"], "all_losses": tally(cases, lambda _: True), "decision": n_outcome["decision"]}
    require(all(stored[k] == v for k, v in exact.items()), "The issued terminal aggregate changes an independently verified tally")
    splits = {}
    for label, direct in (("direct", True), ("indirect", False)):
        subset = [(i, v) for i, v in cases if v["direct"] == direct]
        q_layout = {i: {r["birth"]: r["both_old_Q_words_remain"] for r in check_receipt(g["details"]["file"])["raw_readings"]["double_cut_Q_liveness"]["rows"]}
                    for i, g in ((v["group"], v) for v in n_outcome["groups"])}
        live = [r for r in subset if q_layout[r[0]][r[1]["birth"]]]
        predicates = {"losses": lambda r: True, "shape_and_survival": lambda r: r["all_originals_survive_each_sign"] and r["exact_16_to_14"],
                      "single_erasures_ineffective": lambda r: not (r["cuts"]["omit_M"]["both_restore"] or r["cuts"]["omit_K"]["both_restore"]),
                      "joint_restores": lambda r: r["cuts"]["omit_M_K"]["both_restore"], "joint_exclusive": lambda r: r["cuts"]["omit_M_K"]["exclusive_via_Q"],
                      "both_sources_necessary_to_restore_exclusively": lambda r: r["neither_single_source_cut_restores_but_joint_does"] and r["cuts"]["omit_M_K"]["exclusive_via_Q"],
                      "complete_logical_cuts": lambda r: r["joint_D_J_exclusive"], "strict_with_surviving_inputs": lambda r: r["raw_exclusive_same_input"],
                      "full_raw": lambda r: r["raw_full_direct"]}
        split = {name: tally(subset, keep) for name, keep in predicates.items()}
        split["double_Q_alive"] = tally(live, lambda _: True)
        possible = [(i, v) for i, v in subset if v["raw_full_direct"] and raw_vars_by_group[i][str(v["birth"])]["all_six_actual_at_N"]
                    and raw_vars_by_group[i][str(v["birth"])]["paid_passes"]]
        split["primary"] = tally(possible, lambda _: True)
        for n in range(1, 4):
            for keys in combinations(("omit_M_K", "omit_D", "omit_J"), n):
                split["exclusive_" + "+".join(keys)] = tally(subset, lambda r: all(r["cuts"][k]["exclusive_via_Q"] for k in keys))
        require(split == stored["counts"][label], "A group, reading, or unique physical-birth denominator differs")
        splits[label] = split
    return {"design": DESIGN, "endpoint_seal": LATER, "all_selected_donors": lower["fresh_rosters_selected"], "totals": exact,
            "by_directness": splits, "distinct_raw_dispositions_across_all_phases": dict(group_trace), "native_finite_checks": native_checks,
            "exact_original_cohort_ranges_and_digests": strong_originals,
            "no_payer_in_raw_lower_cut_before_sole_full_reading": paid_obstruction()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("donors", "sources", "repeats", "later", "aggregate"))
    phase = parser.parse_args().phase
    if phase == "donors":
        result = donors(DESIGN, DONORS)
    elif phase == "sources":
        result = sources(DESIGN, DONORS, SOURCES)
    elif phase == "repeats":
        result = repeats(DESIGN, DONORS, SOURCES, REPEATS)
    elif phase == "later":
        result = endpoints(DESIGN, DONORS, SOURCES, REPEATS, LATER)
    else:
        result = aggregate()
    print(write(f"{phase}_checked.json", result))
