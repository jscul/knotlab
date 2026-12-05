"""Independent binding of the three B374 payment phases to their respective seals."""

import argparse
from collections import Counter
import gzip
import json
from subprocess import check_output
from time import perf_counter

from audit374 import (HERE, ROOT, SourcePayments, archive, audit, comparison_histories, double_liveness, final_payers,
                      fixed_k, need, previous, read_endpoint)


TICKET = HERE.parent.name
FAMILY = f"artifacts/{TICKET}/{TICKET}-E001_free"
DESIGN = "28a624135df28ececc62a16b935475b630a71b5f"
SOURCE_ARMS = ("keep_M_K", "omit_M", "omit_K", "omit_M_K")


def read(seal, name, group=None, packed=False):
    label = f"/group-{group}" if group is not None else ""
    return previous.git_record(seal, f"{FAMILY}/{name}{label}.json" + (".gz" if packed else ""))


def normal(value):
    return json.loads(previous.encode(value))


def m_record(donors, sources, group):
    donor, donor_ref = read(donors, "donors", group)
    formed, formed_ref = read(sources, "enrollment", group)
    chosen, chosen_ref = read(sources, "source-control", group, True)
    base, born = tuple(map(tuple, donor["base"])), tuple(map(tuple, formed["births"]))
    need(formed["decision"] == chosen.get("source_decision") and formed["stage_sha256"] == chosen["stage_sha256"] == previous.stamp(base + born)
         and formed["donor_sha256"] == previous.stamp(donor), "The private formation receipt has a different immutable source")
    return base, formed, chosen, {"donor": donor_ref, "enrollment": formed_ref, "source": chosen_ref}


def check_m(donors, sources, group):
    base, formed, chosen, refs = m_record(donors, sources, group)
    issued, roster_ref = read(sources, "formation-readings", group, True)
    review = SourcePayments(base, formed)
    trials = []
    prior_rank = None
    for row in issued["attempts"]:
        result = review.measure(row)
        rank = (row["source_birth"], row["quartet"], row["old_excluded"], row["starting_index"])
        need(result["status"] == row["status"] and (prior_rank is None or prior_rank < rank)
             and (not trials or trials[-1]["status"] != "selected"), "The private M ranking changes a reached eligibility")
        prior_rank = rank
        trials.append(result)
    selected = formed["decision"]
    if selected:
        need(trials and trials[-1]["status"] == "selected"
             and all(normal(trials[-1][k]) == selected[k] for k in ("source", "founder", "baseline", "J_choice")),
             "Independent funding finds a different first M")
        _, _, state = archive.assemble(base, formed, chosen)
    else:
        need(not trials or trials[-1]["status"] != "selected", "An independent M is missing from the stopped record")
        state = None
    return {"group": group, "records": refs | {"attempts": roster_ref}, "trials": trials, "accepted": selected,
            "local": state, "statuses": dict(Counter(r["status"] for r in trials))}


def check_prefix(child, parent, phase, cap):
    age = parent["terminal_birth"]
    key = "enrollment_sha256" if phase == "repeat" else "repeat_sha256"
    need(child["phase"] == phase and child[key] == previous.stamp(parent)
         and child["starting_accepted_position"] == age and child["requested_absolute_cap"] == age + cap
         and child["births"][:age] == parent["births"] and child["accepted_events"][:age] == parent["accepted_events"]
         and child["raw"][:len(parent["raw"])] == parent["raw"] and child["refusals"][:len(parent["refusals"])] == parent["refusals"],
         "A later phase changes a sealed accepted tape or its stop")


def availability(states):
    return {word for word, witness in states.items() if witness is not None}


