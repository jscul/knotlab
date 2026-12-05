"""Exact full-input and funding certificates on the two sealed group-2 near cases."""

from fresh_control import first_template, follow_forks, mapped
from further_audit import exact_ids, path
from further_inputs import compare_suffix_ledger, read_at, save
from further_reading import (AGE, Project, counterpart_51, exact_loss, first_distinctions, identity_summary, known_parent,
                             require, stripped)


SEAL = "1bf063ebf602413cba3251bb4f72175bc6d577b6"


def audit():
    parent = known_parent()
    base = parent["base"]
    body = read_at(SEAL, path("physical", 2))
    _, suffix, payers, _ = compare_suffix_ledger(2, body, parent)
    full = parent["prefix"] + suffix
    history = first_distinctions(base, full)
    plan = first_template(parent)
    bare = counterpart_51(parent, suffix, payers)
    fresh = follow_forks(parent, plan, suffix, payers)
    fail = bare["first_failure"]
    null_fail = fresh["first_failures"]["null"]
    require(fail["birth"] == null_fail["birth"] == 75 and (6, 19) in fail["all_native_aliases"] and not fail["donors"]
            and not null_fail["private_gate_or_payer"]["donors"], "The decisive paid histories do not first fail on the exact drawn payer at 75")
    raw_pre = base + full[:74]
    cut_pre = stripped(base, full, 74, (AGE,))
    paid_pre = {k: plan["root_rosters"][k] + tuple(mapped(law) for law in suffix[:23]) for k in ("true", "null")}
    recorded = body["accepted_events"][23]
    payer = tuple(recorded["held_pair"])
    witnesses = {}
    for name, stage in (("actual", raw_pre), ("literal_omit_51", cut_pre), *paid_pre.items()):
        witnesses[name] = {str(pair): [{"roster_index_zero_based": i, "law": old} for i, old in enumerate(stage) if set(pair) < set(old)]
                           for pair in (payer, (6, 19))}
    require(recorded["payer_roster_indices"] == [82] and witnesses["actual"][str(payer)] == [{"roster_index_zero_based": 82, "law": (7, 19, 32)}]
            and witnesses["literal_omit_51"][str((6, 19))] == [{"roster_index_zero_based": 23, "law": (6, 17, 19)}]
            and witnesses["null"][str(payer)] == [] and witnesses["true"][str(payer)] == [{"roster_index_zero_based": 84, "law": (7, 19, 32)}],
            "The exact sole donor or still-available alternate has a different literal provenance")
    cases = []
    data = read_at(SEAL, path("readings", 2))
    for age in (55, 101):
        for row in data["losses"]:
            if row["birth"] != age:
                continue
            axes, sign = tuple(row["axes"]), row["words"][0]
            with Project(base + full[:age - 1]) as before, Project(base + full[:age]) as after:
                readings = {"holder": row["holder"], "slot": row["slot"], "axes": axes,
                            "before": list(before.table(axes)), "after": list(after.table(axes))}
            result = exact_loss(parent, full, age, readings, sign, history[row["holder"]], age < fail["birth"],
                                fresh["steps"][age - AGE - 1]["both_lawful_at_N"], True)
            restoration = {}
            cut = stripped(base, full, age, (AGE,))
            for value, info in result["both_signed_intact_cohorts"].items():
                alive = exact_ids(cut, axes, value)
                original = {int(u, 16) for u in info["supporting_originals"]["ids"]}
                restoration[value] = {"raw_omission": identity_summary(alive), "intersection_with_intact_support": identity_summary(set(alive) & original)}
            cases.append({"independent": result, "restored_original_cohorts": restoration})
    return {"seal": SEAL, "group": 2, "first_unpaid_bare_null": {"actual_event": recorded, "bare": fail, "null": null_fail, "payer_donors": witnesses},
            "complete_and_bypass_cases": cases}


if __name__ == "__main__":
    r = audit()
    print(save("group_2_near_cases.json", r))
    for c in r["complete_and_bypass_cases"]:
        p = c["independent"]
        print(p["birth"], p["axes"], p["raw_primary"], [(x, v["raw_omission"]["count"], v["intersection_with_intact_support"]["count"])
                                                       for x, v in c["restored_original_cohorts"].items()])
