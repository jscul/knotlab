"""Check source alignment and the amended newest mate without making a new offer."""

import json
import sys
from time import perf_counter

from root404 import ROOT, enroll, pairs, require, save
from signed404 import alignment, candidate_laws, check_ancestry, check_routes, replace, score, slot_support


def pinning(ancestry):
    """An absent old original is recovered through the recorded signs, not added as an input."""
    s = ancestry[-1]
    third = {"axes": replace(s["axes"], 2, 53), "words": s["words"], "birth": 82,
             "mapping": dict(zip(s["words"], s["words"], strict=True)), "holder": 53, "required_return": ("hypothetical_third",)}
    reference = ancestry + (third,)
    check_ancestry(reference)
    fourth = replace(third["axes"], 3, 54)
    require(not set(fourth).intersection(ancestry[0]["axes"]), "The explicit coordinate-disjoint calibration still shares an original")
    signed = {v: alignment(reference, fourth, v) for v in third["words"]}
    for v in third["words"]:
        require(signed[v]["omit_D"][1] == signed[v]["omit_J"][1] == ("1011" if v == "0011" else "0100"),
                "The coordinate-disjoint calibration failed to recover an earlier Q sign")

    independent = ((0, 1, 2), (3, 4, 5), (6, 7, 8), (9, 10, 11))
    false_route = check_routes(independent, (0, 3, 6, 9), "0011", {"separate": ()},
                               {"separate": ((1, 4, 7, 10), "0011", 0)})["separate"]
    require(not false_route["signed"] and false_route["representative"] and false_route["bypass"],
            "The cut accepted a preconditioned older sign without testing bypasses under the target alone")
    return {"older_original_coordinates_absent": True, "abstract_reading_only": fourth, "derived_older_signs": signed,
            "synthetic_wrong_sign_bypass": false_route}


def previous_dual():
    sys.path.append(str(ROOT / "research/GROWN-RECURSION-20261205-001H/independent"))
    import predicate398 as closed

    before = closed.BEFORE + (closed.OLD_MARK, closed.INTRODUCE)
    old = {"axes": closed.OLD_AXES, "words": closed.LOST, "birth": 64, "holder": 5, "required_return": ("omit_old", "neutral")}
    omitted = (len(closed.BEFORE),)
    row = score(before, closed.NEW_MARK, closed.NEW_AXES, 1, (old,), {"omit_old": omitted, "neutral": omitted},
                (64,), (), inputs=closed.INPUTS)
    require(row["literal_ok"] and row["words"] == closed.LOST, "The archived coherent dual-reversal calibration was rejected")
    for reason in row["signs"].values():
        mate = reason["fixed_original_mates"][64]
        require(mate["intact_mates"] == mate["pre_same_new_holder_mates"] == 4 and mate["post_same_new_holder_mates"] == 0,
                "Both-sign dual mates do not distinguish the rejected single-flip criterion")
    return row


if __name__ == "__main__":
    begun = perf_counter()
    root = enroll()
    stage, ancestry, cuts = root["stage"], root["ancestry"], root["cuts"]
    support = slot_support(stage, ancestry, cuts, (2, 3))
    require(all(v["remains_possible"] for v in support.values())
            and candidate_laws(stage, {}, ancestry, cuts, (2, 3), pairs(stage)) == {},
            "One original slot is already closed or has an improperly early future holder")
    result = {"new_proposals": 0, "authenticated_birth_80": root["proof"]["stage_sha256"],
              "both_retained_slot_routes_live": support, "first_menu_empty_only_because_no_eligible_holder": True,
              "orientation": pinning(ancestry), "previous_dual_reversal_control": previous_dual()}
    print(json.dumps(save("signed_calibration.json.gz", result, {"elapsed_s": perf_counter() - begun})), flush=True)