def compare_chronology(paid, snapshots, rows, m, k):
    """Match every reached payer and legality receipt against the independently ordered writes."""
    full_source_actual = True
    flags = {}
    for age, issued in enumerate(rows["steps"], m+1):
        need(issued["birth"] == age, "A paid comparison skips an accepted clock position")
        expected_names = set(paid) if k is not None and age >= k else set(paid) - {"omit_K", "omit_M_K"}
        need(expected_names == set(issued["arms"]), "The historical twins open outside the K lock")
        verified = {}
        for name, given in issued["arms"].items():
            trace = paid[name]["steps"]
            i = age - m - 1
            if i >= len(trace):
                need(not given["passes"] and given["stopped_at"] == paid[name]["first_failure"]["birth"], "A dead private history was resumed")
                verified[name] = False
                continue
            own = trace[i]
            if "omitted_K" in own:
                need(given["passes"] and given["skips_K"] and own["birth"] == k
                     and normal(own["fixed_payer"]) == given["reference_payer"], "The skip-K arm changes its locked birth or reference payer")
                verified[name] = True
                continue
            if name == "omit_J":
                checked = own["introducing_comparison"]
                payer = checked["payer"]
                have = payer in checked["funding"]["all"]
                used = checked["passes"]
                need(normal(payer) == given["proof"]["intended_payer"] and own["prefix_sha256"] == given["proof"]["before_sha256"],
                     "The frozen J comparison uses a different prefix or payer")
            else:
                checked = own["check"]
                have, used = own["actual_pair_held"], own["actual_pair_used"]
                known_aliases = {tuple(alias["held_pair"]) for alias in given["funding"]["aliases"]}
                need(set(checked["funding"]["all"]) == known_aliases and normal(own["fixed_payer"]) == given["reference_payer"]
                     and own["paid_stage_before_sha256"] == given["before_sha256"] and normal(checked["offer"]) == given["mapped_knot"],
                     "The reference changes an alias, written law or preserved payer")
            need(checked["passes"] == given["passes"] and have == given["actual_pair_held"] and used == given["actual_pair_used"],
                 "The registered private arm reaches a different gate, payer or endpoint")
            verified[name] = used
            if checked["reason"] is not None:
                status = ("specified_pair_unavailable" if name == "omit_J" else "reference_payer_unavailable") if checked["reason"] == "unpaid" else "whole_stage_gate_failed"
                need(status == given["status"], "The producer misclassifies the exact first refusal")
            elif age in snapshots[name]:
                need(previous.stamp(snapshots[name][age].paid) == issued["after"]["paid"][name], "Paid stages differ on a reached legal prefix")
        full_source_actual = full_source_actual and all(v for name, v in verified.items() if name in SOURCE_ARMS)
        flags[age] = full_source_actual
    for name, trace in paid.items():
        own = trace["first_failure"]
        given = rows["first_failure"].get(name)
        need((own["birth"] if own else None) == (given["birth"] if given else None), "An arm has a different first paid boundary")
    return flags


def check_k(base, formed, repeat, m, source):
    check_prefix(repeat, formed, "repeat", 64)
    births, payers = audit.archived_payers(repeat)
    k, records = fixed_k(base, births, m, source["q"], source["forbidden"])
    fixed = repeat["decision"]
    if k:
        need(fixed and k == fixed["birth"] == len(births) and tuple(fixed["knot"]) == births[k-1]
             and tuple(fixed["drawn_pair"]) == payers[k-1] and fixed["offer"] == repeat["accepted_events"][k-1]
             and availability(fixed["source_M_off_before"]) == set(source["forbidden"]) and not availability(fixed["source_M_off_after"]),
             "Enrollment to K does not terminate at the first physical re-exclusion")
    else:
        need(not fixed and len(births) == m + 64, "A K miss drops part of its registered window")
    return k, records, births, payers


def check_repeat(donors, sources, repeats, group):
    base, formed, chosen, refs = m_record(donors, sources, group)
    controls, j, source = archive.assemble(base, formed, chosen)
    m = formed["terminal_birth"]
    repeat, repeat_ref = read(repeats, "repeat", group)
    paired, paired_ref = read(repeats, "repeat-control", group, True)
    k, records, births, payers = check_k(base, formed, repeat, m, source)
    original = paired["pair"]
    need(original["first_repeat"] == repeat["decision"] and repeat["stage_sha256"] == paired["stage_sha256"] == previous.stamp(base + births),
         "The K comparison receipt points to a different stage")
    private, snapshots = comparison_histories(base, births, payers, m, k, controls, j)
    flags = compare_chronology(private, snapshots, original, m, k)
    return {"group": group, "records": refs | {"repeat": repeat_ref, "controls": paired_ref}, "M": m, "K": k, "K_prefixes": records,
            "private": private, "four_actual_after_M": flags[repeat["terminal_birth"]]}


