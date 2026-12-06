"""Check the newly registered predicate using only the two archived controls."""

from origin385 import MARK, OLD_GROUP, OLD_SCIENCE, archived_path, git_bytes, origin, read_at, require, save
from fixed383 import MARK as OLD_M
from paid_paths import all_arms, raw_arm
from payment381 import old
from retained_originals import Comparison
from score385 import scan
from source_parent import array_prefix, parent as archived_99


def historical_split():
    case = origin()
    old_tape = git_bytes(OLD_SCIENCE, archived_path("N", OLD_GROUP)).decode("ascii")
    horizon = 77 - OLD_M
    after_mark = MARK - OLD_M
    suffix = tuple(map(tuple, array_prefix(old_tape, "births", horizon)[after_mark:]))
    payers = tuple(tuple(x["held_pair"]) for x in array_prefix(old_tape, "accepted_events", horizon)[after_mark:])
    read = scan(case, suffix, payers, include_older=True, cap=77 - MARK)
    require(read["decision"] is None and len(read["exact_rows"]) == 5, "The known local/lower split changed under the new predicate")
    old, = (r for r in read["exact_rows"] if r["birth"] == 74 and r["axes"] == (3, 4, 29, 38))
    local, = (r for r in read["exact_rows"] if r["birth"] == 77 and r["axes"] == (3, 4, 29, 44))
    q_only, = (r for r in read["exact_rows"] if r["birth"] == 77 and r["axes"] == (44, 4, 29, 25))
    require(old["holder_scope"] == "preexisting" and local["holder_scope"] == "post_mark" and local["conditions"]["local_with_h_fixed"]
            and not local["conditions"]["both_older"] and not local["conditions"]["intact_siblings"]
            and q_only["conditions"]["both_older"] and q_only["conditions"]["intact_siblings"] and not q_only["conditions"]["local_signed"],
            "The archived b74/b77 split does not separate the registered conditions")
    return read


def archive_roots():
    earlier = archived_99()
    raw_stage = earlier["base"] + earlier["births"]
    archive = all_arms()[0]
    field_names = {"keep_M_K": "intact_ancestor", "omit_99": "bare_K", "fresh_true": "framed_true", "fresh_null": "framed_neutral"}
    roots = {"physical": Comparison(old.Arm(raw_stage, raw_stage, 0, 0, ()))}
    for label, arm in archive.items():
        physical = raw_arm(earlier["base"], earlier["births"], label)
        bits = []
        for private in range(arm.boundary, arm.boundary + arm.amount):
            sign = arm.lift_bits(0) >> private & 1
            linked = [v for v in range(58) if ((arm.lift_bits(1 << v) >> private) & 1) != sign]
            require(len(linked) == 1, "The earlier paid source does not have its fixed signed literal embedding")
            bits.append((private, linked[0], sign))
        tag = field_names.get(label, "older_omit_K" if label == "omit_K" else label)
        roots[tag] = Comparison(old.Arm(physical, arm.roster, arm.boundary, arm.amount, tuple(bits)))
    if "requested_intact" not in roots:
        roots["requested_intact"] = roots["intact_ancestor"].clone()
    return earlier | {"roots": roots, "R": (0, 1, 45, 10), "R_words": ("0111", "1000"), "retained_grown": 45,
                      "repeated": earlier["repeat"]}


def historical_positive():
    case = archive_roots()
    seal = "893320812319eeeca43a27f781730c11c1330d80"
    family = "FREE-TWO-GENERATION-20261205-001/FREE-TWO-GENERATION-20261205-001-E001_free"
    old = read_at(seal, f"artifacts/{family}/physical/group-1.json")
    suffix = tuple(map(tuple, old["births"]))
    payers = tuple(tuple(x["held_pair"]) for x in old["accepted_events"])
    compare = scan(case, suffix, payers, enforce_stop=False)
    target, = [r for r in compare["exact_rows"] if r["birth"] == 114 and r["axes"] == (60, 1, 45, 10)]
    require(target["conditions"]["joint_paid"], "The known two-generation positive no longer meets the actual same-original, same-h predicate")
    require(all(x["counts"] == {"same_h": 32} for x in target["same_original_h"].values()),
            "The archival b114 example loses some complete original inputs or keeps the wrong holder")
    return compare


if __name__ == "__main__":
    joint, split = historical_positive(), historical_split()
    print(save("calibration_referee.json.gz", {"archive_split_74_77": split,
              "archive_joint_114": joint, "no_fresh_suffix_generation": True}, compressed=True))
    print("archived witnesses under the current predicate:",
          [(r["birth"], r["axes"], [v["counts"] for v in r["same_original_h"].values()]) for r in joint["exact_rows"]
           if r["conditions"]["joint_paid"]])
