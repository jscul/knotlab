"""Replay blind stage-64 exposure in the sealed fourth stream."""

import argparse
import hashlib
import json
import subprocess
from pathlib import Path

from pysat.solvers import Minisat22


ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
SCOPE = "FREE-READING-FROM-58-20261205-001"
STREAM = {
    "seal": "da45a66aab45f7ddc8043217a3207efe41bd1021",
    "path": f"artifacts/{SCOPE}/{SCOPE}-E001_free/streams/stream-3/physical.json",
    "sha256": "cecb3b353a187da1cfb119718e74cbcfa2642ecea65d5eead47df7acee2af5f0",
}
ORIGIN_SHA256 = "712d99bc2925968fca1e04cba39224b4024c3158a4975f31645f1df57c70f00f"
PRE_SHA256 = "f13fbfe394e91c04e2ca2c7aa8f3415e0c8833306db15ec33de1336679f00b13"
R = (3, 4, 44, 25)
SLOTS = (0, 1, 3)


def stage_digest(stage):
    payload = json.dumps(stage, separators=(",", ":")).encode("ascii")
    return hashlib.sha256(payload).hexdigest()


def sealed(record):
    raw = subprocess.check_output(
        ["git", "show", f"{record['seal']}:{record['path']}"], cwd=ROOT
    )
    assert hashlib.sha256(raw).hexdigest() == record["sha256"]
    return json.loads(raw)


def allowed_words(solver, stage, axes):
    words = []
    for word in range(16):
        bits = [(word >> shift) & 1 for shift in (3, 2, 1, 0)]
        pins = [(name + 1) if bit else -(name + 1) for name, bit in zip(axes, bits)]
        if solver.solve(assumptions=pins):
            values = {abs(lit) - 1: int(lit > 0) for lit in solver.get_model()}
            assert [values[name] for name in axes] == bits
            assert all(0 < sum(values[name] for name in knot) < 3 for knot in stage)
            words.append(word)
    assert words == [15 - word for word in reversed(words)]
    return words


def run():
    physical = sealed(STREAM)
    assert physical["group"] == 3 and physical["birth_offset"] == 58
    origin = physical["origin"]
    parent = origin["parent"]
    sources = {
        "stream": STREAM,
        "donor": {**parent["donor"], "seal": parent["seal"]},
        "formation": {**parent["formation"], "seal": parent["seal"]},
        "origin_continuation": origin["history_tape"],
    }
    base = sealed(sources["donor"])["base"]
    earlier = sealed(sources["formation"])["births"]
    continuation = sealed(sources["origin_continuation"])["births"][:34]
    assert (len(base), len(earlier), len(continuation)) == (34, 24, 34)
    stage = base + earlier
    assert stage_digest(stage) == parent["stage_sha256"]
    stage += continuation
    assert stage_digest(stage) == origin["stage_sha256"] == physical["whole_source_stage"] == ORIGIN_SHA256
    names = {name for knot in stage for name in knot}
    assert names == set(range(45))

    events = physical["new_accepted_events"][:7]
    assert [event["absolute_birth"] for event in events] == list(range(59, 66))
    holders = {}
    for event, knot in zip(events[:6], physical["births"][:6], strict=True):
        assert knot == event["knot"] and event["verdict"] == "accepted"
        stage.append(knot)
        assert stage_digest(stage) == event["stage_sha256"]
        for name in sorted(set(knot) - names):
            holders[name] = {"holder": name, "birth": event["absolute_birth"], "knot": knot}
        names.update(knot)
    assert len(stage) == 98 and stage_digest(stage) == PRE_SHA256

    # Finish every prebirth SAT query before using the observed reuse metadata.
    clauses = [
        [sign * (name + 1) for name in knot]
        for knot in stage
        for sign in (1, -1)
    ]
    panels = []
    with Minisat22(bootstrap_with=clauses) as solver:
        for holder in sorted(holders):
            for slot in SLOTS:
                axes = list(R)
                axes[slot] = holder
                words = allowed_words(solver, stage, axes)
                panels.append({
                    "holder": holder,
                    "slot": slot,
                    "axes": axes,
                    "word_mask": f"{sum(1 << word for word in words):04x}",
                    "word_count": len(words),
                })

    actual = events[6]
    assert actual["knot"] == physical["births"][6] and actual["verdict"] == "accepted"
    reused = sorted(holders.keys() & set(actual["knot"]))
    conditioned = [panel for panel in panels if panel["holder"] in reused]
    for panel in panels:
        panel["holder_in_actual_65"] = panel["holder"] in reused

    return {
        "stream_index": physical["group"],
        "sources": sources,
        "source_birth": 58,
        "prebirth": {"through_birth": 64, "knots": len(stage), "names": len(names), "sha256": PRE_SHA256},
        "reading": R,
        "replacement_slots": SLOTS,
        "eligible_holders": list(holders.values()),
        "panels": panels,
        "blind": {
            "holders": len(holders),
            "panels": len(panels),
            "full16": sum(panel["word_count"] == 16 for panel in panels),
        },
        "observed_reuse_filter": {
            "birth": actual["absolute_birth"],
            "knot": actual["knot"],
            "holders": reused,
            "panels": len(conditioned),
            "full16": sum(panel["word_count"] == 16 for panel in conditioned),
        },
        "terminal_stage_queried": 64,
        "sat_queries": 16 * len(panels),
        "satisfiable_queries": sum(panel["word_count"] for panel in panels),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="write blind.json")
    args = parser.parse_args()
    result = run()
    encoded = (json.dumps(result, indent=2) + "\n").encode("ascii")
    receipt = HERE / "blind.json"
    if args.write:
        receipt.write_bytes(encoded)
    else:
        assert receipt.read_bytes() == encoded, "blind receipt does not replay"
    print(json.dumps({
        "blind": result["blind"],
        "observed_reuse_filter": result["observed_reuse_filter"],
        "receipt_sha256": hashlib.sha256(encoded).hexdigest(),
    }))


if __name__ == "__main__":
    main()
