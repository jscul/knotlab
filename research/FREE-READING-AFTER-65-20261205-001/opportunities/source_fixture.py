"""Independently reconstruct signed original cohorts at the licensed birth 65."""

from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PREVIOUS = "FREE-READING-FROM-58-20261205-001"
PREVIOUS_SEAL = "311ac657c4a46d35f66fc054f17dffd50480d119"
ARTIFACT = f"artifacts/{PREVIOUS}/{PREVIOUS}-E001_free/streams/stream-3"
FIXED_BEFORE = "f13fbfe394e91c04e2ca2c7aa8f3415e0c8833306db15ec33de1336679f00b13"
FIXED_AFTER = "8a1fc17b1cfc84d9096aaf02fc892845bffa9680f0ca6b4fa32572b659c75988"
MARK, LAW, PAYER = 65, (3, 44, 46), (3, 46)
S, R, Q = (46, 4, 44, 25), (3, 4, 44, 25), (3, 4, 18, 25)
SIGNS = ("0001", "1110")
SOURCE_SIGNS = {"0001": "1001", "1110": "0110"}
SLOTS = (1, 3)


spec = spec_from_file_location("_b389_archive_minisat", ROOT / "research/FREE-FROM-BIRTH-24-20261205-001/near58/replay.py")
archived = module_from_spec(spec)
spec.loader.exec_module(archived)
ORIGINALS, ORIGINAL_MASK, WORDS = archived.ORIGINALS, archived.ORIGINAL_MASK, archived.WORDS
model, pins, ban, erase = archived.model, archived.pins, archived.ban, archived.without


def bits(state, axes):
    return "".join(str((state >> v) & 1) for v in axes)


def original_pins(state):
    return pins(ORIGINALS, bits(state, ORIGINALS))


def current(board, units):
    if not board.solve(assumptions=units):
        return None
    return sum(1 << (i - 1) for i in board.get_model() if i > 0)


def inputs(roster, units, restrictions=()):
    result = {}
    with model(roster, restrictions) as solver:
        while (state := current(solver, units)) is not None:
            original = state & ORIGINAL_MASK
            assert original not in result
            result[original] = state
            solver.add_clause([-x for x in original_pins(original)])
    return result


def changed_only(source, destination, units, distinction):
    """Test the literal flip on every earlier model by looking for any failed receiving clause."""
    with model(source) as solver:
        for law in destination:
            if distinction not in law and law in source:
                continue
            for forbidden in ("000", "111"):
                word = "".join(str(int(v) ^ (n == distinction)) for v, n in zip(forbidden, law, strict=True))
                if current(solver, units + pins(law, word)) is not None:
                    return False
    return True


def fixed():
    past, births, _, _, _, refs = archived.read_inputs()
    tape, authority = archived.archive(f"{ARTIFACT}/physical.json", PREVIOUS_SEAL)
    paid_result, paid_ref = archived.archive(f"research/{PREVIOUS}/next_payment/result.json", PREVIOUS_SEAL)
    paid = paid_result["evidence"]
    stage = past[58]
    assert tape["whole_source_stage"] == archived.canonical_hash(stage) and tape["group"] == 3 and tape["birth_offset"] == 58
    six = tuple(map(tuple, tape["births"][:6]))
    for birth, (law, event) in enumerate(zip(six, tape["accepted_events"][:6], strict=True), 59):
        clock = event["raw_draw"]
        payer = event["held_pair"]
        supporters = [i for i, old in enumerate(stage) if set(payer) < set(old)]
        assert event["birth"] == birth and supporters and event["payer_roster_indices"] == supporters
        assert law == tuple(event["knot"]) and tape["raw"][clock - 1] == [clock, birth - 58, payer, event["third"], list(law), "accepted", event["gate_reason"]]
        stage += (law,)
        assert archived.canonical_hash(stage) == event["stage_sha256"]
    assert archived.canonical_hash(stage) == FIXED_BEFORE and archived.canonical_hash(stage + (LAW,)) == FIXED_AFTER
    actual_65 = tape["accepted_events"][6]
    assert actual_65["birth"] == 65 and actual_65["knot"] == [3, 16, 46] and actual_65["held_pair"] == list(PAYER)
    licensed = paid["hypothetical_tip"]
    assert licensed["birth"] == 65 and licensed["knot"] == list(LAW) and licensed["held_pair"] == list(PAYER) and licensed["third"] == 44
    donors = [i for i, old in enumerate(stage) if set(PAYER) < set(old)]
    assert donors == [94] == licensed["payer_roster_indices"] and stage[94] == (3, 26, 46)
    assert paid["all_eleven_older_arms_pay"] and paid["local_preparation"]["passes"] and paid["after_tip_growth"] == 0
    return {"base": past[0], "births": births[:58] + six + (LAW,), "before": stage, "stage": stage + (LAW,),
            "actual_65": actual_65, "licensed_65": licensed, "references": {**refs, "recorded_six": authority, "licensed_payment": paid_ref}}


