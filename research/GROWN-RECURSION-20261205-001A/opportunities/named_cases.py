"""Inspect the two reached outside-3 opportunities without writing an alternative."""

from hashlib import sha256
import json
from pathlib import Path

from source99 import BYPASSES, FLIP, GROWN, MARK, T, arms, archived, bypass_units, current, fixed, inputs, model, original_pins, pins


HERE = Path(__file__).resolve().parent
CASES = ((6, 112, 63), (7, 104, 60))


def describe(root, tape, age, h, tracker):
    suffix = tuple(map(tuple, tape["births"]))
    intro = next(event for event in tape["accepted_events"] if h in event["knot"])
    assert intro["third"] == h and 4 in intro["held_pair"]
    promoter, = set(intro["held_pair"]) - {4}
    prior_to_introduction = root["omit65"] + suffix[:intro["birth"] - MARK - 1]
    before = {label: roster + suffix[:age - MARK - 1] for label, roster in root.items()}
    selected = tape["accepted_events"][age - MARK - 1]
    assert selected["birth"] == age and h in selected["knot"]
    law = tuple(selected["knot"])
    after = {label: roster + (law,) for label, roster in before.items()}
    old_holder_pair = (4, h)
    assert tuple(intro["knot"]) in before["physical"] and any(set(old_holder_pair) < set(k) for k in before["physical"])
    clock, forced_mates = {}, {}
    for g in "01":
        initial = bypass_units("outside3", g)
        off = g.translate(FLIP)
        bypass_before_intro = inputs(prior_to_introduction, initial)
        matches = inputs(prior_to_introduction, initial + pins((promoter,), off))
        assert matches.keys() == bypass_before_intro.keys() and not inputs(prior_to_introduction, initial + pins((promoter,), g))
        clock[g] = {"outside3_surviving_before_h_introduction": sorted(bypass_before_intro), "both_h_introduction_partners_forced_to": off}
        for label, (which, outside) in BYPASSES.items():
            clock[g][label] = {stage: {str(h_value): sorted(inputs(at[which], bypass_units(label, g) + (pins((h,), h_value) if h_value else [])))
                                        for h_value in ("", "0", "1")} for stage, at in (("before", before), ("after", after))}
        assert not clock[g]["outside3"]["before"][off]
        reading = (46, h, 44, 58)
        wanted, sibling = g + off + g * 2, g * 4
        old = inputs(before["physical"], pins(reading, wanted))
        provisional = inputs(before["physical"], pins(reading, sibling))
        actual_after = inputs(after["physical"], pins(reading, sibling))
        assert old.keys() <= provisional.keys()
        broken = sorted(old.keys() - actual_after.keys())
        sample = None
        if broken:
            u = broken[0]
            with model(after["physical"]) as solver:
                assert current(solver, original_pins(u) + pins(reading, sibling)) is None
            sample = {"original": hex(u), "pre_target": hex(old[u]), "pre_sibling": hex(provisional[u])}
        forced_mates[g] = {"target_word": wanted, "sibling": sibling, "before": len(old), "after": len(old.keys() & actual_after.keys()),
                           "sibling_disappeared_at_actual_write": broken, "one_full_example": sample}
    return {"actual_write": selected, "h_introducing_write": intro, "named_shape": (3, 4, h), "named_payer_present": old_holder_pair,
            "before_stage_sha256": archived.canonical_hash(before["physical"]), "clock": clock, "siblings": forced_mates,
            "candidate_free_opportunity": tracker["holder_before"][str(h)]}


def run():
    blob = (HERE / "result.json").read_bytes()
    read = json.loads(blob)
    roster = arms(fixed())
    cases = []
    for group, age, h in CASES:
        ran = read["histories"][group]
        ref = ran["physical"]
        tape, verified_ref = archived.archive(ref["path"], ref["revision"])
        assert ref == verified_ref
        locator, = [tick for tick in ran["tracker"]["prefixes"] if tick["birth"] == age]
        assert locator["all_paid_before"] and locator["all_paid"] and locator["raw_source_before"]
        cases.append({"group": group, "before_birth": age, **describe(roster, tape, age, h, locator)})
    return {"tracker_sha256": sha256(blob).hexdigest(), "sealed_cases": cases, "new_draws": 0}


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, separators=(",", ":")))