def inspect_later(donors, sources, repeats, outcome, group):
    base, formed, chosen, refs = m_record(donors, sources, group)
    initial, j, source = archive.assemble(base, formed, chosen)
    repeat, repeat_ref = read(repeats, "repeat", group)
    later, later_ref = read(outcome, "later", group)
    issued, reading_ref = read(outcome, "later-readings", group, True)
    summary, summary_ref = read(outcome, "summary", group)
    m = formed["terminal_birth"]
    founder = formed["decision"]["founder"]["founder_birth"]
    d = formed["decision"]["source"]["starting_index"]
    k, _, _, _ = check_k(base, formed, repeat, m, source)
    check_prefix(later, repeat, "continuation", 96)
    births, payers = audit.archived_payers(later)
    need(k is not None and summary == issued["summary"] and summary["M"] == m and summary["K"] == k
         and summary["end"] == later["terminal_birth"] == len(births) and summary["decision"] == later["decision"]
         and later["enrollment_sha256"] == repeat["enrollment_sha256"] == previous.stamp(formed)
         and later["repeat_decision"] == repeat["decision"] == issued["pair"]["first_repeat"], "The later paid test changes its frozen M or K")
    private, snapshots = comparison_histories(base, births, payers, m, k, initial, j)
    flags = compare_chronology(private, snapshots, issued["pair"], m, k)
    liveness = double_liveness(base, births, m, k, source["q"], source["forbidden"])
    closed = liveness["first_reexclusion"]
    claimed = issued["pair"]["double_Q_first_closed"]
    need((closed["birth"] if closed else None) == (claimed["birth"] if claimed else None), "An exact Q release ends at a different birth")
    live_at = {}
    for own, saved in zip(liveness["prefixes"], issued["pair"]["steps"][k-m-1:], strict=True):
        need(own["birth"] == saved["birth"] and availability(own["states"]) == set(saved["double_Q_after"])
             and own["cut_digest"] == saved["after"]["raw"]["omit_M_K"], "Exact paired liveness or its raw cut differs")
        live_at[own["birth"]] = own["live"]
    reviewed = []
    flag_differences = []
    for row in summary["losses"]:
        age = row["birth"]
        pay = final_payers(private, m, age)
        failed = sorted(name for name, result in pay.items() if not result["lawful"])
        actual = {name: bool(result["used"]) for name, result in pay.items()}
        need(row["actual_at_N"] == actual and row["paid_passes"] == (not failed) and row["failed_paid_arms"] == failed
             and row["all_six_actual_at_N"] == all(actual.values()) and row["double_Q_both_available"] == live_at[age],
             "A signed loss uses a different paid history, actual common pair or paired liveness")
        if flags[age] != row["all_actual_post_M"]:
            flag_differences.append({"birth": age, "four_arms": flags[age], "reported": row["all_actual_post_M"]})
        if row["primary"] or row["raw_passes"] or len(row["exclusive"]) >= 2:
            own = read_endpoint(base, births, m, k, founder, d, source, row, private, snapshots)
            strict = [name for name in row["exclusive"] if name in ("omit_M_K", "omit_D", "omit_J")]
            need(own["direct"] == row["direct"] and own["same_input_every"] == row["all_survive"]
                 and own["exact_16_to_14"] == row["exact_16_to_14"] and own["single_cuts_exclude"] == row["singles_absent"]
                 and own["strict_restorations"] == strict and own["primary"] == row["primary"], "The later signed paid test changes its classification")
            counts = own["original_support"]
            need([[counts[w]["survives"], counts[w]["support"]] for w in own["signs"]] == row["survivors_and_supports"],
                 "The issued signed support totals disagree")
            reviewed.append(own)
    hits = [r for r in reviewed if r["primary"]]
    stop = summary["decision"]
    if hits:
        first = hits[0]
        need(stop and first["birth"] == stop["birth"] == len(births) and normal(first["axes"]) == stop["axes"]
             and normal(first["signs"]) == stop["signs"], "A different independently qualified endpoint ends the physical history")
    else:
        need(stop is None and len(births) == k + 96, "An opened history ends early without an independent qualifying endpoint")
    return {"group": group, "M": m, "K": k, "N_or_cap": len(births), "first_liveness_loss": closed,
            "records": refs | {"repeat": repeat_ref, "later": later_ref, "readings": reading_ref, "summary": summary_ref},
            "private": private, "paid_loss_receipts": reviewed, "source_drawn_pair_flag_differences": flag_differences,
            "stopping_witness": hits[0] if hits else None}


