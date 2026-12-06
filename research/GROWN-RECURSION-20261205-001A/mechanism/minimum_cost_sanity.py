"""Count archived support and costs without generating or scoring an offer."""

import argparse
import hashlib
import json
import subprocess
from collections import Counter
from itertools import combinations
from math import comb
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FROM_58 = "FREE-READING-FROM-58-20261205-001"
AFTER_65 = "FREE-READING-AFTER-65-20261205-001"
AFTER_99 = "GROWN-RECURSION-20261205-001A"
DOUBLE = "GROWN-RECURSION-20261205-001B"
FORKS = (
    (58, FROM_58, "da45a66aab45f7ddc8043217a3207efe41bd1021", "bare_K", 11),
    (65, AFTER_65, "87dabfb2345147d5e59880035831f36cfa614038", "omit_65", 14),
    (99, AFTER_99, "47e9b9bc00743268ea4eabe4e521611ef6acf05d", "omit_99", 17),
)
DOUBLE_TAPE = "e0e9af3e20433c6290795083fc3a2ed225125fa2"
DOUBLE_READER = "89c030f5425db26785cf902729dfbfc44348ae17"


def sha(payload):
    return hashlib.sha256(payload).hexdigest()


def stamp(roster):
    return sha(json.dumps(roster, separators=(",", ":")).encode("ascii"))


def sealed(seal, path, refs):
    raw = subprocess.check_output(["git", "show", f"{seal}:{path}"], cwd=ROOT)
    refs[path] = {"seal": seal, "sha256": sha(raw)}
    return json.loads(raw)


def incidence(roster):
    """Union-size formula over held pairs, using just the current roster."""
    width = 1 + max(map(max, roster))
    written = len(roster)
    assert written == len(set(map(tuple, roster)))
    pairs = sorted({pair for knot in roster for pair in combinations(knot, 2)})
    neighbors = {name: set() for name in range(width)}
    for a, b in pairs:
        neighbors[a].add(b)
        neighbors[b].add(a)
    degrees = {name: len(found) for name, found in neighbors.items()}
    assert all(degrees.values())
    closed_thirds = sum(len(neighbors[a] & neighbors[b]) for a, b in pairs)
    all_pairs_held = closed_thirds // 3
    assert all_pairs_held * 3 == closed_thirds
    count = len(pairs)
    old_aliases = count * (width - 2) - 3 * written
    old_knots = count * (width - 2) - sum(comb(degree, 2) for degree in degrees.values()) + all_pairs_held - written

    # Add a single fresh h on an existing pair (a,b) symbolically. The pair of
    # old names on a payable reuse of h is held already, contains a, or contains b.
    after_fresh = [count + 2 * width - 3 - degrees[a] - degrees[b] for a, b in pairs]
    aliases_after_each_fresh = count + 2 * width - 5
    assert sum(after_fresh) == count * (count + 2 * width - 3) - sum(d * d for d in degrees.values())
    return {
        "width": width,
        "written_knots": written,
        "held_pairs": count,
        "all_three_pairs_held": all_pairs_held,
        "old_nonrepeat_knots": old_knots,
        "old_nonrepeat_payer_aliases": old_aliases,
        "fresh_pair_labels": count,
        "all_nonrepeat_knots_including_fresh": old_knots + count,
        "all_nonrepeat_aliases_including_fresh": old_aliases + count,
        "fresh_then_immediate_old_holder_use": {
            "distinct_second_knots_min_by_first_pair": min(after_fresh),
            "distinct_second_knots_max_by_first_pair": max(after_fresh),
            "second_aliases_per_first_pair": aliases_after_each_fresh,
            "total_ordered_two_knot_paths": sum(after_fresh),
            "total_ordered_two_alias_paths": count * aliases_after_each_fresh,
        },
    }, degrees


def fork_snapshot(birth, scope, seal, omitted, role_count, refs):
    fork = sealed(seal, f"research/{scope}/reader/fork.json", refs)
    layouts = fork["paid"]
    roster = layouts["physical"]["roster"]
    assert len(roster) == 34 + birth and stamp(roster) == fork["fork_stage_sha256"]
    assert fork["birth"] == birth and len(layouts) == role_count
    assert layouts[omitted]["roster"] == roster[:-1]
    ordered = Counter()
    keys = Counter()
    for role, layout in layouts.items():
        gate = layout.get("gate_at_fork") or fork["role_gates_and_projections"][role]["gate"]
        assert gate["passes"] and gate["ordered_stage_sha256"] == stamp(layout["roster"])
        ordered[gate["ordered_stage_sha256"]] += 1
        keys[gate["gate_key"]] += 1
    row, degrees = incidence(roster)
    return roster, degrees, {
        "birth": birth,
        "ordered_roster_sha256": stamp(roster),
        **row,
        "paid_roles": role_count,
        "unique_ordered_paid_rosters": len(ordered),
        "unique_registered_gate_keys": len(keys),
        "literal_omission_equals_physical_before_mark": {
            "role": omitted, "prior_physical_roster_sha256": stamp(roster[:-1]),
        },
    }


