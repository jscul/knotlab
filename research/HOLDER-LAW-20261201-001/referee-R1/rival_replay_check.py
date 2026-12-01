"""Compare first-round replays with the earlier recorded engines."""

import argparse
import json
import os
import subprocess
import sys
from collections import Counter
from itertools import combinations

from rival_check import C6, CENSUS, G5, ROOT, complete_round, decode_start, strict_search


def recorded_taking_engine():
    sys.path.insert(
        0, str(ROOT / "experiments/PARTS-MEET-AGAIN-20261124-001A"
                      / "PARTS-MEET-AGAIN-20261124-001A-E001_meet_again"),
    )
    import pm

    return pm


def rule_q_engine():
    sys.path.insert(
        0, str(ROOT / "research/ONE-PARENT-REREAD-20261123-001/thread_checks"),
    )
    import rule_q_engine

    return rule_q_engine


def taking_engine_replay(census, begin, end):
    pm = recorded_taking_engine()
    rows = []
    for treatment, ration, choice, no_offshoot in [
        ("CANCEL-WAIT", "FLOOR0", "OLDEST", False),
        ("CANCEL-WAIT", "FLOOR1", "OLDEST", False),
        ("CANCEL-OFFSHOOT", "FLOOR0", "OLDEST", False),
        ("CANCEL-OFFSHOOT", "FLOOR0", "NEWEST", False),
        ("CANCEL-WAIT", "FLOOR0", "OLDEST", True),
    ]:
        counts = Counter()
        case = {"treatment": treatment, "ration": ration, "choice": choice, "take": "MET",
                "no_offshoot": no_offshoot}
        law = pm.Law(**case)
        for index in range(begin, min(end, len(census))):
            supports = decode_start(census[index])
            replay = complete_round(supports, **case)
            stage = pm.from_stars(supports)
            recorded = pm.round_step(stage, law)
            assert replay.groups == tuple(map(tuple, recorded["groups"])), (index, replay, recorded)
            assert replay.short == tuple(recorded["short"]), (index, replay, recorded)
            assert (replay.status == "stall") == recorded["stalled"], (index, replay, recorded)
            assert len(replay.births) == len(recorded["births"]), (index, replay, recorded)
            for own, old in zip(replay.births, recorded["births"], strict=True):
                assert own.parents == tuple(old["parents"]), (index, own, old)
                assert own.loose == tuple(old["loose"]), (index, own, old)
                assert own.extra == tuple(old["rule_takes"]), (index, own, old)
                assert own.demand == old["D"], (index, own, old)
                assert own.fresh == tuple(old["fresh"]), (index, own, old)
            assert supports + tuple(b.support for b in replay.births) == tuple(map(tuple, stage.places))
            counts["rounds checked"] += 1
            counts["births checked"] += len(replay.births)
        rows.append({"rule": case, **counts})
    return rows


def frozen_q_replay(census, begin, end):
    qe = rule_q_engine()
    rows = []
    for convention, choice in [("O", "OLDEST"), ("N", "NEWEST")]:
        counts = Counter()
        for index in range(begin, min(end, len(census))):
            supports = decode_start(census[index])
            replay = complete_round(supports, take="Q", ration="ORD", choice=choice)
            recorded = qe.Q(supports, convention)
            funded = recorded.round()
            assert bool(replay.births) == funded, (index, replay, funded)
            if funded:
                row = recorded.births[-1]
                assert len(replay.births) == len(row), (index, replay, row)
                for own, old in zip(replay.births, row, strict=True):
                    assert own.parents == old["parents"], (index, own, old)
                    assert own.loose + own.extra == old["inputs"], (index, own, old)
                    assert len(own.fresh) == old["fresh"], (index, own, old)
            else:
                assert replay.status == recorded.outcome, (index, replay, recorded.outcome)
            assert supports + tuple(b.support for b in replay.births) == tuple(recorded.stars)
            counts["rounds checked"] += 1
            counts["births checked"] += len(replay.births)
        rows.append({"rule": "Q " + choice, **counts})
    return rows


def canonical_replay(census, count):
    examples = [("five-knot control", G5), ("six-knot control", C6)]
    for index, treatment in [(165, "CANCEL-WAIT"), (1119, "CANCEL-OFFSHOOT"), (2030, "CANCEL-WAIT")]:
        start = decode_start(census[index])
        replay = complete_round(start, treatment=treatment, no_offshoot=index == 2030)
        examples.append((f"round 1 from census entry {index}", start + tuple(b.support for b in replay.births)))
    rows = []
    for label, supports in examples[:count]:
        hits = strict_search(supports, len(supports))["strict triples"]
        raw = sorted({f"x{name}" for support in supports for name in support})
        raw_clauses = []
        for support in supports:
            raw_clauses.append(" ".join(f"x{name}" for name in support))
            raw_clauses.append(" ".join(f"~x{name}" for name in support))
        for hit in hits:
            reading_clauses = []
            for index, block in enumerate(hit["blocks"]):
                for a, b in combinations(block, 2):
                    reading_clauses.extend((f"~x{a} ~x{b} m{index}", f"x{a} x{b} ~m{index}"))
            results = []
            for contact in range(3):
                loops = [f"m{i}" for i in range(3) if i != contact]
                run = subprocess.run(
                    [sys.executable, "-B", "-m", "knotlab", "check", "--cnf",
                     "; ".join(raw_clauses + reading_clauses), "--loops", *loops, "--contact",
                     f"m{contact}", "--witnesses", *raw, "--json"],
                    check=True, capture_output=True, text=True, cwd=ROOT,
                    env={**os.environ, "PYTHONPATH": str(ROOT / "tools")},
                )
                result = json.loads(run.stdout)
                assert result["is_knot"] and result["allowed"] == ["001", "010", "011", "100", "101", "110"]
                results.append({"contact": result["contact"], "binding": result["binding"],
                                "loss on erasure": result["loss_on_erasure"], "coexistence": result["coexistence"]})
            rows.append({"case": label, "blocks": hit["blocks"], "canonical results": results})
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("engine", choices=["MET", "Q", "canonical"])
    parser.add_argument("--begin", type=int, default=0)
    parser.add_argument("--end", type=int, default=7075)
    args = parser.parse_args()
    census = json.loads(CENSUS.read_text())
    if args.engine == "canonical":
        results = canonical_replay(census, args.end)
    elif args.engine == "MET":
        results = taking_engine_replay(census, args.begin, args.end)
    else:
        results = frozen_q_replay(census, args.begin, args.end)
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
