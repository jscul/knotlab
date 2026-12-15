"""A loss-only five-birth reset and an older rival with exterior work."""

from dataclasses import replace
import json
from math import comb

from reset import Decisions, State, Tape, build, opening, read_return, run, seed


def end_probe(tape, group, watch):
    p = tape.pay("end_probe_double_A", *group[:2])
    q = tape.pay("end_probe_double_B", *group[2:4])
    tape.pay("end_probe_cross", p[0], q[0])
    return {**watch, "end_probe_cross": (group[4], p[1])}


def replay(tape, cut, group, watch, other_checks=(), nominal=False):
    d, native = Decisions(), State.seed()
    initial = seed(d)
    before = []
    stage = initial
    read = {}
    for i, row in enumerate(tape.rows[:cut]):
        paying = native.part_of(row.pair[0])
        old = paying.names.difference(row.pair)
        after, pay = run(d, stage, native, (row,), watch, True)
        old_losses = comb(len(old), 2) - sum(comb(len(p.names & old), 2) for p in native.parts)
        before.append({"rank": i + 1, **pay["rows"][0], "old_losses": old_losses, **pay["watches"].get(row.tag, {})})
        stage = after
        for label, names in other_checks:
            if label == row.tag:
                read[label] = read_return(d, stage, names)
    result = read_return(d, stage, group)
    _, probe = run(d, stage, native, tape.rows[cut:], watch, True)
    if nominal:
        assert before[8]["before_after"] == (True, nominal == "rival")
    return {"prefix": before, "selected_sections_before_return": read, "returned": result, "probe": probe}


def five_birth():
    tape, ready = opening()
    w = tape.pay("W_double", *ready[:2])
    partner = ready[2]
    for i in range(3):
        partner = tape.pay(f"W_single_{i + 1}", w[i], partner)[0]
    output = tape.pay("W_triple_double", *w[3:5])
    cut = len(tape.rows)
    watch = end_probe(tape, output, {})
    actual = replay(tape, cut, output, watch)
    alt = Tape(replace(row, pair=(41, 42)) if row.tag == "W_single_1" else row for row in tape.rows)
    rival = replay(alt, cut, output, watch)
    assert all(not p["old_losses"] for p in actual["prefix"][6:])
    assert actual["returned"]["independent_even_mixed"] and 1 in rival["returned"]["parities"]
    assert actual["probe"]["watches"]["end_probe_cross"]["before_after"] == (True, False)
    assert rival["probe"]["watches"]["end_probe_cross"]["before_after"] == (True, True)
    return {"rank": cut, "returned_six": output, "actual": actual, "loss_free_rival": rival}


def exterior():
    rows, _, cut, ready, watches = build(False)
    tape = Tape(rows[:cut])
    c = tape.rows[8].issue
    tape.pay("exterior_cross", 46, c[0])
    w = tape.pay("W_double", *ready[:2])
    partner = ready[2]
    for i in range(4):
        partner = tape.pay(f"W_single_{i + 1}", w[i], partner)[0]
    output = tape.pay("W_redemption", *w[4:])
    cut = len(tape.rows)
    watch = end_probe(tape, output, {"J_loss": watches["J_loss"]})
    checks = [("redemption", ready), ("exterior_cross", ready)]
    actual = replay(tape, cut, output, watch, checks, "actual")
    alt = Tape(replace(row, pair=(45, 49)) if row.tag == "J_loss" else row for row in tape.rows)
    rival = replay(alt, cut, output, watch, checks, "rival")
    assert all(v["independent_even_mixed"] for v in actual["selected_sections_before_return"].values())
    assert all(1 in v["parities"] for v in rival["selected_sections_before_return"].values())
    assert actual["returned"]["independent_even_mixed"] and rival["returned"]["independent_even_mixed"]
    assert actual["probe"]["watches"]["end_probe_cross"]["before_after"] == rival["probe"]["watches"]["end_probe_cross"]["before_after"] == (True, False)
    return {"rank": cut, "returned_six": output, "actual": actual, "older_rival": rival}


if __name__ == "__main__":
    print(json.dumps({"five_birth_loss_only": five_birth(), "exterior_work": exterior()}, separators=(",", ":")))
