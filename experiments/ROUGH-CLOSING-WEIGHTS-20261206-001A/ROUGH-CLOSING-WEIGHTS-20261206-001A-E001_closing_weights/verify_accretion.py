"""Exercise deterministic replay and complete shell readings on separate timing seeds."""

import argparse
from collections import Counter
from fractions import Fraction
from hashlib import sha256
import json
import math
from pathlib import Path
import subprocess
import sys

from job import EXE, HERE, WEIGHTS, invoke, validate


REPO = HERE.parents[2]
sys.path.insert(0, str(REPO / "research" / "ROUGH-WEAVE-20261206-001A"))
sys.path.insert(0, str(REPO / "research" / "ROUGH-WEAVE-20261206-001M"))
from accretion import Growth, audit
from balls import Roster, distances


MASK = (1 << 64) - 1


def test_seed(label):
    return int.from_bytes(sha256(f"ROUGH-CLOSING-WEIGHTS-20261206-001A|timing|{label}".encode()).digest()[:8], "big")


def word_stream(seed):
    while True:
        seed = (seed + 0x9E3779B97F4A7C15) & MASK
        word = (seed ^ (seed >> 30)) * 0xBF58476D1CE4E5B9 & MASK
        word = (word ^ (word >> 27)) * 0x94D049BB133111EB & MASK
        yield word ^ (word >> 31)


def bounded(stream, limit):
    # A full integer range above this threshold contains the same multiplicity
    # of each residue modulo limit.
    threshold = (1 << 64) % limit
    return next(word for word in stream if word >= threshold) % limit


def shell(distances_):
    assert all(d >= 0 for d in distances_)
    counts = Counter(distances_)
    return [counts[d] for d in range(max(counts) + 1)]


