"""Locate the two ancestral R closures at the fixed group-2 birth 80."""

from further_audit import path
from further_inputs import compare_suffix_ledger, read_at, save
from further_reading import Project, R, R_EXCLUDED, held, known_parent, literal_state, require, stripped
from relations370 import alphabet


SEAL = "1bf063ebf602413cba3251bb4f72175bc6d577b6"


def audit():
    parent = known_parent()
    body = read_at(SEAL, path("physical", 2))
    _, suffix, payers, _ = compare_suffix_ledger(2, body, parent)
    births = parent["prefix"] + suffix
    ages = (79, 80)
    offered = births[79]
    require(offered == (16, 25, 33), "The directed explanation concerns a different actual growth stage")
    rows = {}
    for label, (missing, lower) in {"omit_M_and_K": ((22, 30), None), "omit_J": ((16,), None),
                                   "omit_D": ((), parent["lower_index"]), "omit_51": ((51,), None)}.items():
        sliced = {}
        for age in ages:
            stage = stripped(parent["base"], births, age, missing, lower)
            panels = {}
            with Project(stage) as query:
                for v in R_EXCLUDED:
                    current = query.obtain(R, v)
                    joint = {w: state for w in alphabet(3) if (state := query.obtain(offered, w, held(R, v))) is not None}
                    require((current is not None) == bool(joint), "The signed R projection disagrees with the exact local receiving table")
                    panels[v] = {"possible": bool(joint), "allowed_words_on_birth_80": list(joint),
                                 "full_states": {w: literal_state(u, stage, R, v) for w, u in joint.items()}}
            gone = age == 80 and label in ("omit_M_and_K", "omit_J")
            require(all(p["possible"] == (not gone) for p in panels.values()), "The actual signed closure does not occur at 80 as recorded")
            if age == 79 and label in ("omit_M_and_K", "omit_J"):
                require(all(set(p["allowed_words_on_birth_80"]) <= {"000", "111"} for p in panels.values()),
                        "A formerly present R sign can satisfy the received birth-80 law")
            sliced[str(age)] = panels
        rows[label] = sliced
    return {"seal": SEAL, "group": 2, "measured_R": R, "forbidden_R_words": R_EXCLUDED,
            "actual_birth_80": offered, "drawn_pair": payers[80 - 52], "cut_and_prefix_states": rows,
            "first_necessary_ancestral_closure": "Both signs exist at 79 and disappear at 80 in each relevant append-only cut.",
            "scope": "Historical signed observations around birth 80 with no altered later growth."}


if __name__ == "__main__":
    r = audit()
    print(save("ancestral_timing.json", r))
    for label, group in r["cut_and_prefix_states"].items():
        print(label, {k: {v: s["allowed_words_on_birth_80"] for v, s in p.items()} for k, p in group.items()})
