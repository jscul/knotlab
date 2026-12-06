"""Check the signed predecessor components and the actual-vs-licensed write at 99."""

from origin391 import ACTUAL_END, GROWN, INCUMBENT_GROUP, MARK, PARENT_SEAL, T, T_WORDS, Y, b389_path
from origin391 import git_bytes, origin, require, save
from calibrate389 import previous_level
from relations370 import Project, held, stages
from source391 import collect, omit
from source_parent import array_prefix


def fork_pair(case):
    older = case["stage"][:-1]
    archive = git_bytes(PARENT_SEAL, b389_path(INCUMBENT_GROUP, "physical")).decode("ascii")
    actual_tip = array_prefix(archive, "accepted_events", MARK - 65)[-1]
    ordinary = tuple(actual_tip["knot"])
    require(actual_tip["birth"] == MARK and ordinary == (25, 34, 58) and tuple(actual_tip["held_pair"]) == (25, 58),
            "The archive shifted the held pair or the actually proposed third at the older 99")
    raw = stages(older, ordinary, T)
    licensed = stages(older, Y, T)
    require(len(raw["before"]) == len(raw["after"]) == 16 and len(licensed["after"]) == 14 and tuple(licensed["newly_lost"]) == T_WORDS,
            "The actual older offer loses the same selected source word as the alternative")
    incident = tuple(law for law in older if 58 in law)
    require(incident == ((25, 32, 58),), "A second old incident law could obstruct the solo reversal")
    both = {}
    for value in T_WORDS:
        pre_support = collect(older, T, value)
        raw_support = collect(older + (ordinary,), T, value)
        # At this source the changing member is 58 (slot three), not slot one
        # of the forthcoming all-grown assay. Check a universal solo flip.
        with Project(older) as q:
            required_pair = tuple(v for v in incident[0] if v != 58)
            possible_equal = [w for w in ("00", "11") if q.obtain(T, value, held(required_pair, w)) is not None]
        require(len(pre_support) == 91 and len(raw_support) == 70 and not possible_equal,
                "A closed-source calibration has different actual losses or a one-bit old bypass")
        both[value] = {"before": len(pre_support), "actual_same_word_survives": len(raw_support), "raw_ordinary_table": raw,
                       "licensed_table": licensed, "retained_incident_other_pair": required_pair,
                       "any_equal_retained_pair_on_losing_sign": bool(possible_equal)}
    return {"raw_older_birth": actual_tip, "licensed_same_payer": Y, "signed_calibration": both, "recorded_before": ACTUAL_END}


def older_without_4(case):
    _, cut = omit(case, case["births"])
    base = GROWN + (4,)
    checks = {}
    for label, v in (("remove_65", 3), ("remove_99", 25)):
        signed = {}
        for t in ("0", "1"):
            opposite = "1" if t == "0" else "0"
            found = collect(cut[label][0], (*base, v), t * 3 + opposite + t)
            require(all((u >> 4) & 1 == int(opposite) and (u >> v) & 1 == int(t) for u in found),
                    "A free-4 control fails its measured complementary old assignments")
            signed[t] = {"original_counts": len(found), "examples": [hex(u) for u in sorted(found)[:2]]}
        checks[label] = signed
    require({k: [e["original_counts"] for e in v.values()] for k, v in checks.items()} ==
            {"remove_65": [36, 36], "remove_99": [123, 123]}, "The two unnamed-original bypass cohorts changed")
    return checks


if __name__ == "__main__":
    case = origin()
    result = {"closed_older_99_actual_and_licensed": fork_pair(case),
              "closed_original_4_released_bypasses": older_without_4(case),
              "archived_direct_paid_positives": previous_level(), "new_offers": 0}
    print(save("calibration_referee.json.gz", result, compressed=True))
