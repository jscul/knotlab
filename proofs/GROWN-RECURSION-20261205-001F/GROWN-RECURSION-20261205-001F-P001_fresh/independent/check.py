"""Independent direct projection checks on the proof's boundary examples."""

import argparse
import hashlib
import json
from itertools import combinations, product
from pathlib import Path


ALL = {f"{value:03b}" for value in range(8)}
MIXED = ALL - {"000", "111"}


def complete_states(names, knots):
    assignments = (dict(zip(names, values)) for values in product((0, 1), repeat=len(names)))
    return [state for state in assignments if all(0 < sum(state[name] for name in knot) < 3 for knot in knots)]


def words(states, axes):
    return {"".join(str(state[name]) for name in axes) for state in states}


def snapshot(names, knots):
    states = complete_states(names, knots)
    written = {frozenset(knot) for knot in knots}
    tables, missing = {}, {}
    for names_in_order in combinations(names, 3):
        triple = "".join(names_in_order)
        allowed = words(states, triple)
        required = MIXED if frozenset(triple) in written else ALL
        assert allowed <= required
        tables[triple] = sorted(allowed)
        if required - allowed:
            missing[triple] = sorted(required - allowed)
    return {"names": names, "knots": knots, "satisfying_state_count": len(states),
            "three_place_words": tables, "missing_required_words": missing}


def with_fresh(names, knots, suffix):
    h = suffix[-1]
    assert h not in names
    before, after = snapshot(names, knots), snapshot(names + h, knots + (suffix,))
    assert all(after["three_place_words"][axes] == possible for axes, possible in before["three_place_words"].items())
    return before, after


def controls():
    minimum = with_fresh("ab", (), "abh")
    assert minimum[1]["three_place_words"]["abh"] == sorted(MIXED)
    assert not minimum[1]["missing_required_words"]

    overlap_written = with_fresh("abuv", ("abu", "auv"), "abh")
    overlap_unwritten = with_fresh("abuv", ("auv",), "abh")
    for record in (overlap_written, overlap_unwritten):
        assert all(not stage["missing_required_words"] for stage in record)
        assert record[1]["three_place_words"]["auh"] == sorted(ALL)
    old_written = complete_states("abuv", ("abu", "auv"))
    old_unwritten = complete_states("abuv", ("auv",))
    b01 = [sorted({state["b"] for state in states if state["a"] == state["u"] == 0})
           for states in (old_written, old_unwritten)]
    assert b01 == [[1], [0, 1]]

    fan_knots = ("auv", "buv", "abu")
    fresh_fan = with_fresh("abuv", fan_knots, "abh")
    assert not fresh_fan[0]["missing_required_words"]
    assert fresh_fan[1]["missing_required_words"] == {"uvh": ["001", "110"]}
    enlarged = snapshot("abuvhk", fan_knots + ("abh", "uvh", "ahk"))
    assert enlarged["missing_required_words"]["uvh"] == ["001", "110"]
    restored_by_withdrawal = {}
    for remove in ("auv", "buv", "abh"):
        retained = tuple(knot for knot in fan_knots + ("abh",) if knot != remove)
        restored_by_withdrawal[remove] = sorted(words(complete_states("abuvh", retained), "uvh"))
        assert {"001", "110"} <= set(restored_by_withdrawal[remove])

    old_holder = ("uah", "ubv", "uab")
    existing_before = snapshot("abhuv", old_holder)
    existing_after = snapshot("abhuv", old_holder + ("abh",))
    assert not existing_before["missing_required_words"]
    assert existing_before["three_place_words"]["ahv"] == sorted(ALL)
    assert existing_after["missing_required_words"]["ahv"] == ["001", "110"]

    short = ("ahu", "bhu", "abu")
    collapsed_before = snapshot("abhu", short)
    collapsed_after = snapshot("abhu", short + ("abh",))
    assert not collapsed_before["missing_required_words"] and not collapsed_after["missing_required_words"]
    assert collapsed_after["satisfying_state_count"] == 6
    assert all(possible == sorted(MIXED) for possible in collapsed_after["three_place_words"].values())

    inherited_hole = with_fresh("stuvw", ("stu", "stv", "uvw"), "suh")
    assert {"001", "110"} <= set(inherited_hole[0]["missing_required_words"]["stw"])
    assert all(set(inherited_hole[0]["three_place_words"][triple]) == MIXED for triple in ("stu", "stv", "uvw"))

    repeated = sorted(words(complete_states("abch", ("aah",)), "abh"))
    assert "010" not in repeated and "101" not in repeated
    return {"two_old_names": minimum,
            "overlap_with_written_old_triple": overlap_written,
            "overlap_with_unwritten_old_triple": overlap_unwritten,
            "b_values_under_a_and_u_zero": b01,
            "held_pair_with_fresh_blocker": fresh_fan,
            "permanent_after_writing_missing_triple_and_adding_a_name": enlarged,
            "restored_by_withdrawal": restored_by_withdrawal,
            "adjoined_knot_on_existing_holder": [existing_before, existing_after],
            "holder_identified_with_blocker_member": [collapsed_before, collapsed_after],
            "inherited_hole_without_blocker_on_paying_pair": inherited_hole,
            "repeated_endpoint_mutation_words_on_abh": repeated}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="write the adjacent control receipt")
    args = parser.parse_args()
    encoded = (json.dumps(controls(), separators=(",", ":")) + "\n").encode("ascii")
    path = Path(__file__).with_name("receipt.json")
    if args.write:
        path.write_bytes(encoded)
    else:
        assert path.read_bytes() == encoded
    print(hashlib.sha256(encoded).hexdigest())


if __name__ == "__main__":
    main()
