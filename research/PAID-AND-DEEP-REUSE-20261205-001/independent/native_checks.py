"""Pass the selected physical tables to the canonical finite knot checker."""

import json

from audit_inputs import HERE, ARMS, GROUPS, read_at, require, save
from audit_phases import artifact_name
from audit_later import read_selected_source
from canonical370 import native_check
from payment_boundaries import DEEP, DONORS, ENROLLMENT, PAID
from relations370 import stages


def verify_native():
    source_checks, later_checks = [], []
    for arm in ARMS:
        for i in GROUPS:
            donor = read_at(DONORS, artifact_name("donors", arm, i))
            if donor["outcome"] != "selected":
                continue
            time = read_at(ENROLLMENT, artifact_name("enrollment", arm, i))
            if time["decision"] is None:
                continue
            roster, births = tuple(map(tuple, donor["base"])), tuple(map(tuple, time["births"]))
            s = read_selected_source(time)
            axes = s["axes"]
            measured = stages(roster + births[:-1], births[-1], axes)
            require(measured["newly_lost"] == s["forbidden"], "The exact native source reads different lost words")
            report = native_check(axes, measured["after"])
            require(report["is_knot"] and len(measured["before"]) == 16 and report["allowed_count"] == 14,
                    "A selected physical Q is not a native 16-to-14 finite knot")
            source_checks.append({"arm": arm, "group": i, "birth": s["birth"], "axes": axes,
                                  "physical_law": s["law"], "missing": measured["newly_lost"], **report})
        result = json.loads((HERE / f"later_{arm}_verified.json").read_text())
        end = PAID if arm == "paid" else DEEP
        for receipt in result["groups_replayed"]:
            i = receipt["group"]
            targets = receipt["deep_exactly_these_J_exclusive"]
            if receipt["physical_stop"]["winner"] is not None:
                chosen = receipt["physical_stop"]["winner"]["use"]
                targets = targets + [dict(chosen, signed_loss=[chosen["word"], chosen["complement"]])]
            if not targets:
                continue
            donor = read_at(DONORS, artifact_name("donors", arm, i))
            sealed = read_at(end, artifact_name("later", arm, i))
            roster, births = tuple(map(tuple, donor["base"])), tuple(map(tuple, sealed["births"]))
            for loss in targets:
                age = loss["birth"]
                axes = tuple(loss["axes"])
                measured = stages(roster + births[:age - 1], births[age - 1], axes)
                require(set(loss["signed_loss"]) <= set(measured["newly_lost"]), "The named later pair is not newly lost under the native reading")
                report = native_check(axes, measured["after"])
                require(report["is_knot"] == all(measured["after_shape"].values()), "The native and exact erased-word checks differ")
                later_checks.append({"arm": arm, "group": i, "birth": age, "physical_law": births[age - 1], "axes": axes,
                                     "missing": measured["newly_lost"], "before_count": len(measured["before"]), **report})
    return {"enrollment_revision": ENROLLMENT, "endpoint_revisions": {"paid": PAID, "deep": DEEP},
            "source_checks": source_checks, "later_checks": later_checks}


if __name__ == "__main__":
    print(save("native_checks.json", verify_native()))
