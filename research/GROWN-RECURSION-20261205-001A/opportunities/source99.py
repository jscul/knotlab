"""Rebuild the licensed birth 99 and its signed source and bypass cohorts."""

from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PREVIOUS = "FREE-READING-AFTER-65-20261205-001"
PREVIOUS_SEAL = "3a2e1cbab25a078bbb4dba20ecf5b9d5881c5b4e"
ARTIFACT = f"artifacts/{PREVIOUS}/{PREVIOUS}-E001_free/streams/stream-7"
BEFORE = "cb9698c31e83396e09354bee1404f6d2bc975da76a17dee3694917d6313da5fd"
AFTER = "a047cf9794b4808c2de135cb2bacb1910541d0a4a23beb90ac55f9fc40830f90"
MARK, LAW, PAYER = 99, (25, 46, 58), (25, 58)
T, S, R, Q = (46, 4, 44, 58), (46, 4, 44, 25), (3, 4, 44, 25), (3, 4, 18, 25)
GROWN = (46, 44, 58)
SIGNED = {"0": {"T": "0000", "S": "0001", "R": "1001", "Q": "1001"},
          "1": {"T": "1111", "S": "1110", "R": "0110", "Q": "0110"}}
SOURCES = {"omit99": ("T", T), "omit65": ("S", S), "omit58": ("R", R), "D": ("Q", Q), "J": ("Q", Q)}
BYPASSES = {"outside3": ("omit65", 3), "outside25": ("omit99", 25)}
MATES = {"omit99": 58, "omit65": 46, "omit58": 44}


spec = spec_from_file_location("_recursion_sealed65", ROOT / "research" / PREVIOUS / "opportunities/source_fixture.py")
old = module_from_spec(spec)
spec.loader.exec_module(old)
archived, inputs, model, pins, original_pins = old.archived, old.inputs, old.model, old.pins, old.original_pins
bits, current, ban, ORIGINAL_MASK, WORDS = old.bits, old.current, old.ban, old.ORIGINAL_MASK, old.WORDS
FLIP = str.maketrans("01", "10")


def fixed():
    start = old.fixed()
    old_birth = len(start["births"])
    tape, ref = archived.archive(f"{ARTIFACT}/physical.json", PREVIOUS_SEAL)
    receipt, receipt_ref = archived.archive(f"research/{PREVIOUS}/next_payment/result.json", PREVIOUS_SEAL)
    payment = receipt["evidence"]
    assert tape["seed"] == 202612052389007 and tape["group"] == 7 and tape["birth_offset"] == old_birth == 65
    assert tape["whole_source_stage"] == archived.canonical_hash(start["stage"])
    earlier = start["stage"]
    suffix = tuple(map(tuple, tape["births"][:MARK - 1 - old_birth]))
    for age, (law, event) in enumerate(zip(suffix, tape["accepted_events"][:len(suffix)], strict=True), old_birth + 1):
        pair = event["held_pair"]
        donors = [i for i, available in enumerate(earlier) if set(pair) < set(available)]
        clock = event["raw_draw"]
        assert event["birth"] == age and event["knot"] == list(law) and donors and donors == event["payer_roster_indices"]
        assert tape["raw"][clock - 1] == [clock, age - old_birth, pair, event["third"], list(law), "accepted", event["gate_reason"]]
        earlier += (law,)
        assert archived.canonical_hash(earlier) == event["stage_sha256"]
    actual = tape["accepted_events"][len(suffix)]
    licensed = payment["licensed_tip"]
    assert actual["birth"] == MARK and actual["knot"] == [25, 34, 58] and actual["held_pair"] == list(PAYER)
    assert licensed["birth"] == MARK and licensed["knot"] == list(LAW) and licensed["held_pair"] == list(PAYER) and licensed["third"] == 46
    donors = [i for i, prior in enumerate(earlier) if set(PAYER) < set(prior)]
    assert donors == licensed["payer_roster_indices"] and tuple(earlier[i] for i in donors) == ((25, 32, 58),)
    assert archived.canonical_hash(earlier) == BEFORE == payment["recorded_prefix_sha256"]
    assert archived.canonical_hash(earlier + (LAW,)) == AFTER == licensed["stage_sha256"]
    assert not licensed["drawn"] and payment["prior_fourteen_pay"] and payment["prior_fourteen_exact_projections"]
    assert payment["local_preparation"]["passes"] and payment["after_tip_growth"] == 0
    return {"base": start["base"], "births": start["births"] + suffix + (LAW,), "before": earlier, "stage": earlier + (LAW,),
            "license": licensed, "original_recorded_99": actual, "references": {"prior_65": start["references"], "tape": ref, "payment": receipt_ref}}