def first_released_choice(root, degrees, root_row, refs):
    tape_path = f"artifacts/{DOUBLE}/{DOUBLE}-E001_free/streams/stream-4/physical.json"
    tape = sealed(DOUBLE_TAPE, tape_path, refs)
    assert tape["group"] == 4 and tape["whole_source_stage"] == stamp(root)
    event = tape["accepted_events"][0]
    intro = event["knot"]
    assert event["birth"] == 59 and event["verdict"] == "accepted" and intro == tape["births"][0]
    h = root_row["width"]
    assert intro == [*event["held_pair"], h] and h == event["third"]
    before_60 = root + [intro]
    assert stamp(before_60) == event["stage_sha256"]
    source = sealed(DOUBLE_READER, f"research/{DOUBLE}/independent_menu/result.json", refs)
    assert source["science_seal"] == DOUBLE_TAPE
    stream, = (row for row in source["histories"] if row["stream"] == 4)
    menu, = (row for row in stream["menus"] if row["birth"] == 60)
    support = incidence(before_60)[0]
    assert menu["holders"] == [h] and menu["pairs"] == support["held_pairs"] and menu["width"] == support["width"]
    selected, = menu["qualified"]
    panel, = selected["panels"]
    assert len(selected["paid_donor_indices"]) == root_row["paid_roles"] == 11
    a, b = event["held_pair"]
    return {
        "stream_index": 4, "introduction_accepted": intro, "introduction_payer": event["held_pair"],
        "introduction_birth": 59, "before_birth": 60, "ordered_roster_sha256": stamp(before_60),
        **support,
        "same_holder_old_reuse_syntactic": {
            "distinct_knots": root_row["held_pairs"] + 2 * h - 3 - degrees[a] - degrees[b],
            "payer_aliases": root_row["held_pairs"] + 2 * h - 5,
        },
        "issued_menu": {**{key: len(menu[key]) for key in ("structural", "raw", "refused", "qualified")},
                        "knot": selected["knot"], "payer": selected["payer"], "third": selected["third"],
                        "paid_roles": len(selected["paid_donor_indices"]), "mass": menu["mass"],
                        "siblings_per_sign": {word: info["sibling_support_inputs"] for word, info in panel["signed"].items()}},
        "authority": "already certified static choice after one actual fresh birth",
    }


def recorded_timings(refs):
    source = sealed("7ce685742e6a3521aa512fc156dca6f5d3f2cdfe",
                    "research/ONE-READING-AFTER-46-20261205-001/source58/result.json", refs)
    results = {"observed_58_fixed_source": source["timing"]}
    for birth, scope, seal in ((65, FROM_58, "9c284ecc62146285fcd59cdba6e9a185b75b12e8"),
                               (99, AFTER_65, "37aa693842fab169300917b263a9c8ff4891fb8b")):
        receipt = sealed(seal, f"research/{scope}/next_payment/result.json", refs)
        preparation = receipt["evidence"]["local_preparation"]
        assert preparation["passes"]
        results[f"licensed_{birth}"] = {**receipt["timing"], "eligible_anchors": preparation["eligible_count"],
                                        "passing_anchor_rank": preparation["selection"]["rank"]}
    for birth, scope, seal, _, _ in FORKS:
        calibration = sealed(seal, f"research/{scope}/physical/calibration.json", refs)
        results[f"physical_{birth}_calibration"] = calibration["timing"]
    return results


def depth_bounds(root):
    """Arithmetic ceilings for three successive fresh/use levels."""
    paths, inherited_steps = 1, 0
    tree = []
    for completed, roles in enumerate((11, 14, 17)):
        width = root["width"] + completed
        held = root["held_pairs"] + 4 * completed  # At most two new held pairs per write.
        per_source = held * (held + 2 * width - 5)
        paths *= per_source
        inherited_steps += 2 * roles
        tree.append({"accepted_depth": 2 * (completed + 1), "width_of_incoming_parent": width,
                     "upper_held_pairs_of_incoming_parent": held,
                     "two_alias_steps_per_parent_ceiling": per_source,
                     "alias_path_ceiling_from_58": paths,
                     "one_surviving_path_inherited_role_birth_checks": inherited_steps})
    return tree


def run():
    refs = {}
    snapshots = [fork_snapshot(*case, refs) for case in FORKS]
    root, degrees, row = snapshots[0]
    released = first_released_choice(root, degrees, row, refs)
    timings = recorded_timings(refs)
    return {"sealed_inputs": refs, "archived_source_incidence": [archive[2] for archive in snapshots],
            "one_released_second_birth_opportunity": released,
            "arithmetical_ceilings_fresh_then_reuse_at_each_level": depth_bounds(row),
            "earlier_recorded_timings": timings}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="write minimum_cost_sanity.json")
    args = parser.parse_args()
    encoded = (json.dumps(run(), indent=2) + "\n").encode("ascii")
    receipt = Path(__file__).with_suffix(".json")
    if args.write:
        receipt.write_bytes(encoded)
    else:
        assert receipt.read_bytes() == encoded
    print(sha(encoded))


if __name__ == "__main__":
    main()
