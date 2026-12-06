"""Synthetic clocks and exact probabilities for the C estimator, with no growth calls."""

import json

import observe
from intervals import spine_control, stopped_control, weighted_interval


def symbolic_write(draw, birth, pair, third):
    law = sorted((*pair, third))
    raw = [draw, birth, list(pair), third, law, "accepted", "fixture"]
    event = {"raw_draw": draw, "birth": birth, "held_pair": list(pair), "third": third, "knot": law,
             "verdict": "accepted", "stage_sha256": "symbolic-prefix"}
    return raw, event


def symbolic_table(_, earlier, event, *, limits):
    assert len(earlier) == 3 and event["birth"] == 4
    assert limits == {"original_private_measurement": True}
    return {"status": "qualified" if event["knot"][0] == 0 else "absent"}


def clocks():
    base = [(0, 5, 15), (4, 6, 14), (1, 10, 20)]
    confirmed = symbolic_write(6, 4, (0, 27), 28)
    alternative = symbolic_write(6, 4, (1, 28), 27)
    accepted = [
        symbolic_write(1, 1, (0, 5), 27),
        symbolic_write(3, 2, (4, 6), 27),
        symbolic_write(5, 3, (1, 10), 28),
    ]
    skipped = (
        [2, 2, [0, 5], 0, [0, 0, 5], "repeat", None],
        [4, 3, [1, 10], 17, [1, 10, 17], "rejected", "fixture"],
    )
    timeline = (accepted[0], (skipped[0], None), accepted[1], (skipped[1], None), accepted[2])
    limits = {"original_private_measurement": True}
    direct = observe.native(base, {"accepted_cap": 5, "raw_cap": 6, "raw": [r for r, _ in (*timeline, confirmed)],
                                   "accepted_events": [e for _, e in (*accepted, confirmed)], "accepted_count": 4,
                                   "raw_count": 6, "terminal_clock": "raw_cap"}, symbolic_table, limits)
    assert direct["verified_mass"] == direct["possible_mass"] == [1, 1]
    assert direct["terminal_rows"][0]["target_first_verified"] == 4
    archive = []

    def append_raw(path, data, w):
        raw, event = data
        archive.append({"kind": "raw", "path": path, "raw": raw, "accepted_event": event,
                        "prior_mass": w, "mass": w, "multiplier": [1, 1]})

    for row in timeline:
        append_raw("root", row, [1, 1])
    archive.append({"kind": "stratify", "path": "root", "birth": 3, "raw_before": 5, "mass": [1, 1],
                    "children": [{"path": "inside", "fraction": [1, 3]}, {"path": "outside", "fraction": [2, 3]}]})
    for p, row, mass in (("inside", confirmed, [1, 3]), ("outside", alternative, [2, 3])):
        append_raw(p, row, mass)
        archive.append({"kind": "first_hit", "path": p, "phase": "initial", "mark": {"birth": 4}, "raw_clock": 6,
                        "mass": mass, "ready_for_next": True, "terminal_reason": None})
    archive.append({"kind": "resample", "ready_mass": [1, 1], "parent_masses": [
        {"path": "inside", "mass": [1, 3]}, {"path": "outside", "mass": [2, 3]}],
        "children": [{"parent": "inside", "child": "c1", "mass": [1, 2]}, {"parent": "outside", "child": "c2", "mass": [1, 2]}]})
    archive.extend({"kind": "stop", "path": k, "phase": "higher", "birth": 4, "raw_clock": 6,
                    "reason": "unrelated_old_scientific_stop", "mass": [1, 2]} for k in ("c1", "c2"))
    stored = observe.archived({"real_start": base, "bias": "stratified", "ledger": archive}, symbolic_table, limits, 5, 8)
    assert stored["verified_mass"] == [1, 2] and stored["possible_mass"] == [1, 1] and stored["terminal_mass"] == [1, 1]
    assert [r["target_first_verified"] for r in stored["terminal_rows"]] == [4, None]
    return {"native_last_raw_offer_hit": direct["verified_mass"], "archive_terminal_mass": stored["terminal_mass"],
            "archive_supported_interval": [stored["verified_mass"], stored["possible_mass"]],
            "archive_pre_horizon_eligible_births": stored["eligible_birth_counts"]["eligible_closing_occurrences"]}


if __name__ == "__main__":
    print(json.dumps({"synthetic_clocks": clocks(), "exact_stopped_clones": stopped_control(),
                      "spine_recovery": spine_control(), "zero_upper": weighted_interval([0] * 256, [0] * 256)},
                     indent=2, sort_keys=True))