def rosters(source):
    all_laws, base_n = source["stage"], len(source["base"])
    cuts = {"intact": (), "omit_65": (base_n + 64,), "omit_58": (base_n + 57,), "D": (13,), "J": (base_n + 19,)}
    assert all_laws[cuts["omit_58"][0]] == (6, 15, 44) and all_laws[13] == (4, 13, 21) and all_laws[cuts["J"][0]] == (14, 23, 28)
    return {name: erase(all_laws, omit) for name, omit in cuts.items()}


def source_fixture(source=None):
    source = fixed() if source is None else source
    cuts = rosters(source)
    with model(source["before"]) as pre, model(source["stage"]) as post:
        before = [word for word in WORDS if pre.solve(assumptions=pins(S, word))]
        after = [word for word in WORDS if post.solve(assumptions=pins(S, word))]
    assert before == list(WORDS) and len(after) == 14 and tuple(word for word in before if word not in after) == SIGNS
    assert all(len({w[:i] + w[i + 1:] for w in after}) == 8 for i in range(4))
    result = {}
    for sign in SIGNS:
        old_sign = SOURCE_SIGNS[sign]
        fixed_s = pins(S, sign)
        immediate = inputs(cuts["omit_65"], fixed_s)
        older = inputs(cuts["omit_58"], pins(R, old_sign) + fixed_s)
        d, j = (inputs(cuts[name], pins(Q, old_sign) + fixed_s) for name in ("D", "J"))
        groups = {"omit_65": immediate, "omit_58": older, "D": d, "J": j}
        assert [len(g) for g in groups.values()] == [137, 12, 1, 2]
        assert all(a.keys().isdisjoint(b) for a, b in combinations(groups.values(), 2))
        assert changed_only(cuts["omit_65"], cuts["intact"], fixed_s, 46)
        assert changed_only(cuts["omit_58"], cuts["intact"], pins(R, old_sign) + fixed_s, 44)
        for name, coord in (("omit_58", R), ("D", Q), ("J", Q)):
            assert inputs(cuts[name], fixed_s, ban(coord, SOURCE_SIGNS.values())) == {}
        old_optional, released_44 = 0, {}
        with model(cuts["intact"]) as actual:
            for u in immediate:
                pair = [value for value in ("00", "01", "10", "11")
                        if actual.solve(assumptions=original_pins(u) + pins((46, 44), value))]
                assert str(1 - int(sign[0])) + sign[2] in pair
                released_44[u] = pair
            assert sum(any(value[0] == sign[0] for value in values) for values in released_44.values()) == 118
            for u in older:
                pair = [value for value in ("00", "01", "10", "11")
                        if actual.solve(assumptions=original_pins(u) + pins((46, 44), value))]
                assert pair == [sign[0] + str(1 - int(sign[2]))]
                old_optional += len(pair)
            assert old_optional == 12 and all(not actual.solve(assumptions=original_pins(u)) for u in d.keys() | j.keys())
        result[sign] = {"older_word": old_sign, "counts": {name: len(data) for name, data in groups.items()},
                        "original_and_complete_states": {name: {hex(u): hex(v) for u, v in sorted(data.items())} for name, data in groups.items()},
                        "mates_46_only": {hex(u): hex(w ^ (1 << 46)) for u, w in sorted(immediate.items())},
                        "mates_44_only_fixed_46": {hex(u): hex(w ^ (1 << 44)) for u, w in sorted(older.items())},
                        "intact_46_44_by_immediate_original_releasing_44": {hex(u): pair for u, pair in sorted(released_44.items())}}
    for name, vals in result[SIGNS[0]]["original_and_complete_states"].items():
        assert {int(v, 16) ^ ORIGINAL_MASK for v in vals} == {int(v, 16) for v in result[SIGNS[1]]["original_and_complete_states"][name]}
    return {"stage_sha256": FIXED_AFTER, "before_sha256": FIXED_BEFORE, "historical_references": source["references"], "source": S,
            "licensed_65": source["licensed_65"], "superseded_recorded_65": source["actual_65"], "signed": result,
            "allowed_at_64": before, "allowed_at_65": after, "future_slots": SLOTS, "new_draws": 0}


if __name__ == "__main__":
    print(json.dumps(source_fixture(), sort_keys=True, separators=(",", ":")))
