"""Check every positive class by projecting the physical eight-name knots."""

import argparse
from itertools import combinations
import json
from pathlib import Path
import sys
from time import perf_counter

from count import SERIES, entrance, issue, pay

sys.path.insert(0, str(SERIES))
from literal import Decisions, fork, literal_birth, relation, seed


HERE = Path(__file__).resolve().parent
SECOND_WATCH = (6, 37)
FIXED_WATCH = (6, 19)
NAMED_DRAWS = ({35, 36}, {18, 81}, {59, 87})


def offered(diagram, stage, pair):
    return (set(pair) <= set(stage.live)
            and diagram.shares_word_after_flip(diagram.negate(stage.allowed), pair))


def play(diagram, stage, world, pair, number):
    assert offered(diagram, stage, pair), (number, pair)
    next_stage = literal_birth(diagram, stage, tuple(sorted(pair)))
    fresh = issue(number)
    assert next_stage.knots[-1].issued == fresh
    next_world, _ = pay(world, pair, fresh)
    assert set(next_stage.live) == next_world.where.keys()
    assert diagram.negate(next_stage.allowed) == relation(diagram, next_world), (number, pair)
    return next_stage, next_world


def exact_losses(diagram, before, after, pair):
    old = sorted(set(before.live) - set(pair))
    return [p for p in combinations(old, 2) if offered(diagram, before, p) and not offered(diagram, after, p)]


def game(diagram, stage, world, path, check_witness):
    first, second, third = (tuple(draw["pair"]) for draw in path["draws"])
    second_rival = tuple(path["second_rival"])
    third_rival = tuple(path["third_rival"])
    one, mid = play(diagram, stage, world, first, 13)
    actual, real = play(diagram, one, mid, second, 14)
    other, rival = play(diagram, one, mid, second_rival, 14)
    third_actual, _ = play(diagram, actual, real, third, 15)
    third_compared, _ = play(diagram, actual, real, third_rival, 15)
    third_on_other, _ = play(diagram, other, rival, third, 15)
    watch = tuple(path["bypass"]["watch"])
    assert (offered(diagram, actual, watch), offered(diagram, third_actual, watch),
            offered(diagram, other, watch), offered(diagram, third_on_other, watch)) == (True, False, True, True)
    if not check_witness:
        return None
    paths = (("second_actual", one, actual, second), ("second_rival", one, other, second_rival),
             ("third_actual", actual, third_actual, third), ("third_rival", actual, third_compared, third_rival),
             ("third_when_second_replaced", other, third_on_other, third))
    lost = {label: exact_losses(diagram, a, b, pair) for label, a, b, pair in paths}
    assert [len(lost[label]) for label, *_ in paths] == [112, 0, 116, 0, 0]
    assert SECOND_WATCH in lost["second_actual"] and offered(diagram, other, SECOND_WATCH)
    assert offered(diagram, third_compared, FIXED_WATCH)
    watched_restore = [pair for pair in lost["third_actual"]
                       if offered(diagram, other, pair) and offered(diagram, third_on_other, pair)]
    assert FIXED_WATCH in watched_restore and len(watched_restore) == 114
    return {"actual_draws": (first, second, third), "second_rival": second_rival, "third_rival": third_rival,
            "lost_meetings": lost, "fixed_second_watch": SECOND_WATCH, "fixed_watch": FIXED_WATCH,
            "fixed_watch_in_actual_and_replaced_replays": [(True, False), (True, True)],
            "restored_watch_count": len(watched_restore),
            "unavailable_watches_in_replaced_replay": sorted(set(lost["third_actual"]) - set(watched_restore))}


def check(rows, pilot):
    results = {}
    witness = None
    for row in rows:
        start = perf_counter()
        bits = row["settings"]
        if pilot and bits != "00":
            continue
        tape, world, _, _ = entrance(bits)
        diagram = Decisions()
        stage = seed(diagram)
        for pair in tape:
            assert offered(diagram, stage, pair)
            stage = literal_birth(diagram, stage, tuple(sorted(pair)))
        assert diagram.negate(stage.allowed) == relation(diagram, world)
        hits = 0
        for path in row["paths"]:
            is_witness = bits == "00" and tuple(set(d["pair"]) for d in path["draws"]) == NAMED_DRAWS
            if pilot and not is_witness:
                continue
            tested = game(fork(diagram), stage, world, path, is_witness)
            if is_witness:
                assert tested is not None
                witness = tested
            hits += 1
        assert hits == (1 if pilot else len(row["paths"]))
        results[bits] = {"paid_opening_births": len(tape), "classes_checked": hits,
                         "full_equality_checks_after_entrance": 6 * hits, "watch_checks": 4 * hits}
        print(bits, hits, f"{perf_counter() - start:.3f} s", file=sys.stderr, flush=True)
    assert witness is not None
    return {"rows": results, "witness": witness, "pilot": pilot}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    rows = json.loads((HERE / "results.json").read_text())
    assert not rows["pilot"]
    evidence = check(rows["rows"], args.pilot)
    if args.output:
        args.output.write_text(json.dumps(evidence, indent=2) + "\n")