def replay(binary, weight, seed):
    checkpoints = (3, 8, 24, 64, 128)
    receipt = subprocess.check_output([
        str(binary), "--weight", str(Fraction(weight, 100)), "--seed", str(seed),
        "--names", str(checkpoints[-1]), "--prefix", "--replay-receipt",
    ])
    emitted = json.loads(receipt)
    metrics = [json.loads(line) for line in invoke(weight, seed, checkpoints, 2, exe=binary).splitlines()]
    recorded = dict(zip(checkpoints, metrics, strict=True))
    previous = Growth()
    stream = word_stream(seed)
    assert emitted["knots"][0] == [0, 1, 2]
    ratio = Fraction(weight, 100)
    expected_close = 0.0
    parent_routes = [0, 0, 0]
    history_hash = 0xCBF29CE484222325
    verified_roots = 0
    for rank, (row, menu) in enumerate(zip(emitted["knots"], emitted["menus"], strict=True)):
        actual = tuple(row)
        history_hash = _update_hash(history_hash, actual)
        if rank:
            fresh = ratio.denominator * len(previous.fresh)
            old = ratio.numerator * len(previous.close)
            slot = bounded(stream, fresh + old)
            expected_close += old / (fresh + old)
            if slot < fresh:
                a, b = previous.fresh.cards[slot // ratio.denominator]
                expected = (a, b, len(previous.incident))
                parent_routes.append(1 + min(parent_routes[a], parent_routes[b]))
            else:
                expected = previous.close.cards[(slot - fresh) // ratio.numerator]
            assert actual == expected
            previous.write(actual)
        assert menu == [len(previous.fresh), len(previous.close)]
        size = len(previous.incident)
        if size not in recorded:
            continue
        metric = recorded.pop(size)
        validate(metric, size)
        assert metric["knots"] == rank + 1 and metric["write_hash"] == history_hash
        assert metric["parent_route_max"] == max(parent_routes)
        assert math.isclose(metric["expected_old_sum"], expected_close, abs_tol=1e-12)
        old_audit = audit(previous.knots)
        assert old_audit.pop("offered_knots") == previous.offered_knots()
        assert old_audit["closed_degrees"] == {int(d): count for d, count in metric["closed_incident"].items()}
        graph = Roster(previous.knots)
        depth = distances(graph.graph, graph.boundary)
        assert metric["selvage_depth_shells"] == shell(depth)
        assert metric["seed_union_shells"] == shell(distances(graph.graph, [0, 1, 2]))
        assert metric["seed_union_nearest_selvage"] == min(depth[:3])
        assert all(v in graph.boundary for v in metric["root_groups"]["selvage"])
        assert all(v not in graph.boundary for v in metric["root_groups"]["closed"])
        assert all(depth[v] == max(depth) for v in metric["root_groups"]["deepest"])
        for root in metric["roots"]:
            u = root["name"]
            assert root["selvage_depth"] == depth[u]
            assert root["incident"] == graph.counts[u]
            assert root["shells"] == shell(distances(graph.graph, [u]))
            verified_roots += 1
    assert not recorded
    assert emitted["write_hash"] == history_hash and emitted["writes"] == len(previous.knots)
    return emitted["writes"], verified_roots


def _update_hash(receipt, knot):
    for name in knot:
        receipt = (receipt ^ name) * 0x100000001B3 & MASK
    return receipt


def verify_literal_fixture(binary):
    fixture = json.loads((HERE / "literal_fixture.json").read_text())
    seed = int(fixture["seed_hex"], 16)
    ratio = Fraction(fixture["weight"])
    stream = word_stream(seed)
    growth = Growth()
    assert growth.knots == [tuple(fixture["seed_knot"])]
    menus = [[len(growth.fresh), len(growth.close)]]
    for action in fixture["actions"]:
        fresh = len(growth.fresh)
        old = len(growth.close)
        assert (fresh, old) == (action["available_fresh"], action["available_old"])
        fresh_weight = ratio.denominator * fresh
        bound = fresh_weight + ratio.numerator * old
        threshold = (1 << 64) % bound
        assert (bound, threshold) == (action["bound"], action["rejection_threshold"])
        supplied = [int(w, 16) for w in action["words"]]
        assert supplied == [next(stream) for _ in supplied]
        assert all(w < threshold for w in supplied[:-1]) and supplied[-1] >= threshold
        slot = supplied[-1] % bound
        assert slot == action["chosen_slot"]
        assert (slot >= fresh_weight) == action["older_names_only"]
        if slot < fresh_weight:
            payer = growth.fresh.cards[slot // ratio.denominator]
            expected = (*payer, len(growth.incident))
        else:
            expected = growth.close.cards[(slot - fresh_weight) // ratio.numerator]
        assert expected == tuple(action["knot"])
        growth.write(expected)
        menus.append([len(growth.fresh), len(growth.close)])
    assert len(growth.incident) == fixture["first_attainment_names"]
    observed = json.loads(subprocess.check_output([
        str(binary), "--weight", f"{2 * ratio.numerator}/{2 * ratio.denominator}",
        "--seed", fixture["seed_hex"], "--names", str(fixture["first_attainment_names"]),
        "--prefix", "--replay-receipt",
    ]))
    assert observed["menus"] == menus
    assert observed["knots"] == [list(row) for row in growth.knots]
    return {"first_draw_rejected_words": len(fixture["actions"][0]["words"]) - 1,
            "validated_nonseed_writes": len(fixture["actions"])}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, default=EXE)
    args = parser.parse_args()
    reports = [replay(args.binary.resolve(), weight, test_seed(label))
               for weight in WEIGHTS for label in ("literal_replay_a", "literal_replay_b")]
    print(json.dumps({
        "status": "timing-only implementation validation",
        "tapes": len(reports),
        "chronological_writes_and_menus_checked": sum(writes for writes, _ in reports),
        "exact_root_shells_checked": sum(roots for _, roots in reports),
        "name_checkpoints_per_tape": 5,
        "literal_fixture": verify_literal_fixture(args.binary.resolve()),
    }))


if __name__ == "__main__":
    main()
