"""Verify exact chronological payment at the only eligible written source."""

from functools import cache
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
GROUP = 5
L = "GROWN-RECURSION-20261205-001L"
L_DESIGN = "7621bf97500e2ad82c60dfb820e5e24ddde73dde"
L_SCIENCE = "be77c53e887ec501e3e1d933c138d3fc07120c51"
L_ARTIFACT = f"artifacts/{L}/{L}-E001_free_marks"
sys.path.insert(0, str(ROOT / "research" / L / "independent"))

from origin402 import J_SEAL, ROLES, build_origin
from pilot394 import spellings
from relations370 import digest, read_at, require
from replay385 import equal
from replay402 import authority as old_authority, check_issued_root, one_case
from retained_originals import gate


def save(filename, data, *, zipped=False):
    layout = {"separators": (",", ":")} if zipped else {"indent": 2}
    blob = (json.dumps(data, **layout) + "\n").encode()
    raw = gzip.compress(blob, mtime=0) if zipped else blob
    (HERE / filename).write_bytes(raw)
    return {"file": filename, "sha256": sha256(raw).hexdigest()}


def schedule():
    progress = read_at(L_SCIENCE, f"{L_ARTIFACT}/progress.json")
    previous, auth = old_authority(L_DESIGN, L_SCIENCE, progress)
    spent = progress["reached"]
    require(len(previous) == 16 and progress["count_opened"] == len(spent) == 3
            and spent[-1]["status"] == "provisional_primary" and spent[-1]["source_group"] == 4
            and spent[-1]["decision"]["birth"] == 80,
            "The previous ordered trial did not stop at the distinct L success")
    equal([(r["replicate"], r["source_group"]) for r in spent], [(0, 4), (0, 5), (1, 4)], "exact previous expenditure of preregistered suffix assignments")
    held = [r for r in previous if r["source_group"] == GROUP and {"replicate": r["replicate"], "source_group": GROUP} in progress["unopened"]]
    require([r["replicate"] for r in held] == list(range(1, 8)) and len({r["seed"] for r in held}) == 7
            and not {r["seed"] for r in held}.intersection(x["seed"] for x in spent),
            "The new conditional study has changed which preassigned seeds are still unused")
    return held, progress, auth


def previously_excluded_source():
    saved = read_at(L_SCIENCE, f"{L_ARTIFACT}/sources/group-4.json.gz")
    origin = saved["origin"]
    old = origin["paid"]["omit_M"]
    event = origin["events"][11]
    require(event["birth"] == 12 and not saved["strict_history_at_R"]["all_exact"], "A different drawn R source qualifies strictly")
    def remap(indices):
        return tuple(v + sum(d for a, d in old["shifts"] if v >= a) for v in indices)
    law, raw = tuple(event["knot"]), tuple(event["held_pair"])
    known = tuple(map(tuple, old["roster"]))
    previous = known[:known.index(remap(law))]
    held = spellings(previous)
    alt = (3, 28)
    require(raw == (22, 28) and remap(raw) not in held and remap(alt) in held,
            "The other archived source can pay its actual missing pair at earlier birth 12")
    return {"source_group": 4, "actual_birth": 12, "law": law, "role": "omit_M", "unavailable_actual_payer": raw,
            "recorded_alternate_payer": alt, "alternate_donor_indices_within_paid_roster": held[remap(alt)], "paid_prefix_sha256": digest(previous)}


def require_all_exact(root):
    stage = root["stage"]
    base_count = len(root["base"])
    events = root["events"]
    checked = {}
    for role in ROLES:
        arm = root["arms"][role]
        where = {k: i for i, k in enumerate(arm.paid)}
        kept = set(root["cuts"][role])
        require(len(where) == len(arm.paid), "A paid source repeats a written law")
        sites, last = [], -1
        for offset, event in enumerate(events, base_count):
            if offset in kept:
                continue
            knot = stage[offset]
            native = arm.names(knot)
            pair = arm.names(tuple(event["held_pair"]))
            position = where[native]
            earlier = arm.paid[:position]
            before, after = gate(earlier), gate(arm.paid[:position + 1])
            donors = spellings(earlier).get(pair, [])
            require(tuple(event["knot"]) == knot and last < position and donors and before["passes"] and after["passes"],
                    f"A retained physical payer or whole-stage gate changed on {role} at {event['birth']}")
            sites.append({"real_age": event["birth"], "actual_untranslated_knot": knot, "actual_untranslated_payer": event["held_pair"],
                          "paid_payer": pair, "paid_position": position, "paid_donors": donors,
                          "paid_prefix_sha256": digest(earlier), "paid_post_sha256": digest(arm.paid[:position + 1])})
            last = position
        checked[role] = {"whole_stage_sha256": digest(arm.paid), "with_exact_payer": len(sites), "verified_prefixes": sites}
    require(sum(r["with_exact_payer"] for r in checked.values()) == 388, "A retained birth is missing from the through-R timeline")
    return checked


@cache
def source():
    eligible, progress, auth = schedule()
    root = build_origin(GROUP)
    saved = check_issued_root(root, GROUP, L_SCIENCE)
    require(root["proof"]["all_payers_before_or_at_R_exact"] and root["proof"]["fallbacks"] == []
            and root["mark"]["birth"] == 49 and root["mark"]["axes"] == [1, 11, 19, 38]
            and root["mark"]["words"] == ["0001", "1110"] and root["proof"]["actual_J_raw_draw"] == 144,
            "Source selection depends on a later outcome or has a historical payer substitution")
    checked = require_all_exact(root)
    return root, {"J_source_commit": J_SEAL, "L_closed_commit": L_SCIENCE, "source_group": GROUP,
                  "source": saved, "source_stage": digest(root["stage"]), "mark": root["mark"],
                  "exact_arms_through_R": checked, "checked_retained_payments": 388,
                  "previous_group5_rep0_seed": progress["reached"][1]["seed"], "unused_preassigned_plan": eligible,
                  "other_enrolled_source_exclusion": previously_excluded_source(), "old_authority": auth}


def pilot():
    root, proof = source()
    _, previous, auth = schedule()
    old = previous["reached"][1]
    plan = {k: old[k] for k in ("replicate", "source_group", "seed")}
    known = one_case(root, plan, 1, L_SCIENCE, auth)
    equal((known["start"], known["end"], known["winner"], known["chronological_first_failures"], known["opportunity"]["offers_at_opportunity"],
           known["opportunity"]["raw_offers"], known["opportunity"]["stages_with_opportunity"], known["opportunity"]["qualified_offers"]),
          (49, 75, None, {"already_unpaid": {"omit_M": 75}}, 84, 117, 18, 0), "the archived rep0 receiving opportunity and exact-payer stop")
    return {"reference": proof, "calibration_archived_group5_rep0_only": known, "new_draws": 0}


if __name__ == "__main__":
    began = perf_counter()
    data = pilot()
    data["seconds"] = round(perf_counter() - began, 3)
    print(save("source_and_archived_pilot404.json.gz", data, zipped=True))
    print(data["seconds"], [(k, v["with_exact_payer"]) for k, v in data["reference"]["exact_arms_through_R"].items()])