def arms(source):
    base = len(source["base"])
    cut = {"physical": (), "omit99": (base + 98,), "omit65": (base + 64,), "omit58": (base + 57,), "D": (13,), "J": (base + 19,)}
    stage = source["stage"]
    return {label: archived.without(stage, omitted) for label, omitted in cut.items()}


def sector(branch, sign):
    label, axes = SOURCES[branch]
    return pins(T, SIGNED[sign]["T"]) if label == "T" else pins(T, SIGNED[sign]["T"]) + pins(axes, SIGNED[sign][label])


def mate_units(branch, sign):
    change = MATES[branch]
    return pins(GROWN, "".join(sign.translate(FLIP) if v == change else sign for v in GROWN))


def bypass_units(label, sign):
    _, outside = BYPASSES[label]
    return pins(GROWN, sign * 3) + pins((4, outside), sign.translate(FLIP) + sign)


def source_receipt(source=None):
    source = fixed() if source is None else source
    alternatives = arms(source)
    with model(source["before"]) as a, model(source["stage"]) as b:
        before, after = [[w for w in WORDS if solver.solve(assumptions=pins(T, w))] for solver in (a, b)]
    assert len(before) == 16 and len(after) == 14 and set(before) - set(after) == {"0000", "1111"}
    result = {}
    for sign in SIGNED:
        paths = {name: inputs(alternatives[name], sector(name, sign)) for name in SOURCES}
        assert [len(group) for group in paths.values()] == [91, 104, 12, 1, 1]
        for name, (key, axes) in SOURCES.items():
            if name != "omit99":
                assert inputs(alternatives[name], pins(T, sign * 4), ban(axes, (v[key] for v in SIGNED.values()))) == {}
        assert old.changed_only(alternatives["omit99"], source["stage"], pins(T, sign * 4), 58)
        mates = {}
        with model(source["stage"]) as intact:
            for role in MATES:
                mates[role] = {u: current(intact, mate_units(role, sign) + original_pins(u)) for u in paths[role]}
                assert all(w is not None for w in mates[role].values())
        bypass = {role: inputs(alternatives[branch], bypass_units(role, sign)) for role, (branch, _) in BYPASSES.items()}
        assert [len(group) for group in bypass.values()] == [36, 123]
        assert not inputs(source["stage"], pins(GROWN + (3, 25), sign * 4 + sign.translate(FLIP)))
        assert not inputs(source["stage"], pins(GROWN + (3, 25), sign * 3 + sign.translate(FLIP) + sign))
        for role, (label, _) in BYPASSES.items():
            assert all(not inputs(state, bypass_units(role, sign)) for phase, state in alternatives.items() if phase != label)
        maps = lambda data: {hex(u): hex(w) for u, w in sorted(data.items())}
        result[sign] = {"source_words": SIGNED[sign], "restored": {name: maps(data) for name, data in paths.items()},
                        "mates_in_intact": {name: maps(data) for name, data in mates.items()},
                        "known_bypasses": {label: maps(group) for label, group in bypass.items()}}
    for kind in ("restored", "mates_in_intact", "known_bypasses"):
        for tag, group in result["0"][kind].items():
            assert {int(u, 16) ^ ORIGINAL_MASK for u in group} == {int(u, 16) for u in result["1"][kind][tag]}
    dominating = [name for name in sorted(set().union(*source["stage"]) - set(T))
                  if not inputs(source["stage"], pins(GROWN + (name,), "1111"))]
    assert dominating == [3, 25]
    return {"references": source["references"], "licensed_birth": source["license"], "superseded_recorded_99": source["original_recorded_99"],
            "ordered_stage_sha256": AFTER, "axes": T, "pre_word_table": before, "post_word_table": after,
            "outside_forced_opposite_when_existing_grown_equal": dominating, "signed": result, "new_draws": 0}


if __name__ == "__main__":
    print(json.dumps(source_receipt(), sort_keys=True, separators=(",", ":")))
