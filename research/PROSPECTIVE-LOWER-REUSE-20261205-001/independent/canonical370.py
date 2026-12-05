"""Run the native K1–K3 checker on the independent enrolled and reached strict relations."""

import json
import sys

from relations370 import HERE, read_at, require, shape, stages
from run370 import ARTIFACT, DONORS, ENROLLMENT, EARLIER_CERT

sys.path.insert(0, str(EARLIER_CERT))
from reconcile import native_check
sys.path.pop(0)


def audited():
    receipt = json.loads((HERE / "later_reconciled.json").read_text())
    later = receipt["science_seal"]
    selected, decisive = [], []
    for g in receipt["groups"]:
        group = g["group"]
        base = tuple(map(tuple, read_at(DONORS, f"{ARTIFACT}/donors/group-{group}.json")["base"]))
        source = read_at(ENROLLMENT, f"{ARTIFACT}/enrollment/group-{group}.json")["decision"]
        births = tuple(map(tuple, read_at(later, f"{ARTIFACT}/later/group-{group}.json")["births"]))
        age, axes = source["source_birth"], tuple(source["quartet"])
        result = stages(base + births[:age - 1], births[age - 1], axes)
        require(len(result["before"]) == 16 and len(result["after"]) == 14 and result["newly_lost"] == source["old_excluded"],
                "The registered exact source truth table differs")
        native = native_check(axes, result["after"])
        require(native["is_knot"], "An enrolled four-name relation fails the native criterion")
        selected.append({"group": group, "birth": age, "axes": axes, "physical": births[age - 1], "native": native})
        for case in g["paid_or_attempted_cases"]:
            age, axes = case["birth"], tuple(case["axes"])
            result = stages(base + births[:age - 1], births[age - 1], axes)
            require(set(case["signed_words"]) <= set(result["newly_lost"]), "A certified comparison is not a new signed loss on its exact four identities")
            signed_native = native_check(axes, result["after"])
            status = shape(result["after"], len(axes))
            require(signed_native["is_knot"] == all(status.values()), "The native literal quartet disagrees with independently checked proper projections")
            decisive.append({"group": group, "birth": age, "axes": axes, "physical": births[age - 1], "word_counts": [len(result["before"]), len(result["after"])],
                             "paid": case["paid"], "native": signed_native})
    return {"enrollment": ENROLLMENT, "later": later, "enrolled_sources": selected, "strict_comparisons": decisive}


if __name__ == "__main__":
    result = audited()
    (HERE / "canonical_reconciled.json").write_text(json.dumps(result, indent=2) + "\n")
    print(f"{len(result['enrolled_sources'])} exact source relations and {len(result['strict_comparisons'])} later relations")