def groups_with(revision, kind):
    paths = set(check_output(["git", "ls-tree", "-r", "--name-only", revision, f"{FAMILY}/{kind}"], cwd=ROOT, text=True).splitlines())
    return [i for i in range(8) if f"{FAMILY}/{kind}/group-{i}.json" in paths]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("sources", "repeats", "later"))
    parser.add_argument("--code", required=True)
    parser.add_argument("--donors", required=True)
    parser.add_argument("--sources", required=True)
    parser.add_argument("--repeats")
    parser.add_argument("--outcome")
    parser.add_argument("--groups", type=int, nargs="+")
    args = parser.parse_args()
    began = perf_counter()
    declaration = f"research/{TICKET}/preregistration.md"
    latest = args.outcome or args.repeats or args.sources
    need(previous.git_bytes(DESIGN, declaration) == previous.git_bytes(latest, declaration), "A release changes the frozen study design")
    code_path = f"experiments/{TICKET}/{TICKET}-E001_free"
    for name in ("growth", "paired", "job"):
        file = f"{code_path}/{name}.py"
        need(previous.git_bytes(args.code, file) == previous.git_bytes(latest, file), "A released phase changes the sealed producer")
    files = {"sources": "enrollment", "repeats": "repeat", "later": "later"}
    groups = args.groups if args.groups is not None else groups_with(latest, files[args.phase])
    need(groups == sorted(set(groups)), "Compare immutable groups in their physical order")
    receipt = []
    for group in groups:
        if args.phase == "sources":
            report = check_m(args.donors, args.sources, group)
            overview = {"M": (report["accepted"] or {}).get("source", {}).get("source_birth"), "statuses": report["statuses"]}
        elif args.phase == "repeats":
            report = check_repeat(args.donors, args.sources, args.repeats, group)
            overview = {k: report[k] for k in ("M", "K", "four_actual_after_M")}
        else:
            report = inspect_later(args.donors, args.sources, args.repeats, args.outcome, group)
            overview = {"end": report["N_or_cap"], "first_Q_reexclusion": (report["first_liveness_loss"] or {}).get("birth"),
                        "raw_and_paid_endpoints_checked": len(report["paid_loss_receipts"]), "hit": bool(report["stopping_witness"])}
        receipt.append(report)
        failures = {arm: (t["first_failure"] or {}).get("birth") for arm, t in report.get("private", {}).items()}
        print(json.dumps({"group": group, **overview, "paid_first_failures": failures}), flush=True)
    receipts = {"design": DESIGN, "code": args.code, "donors": args.donors, "sources": args.sources,
                "repeats": args.repeats, "outcome": args.outcome, "groups": receipt}
    name = f"{args.phase}_replay" + ("_" + "_".join(map(str, groups)) if args.groups is not None else "")
    with (HERE / f"{name}.json.gz").open("xb") as output:
        output.write(gzip.compress(previous.encode(receipts), mtime=0))
    print(f"{perf_counter() - began:.2f} seconds")


if __name__ == "__main__":
    main()
