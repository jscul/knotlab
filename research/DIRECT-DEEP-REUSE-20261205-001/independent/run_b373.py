"""Regenerate the independent phase receipts and reconcile the final aggregate."""

import argparse
from collections import Counter
import gzip
import json

from actual_comparison import HERE
from audit_later import read_selected_source
from canonical370 import native_check
from direct_inputs import ARTIFACT, donor_sample, path, read_at, require, write
from direct_later import continuity_sample
from direct_sources import source_sample
from joint_omissions_diagnostic import DONORS, OUTCOMES, SOURCES
from relations370 import stages


FREEZE = "480ae3c608120f307caa37cc31348b387b278c50"


def receipt(name):
    p = HERE / name
    raw = p.read_bytes()
    return json.loads(gzip.decompress(raw) if p.suffix == ".gz" else raw)


def tally(named, select):
    reached = [(i, l) for i, l in named if select(l)]
    return {"readings": len(reached), "births": len({(i, l["birth"]) for i, l in reached}), "histories": sorted({i for i, _ in reached})}


def aggregate():
    seed = receipt("donors_verified.json")
    source = receipt("formation_verified.json")
    later = receipt("later_verified.json")
    saved = read_at(OUTCOMES, f"{ARTIFACT}/result.json")
    groups = later["later_groups"]
    statuses, dispositions = Counter(), Counter()
    selected = []
    native = []
    for row in source["groups"]:
        i = row["group"]
        closed = read_at(SOURCES, path("enrollment", i))
        selected.append({"group": i, "selected": closed["decision"]})
        f = receipt(row["detailed_receipt"]["filename"])
        statuses.update(a["status"] for a in f["exact_source_ranking"]["attempts_in_order"])
        if row["selected"]:
            roster = tuple(map(tuple, read_at(DONORS, path("donors", i))["base"]))
            writes = tuple(map(tuple, closed["births"]))
            q = read_selected_source(closed)
            measured = stages(roster + writes[:-1], writes[-1], q["axes"])
            k = native_check(q["axes"], measured["after"])
            require(len(measured["before"]) == 16 and k["allowed_count"] == 14 and k["is_knot"] and measured["newly_lost"] == q["forbidden"],
                    "One selected new source fails the canonical finite knot check")
            native.append({"group": i, "birth": q["birth"], "axes": q["axes"], **k})
    named = []
    for row in later["groups"]:
        i = row["group"]
        dispositions.update(row["whole_physical_dispositions"])
        for loss in receipt(row["detailed_receipt"]["filename"])["loss_cases"]:
            named.append((i, loss))
    sums = later["counts"]
    exact = {"selected_donors": seed["selected_donors"], "enrolled": len(later["enrolled_groups"]),
             "formation_births": source["counts"]["source_births"], "formation_draws": sum(r["raw_draws"] for r in source["groups"]),
             "formation_trials": dict(statuses), "opened_groups": groups, "unopened_enrolled_groups": later["not_opened"],
             "later_births": sums["accepted_births"], "readings": sums["all_later_readings"], "direct_readings": sums["direct_panels"],
             "losses": tally(named, lambda _: True), "decision": later["first_full_direct"], "sources": selected}
    exact["later_draws"] = sum(dispositions.values()) - exact["formation_draws"]
    require(all(saved[k] == v for k, v in exact.items()), "A terminal aggregate changes a verified clock, reading, source or omission count")
    names = {"M": "omit_M", "D": "omit_starting", "J": "omit_J"}
    by_direct = {}
    for code, direct in (("direct", True), ("indirect", False)):
        samples = [(g, r) for g, r in named if r["holder_in_actual_offer"] == direct]
        stats = {"all_losses": tally(samples, lambda r: True),
                 "full_shape_and_survival": tally(samples, lambda r: r["new_canonical_16_to_14"] and r["all_survive_on_both_signs"]),
                 "three_exclusive_same_input": tally(samples, lambda r: r["raw_strict_and_same_input"]),
                 "full_raw_three": tally(samples, lambda r: r["raw_strict_and_same_input"] and r["new_canonical_16_to_14"] and r["all_survive_on_both_signs"])}
        for side in ("M", "D", "J", "MD", "MJ", "DJ", "MDJ"):
            stats[f"exclusive_{side}"] = tally(samples, lambda r: all(r["signed_cuts"][names[k]]["only_via_old_relation"] for k in side))
        zero = tally(samples, lambda r: False)
        require(not stats["three_exclusive_same_input"]["readings"] and not sums.get("raw_two_cut_with_surviving_signed_inputs", 0),
                "This aggregate’s explicit zero-paid check requires the independently verified zero surviving raw candidates")
        stats.update(two_cut_paid_M_D=zero, paid_three=zero, full_paid_three=zero)
        require(saved["comparison"][code] == stats, "A reported split by direct incidence or independent cuts differs")
        by_direct[code] = stats
    for item in saved["open_history_checks"]:
        read_at(OUTCOMES, item["path"], item["sha256"])
    return {"design": FREEZE, "outcome_seal": OUTCOMES, "aggregate": exact, "by_direct_incidence": by_direct,
            "total_raw_dispositions_with_enrollment": dict(dispositions), "canonical_enrollment_checks": native}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("donors", "formation", "later", "aggregate"))
    action = parser.parse_args().phase
    if action == "donors":
        name, result = "donors_verified.json", donor_sample(FREEZE, DONORS)
    elif action == "formation":
        name, result = "formation_verified.json", source_sample(FREEZE, DONORS, SOURCES)
    elif action == "later":
        name, result = "later_verified.json", continuity_sample(FREEZE, DONORS, SOURCES, OUTCOMES)
    else:
        name, result = "aggregate_verified.json", aggregate()
    print(write(name, result))
