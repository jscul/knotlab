"""Reconstruct the recorded first-name rosters and audit the small keeper tests."""

import argparse
from collections import defaultdict
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from random import Random
from resource import RUSAGE_SELF, getrusage
import sys
from time import perf_counter

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parents[1] / "UNAIDED-CONTROL-20261214-001" / "referee-R1"
sys.path.insert(0, str(PREVIOUS))

from counts_zero import read_survey
from narrowing_census import draw_pair, first_name, narrow
from replay_tapes import SEED, fresh, read_menus, sample_losses
from window_check import CHECKPOINT_INTERVAL, State, mask_members, meets, recent_minimal
from law import IllegalMove


def identity(seed, birth, pair, closure):
    return seed, birth, tuple(pair), closure


def census(positives):
    summary = {}
    for size in (2, 4, 9, 26):
        rows = [(seed, birth, tuple(sorted(pair)), item["closure"])
                for seed, birth, pair, keepers, _ in positives for item in keepers
                if item["inside_births"] == size]
        summary[size] = {
            "keeper_tests": len(rows),
            "distinct_seed_closure": len({(seed, closure) for seed, _, _, closure in rows}),
            "distinct_seed_birth": len({(seed, birth) for seed, birth, _, _ in rows}),
            "distinct_loss": len({(seed, birth, pair) for seed, birth, pair, _ in rows}),
            "distinct_seed_unordered_pair": len({(seed, pair) for seed, _, pair, _ in rows}),
            "distinct_seeds": len({seed for seed, *_ in rows}),
            "seed_closures": sorted({(seed, closure) for seed, _, _, closure in rows}),
        }
    return summary


def regrow(seed, stop, archived):
    """Regenerate the old detector and its RNG calls, including rejected losses."""
    rng = Random(seed)
    state = State.seed()
    tape = [SEED]
    origins = dict.fromkeys(SEED, frozenset())
    ancestry = {}
    members = {}
    inside = defaultdict(list)
    narrowed_at = {}
    checkpoints = {0: state.copy()}
    archived_losses_checked = 0

    for birth in range(1, stop + 1):
        x, y = draw_pair(rng, state, "first", birth)
        common = origins[x] & origins[y]
        ancestry[birth] = common
        issued = fresh(birth)
        members[birth] = 63 << issued[0]
        for name in (x, y):
            for origin in origins.pop(name):
                members[origin] &= ~(1 << name)
        for origin in common:
            members[origin] |= members[birth]
            inside[origin].append(birth)
        origins.update(dict.fromkeys(issued, common | {birth}))

        tape.append((x, y, *issued))
        move = state.step(x, y, issued)
        if birth % CHECKPOINT_INTERVAL == 0:
            checkpoints[birth] = state.copy()
        records = archived.get(birth, [])
        if len(move.parts) == 1:
            assert not records, (seed, birth)
            continue
        touched = set().union(*(origins[first_name(part)] for part in move.parts))
        departing = {origin for origin in touched - narrowed_at.keys() if narrow(state, members[origin])}
        narrowed_at.update(dict.fromkeys(departing, birth))
        survivors = set(sorted(move.old.names)) - {x, y}
        menu = {name: part.name_mask for part in move.parts for name in part.names}
        exclusions = [mask_members(members[origin]) for origin in departing]
        losses, _ = sample_losses(rng, list(survivors), menu, exclusions)
        assert losses == [tuple(row["pair"]) for row in records], (seed, birth)
        archived_losses_checked += len(losses)

    candidates = recent_minimal(narrowed_at, stop, inside, ancestry)
    return tape, checkpoints, inside, candidates, archived_losses_checked


def exact_replay(tape, checkpoints, omit):
    """Withhold exactly these births. Report the first illegal retained payment."""
    stop = len(tape) - 1
    first_changed = min(omit, default=stop)
    checkpoint = (first_changed - 1) // CHECKPOINT_INTERVAL * CHECKPOINT_INTERVAL
    state = checkpoints[checkpoint].copy()
    for birth in range(checkpoint + 1, stop + 1):
        if birth == stop:
            before = state.copy()
        if birth not in omit:
            try:
                state.step(*tape[birth][:2], tape[birth][2:])
            except IllegalMove:
                return None, None, birth
    retained = [row for number, row in enumerate(tape) if number not in omit]
    assert set(read_menus(retained).values()) == {part.name_mask for part in state.parts}
    return before, state, None


def flags(before, after, pair):
    return {"before_present": all(before.part_of(name) is not None for name in pair),
            "after_present": all(after.part_of(name) is not None for name in pair),
            "before_meets": meets(before, *pair), "after_meets": meets(after, *pair)}


def scenarios(tape, checkpoints, inside, pairs):
    issuer = {name: birth for birth in inside for name in tape[birth][2:]}
    dependent_births = {
        birth: set(tape[birth][:2]) & issuer.keys() for birth in inside
    }
    out = []
    for size in range(len(inside) + 1):
        for drop in combinations(inside, size):
            omitted = set(drop)
            row = {"omitted": drop}
            needs_omission = [birth for birth, names in dependent_births.items()
                              if birth not in omitted and any(issuer[n] in omitted for n in names)]
            if needs_omission:
                row["unwithheld_inside_users"] = needs_omission
            else:
                before, after, first_illegal = exact_replay(tape, checkpoints, omitted)
                if first_illegal is not None:
                    row["first_illegal_birth"] = first_illegal
                else:
                    row["queries"] = [{"pair": pair, **flags(before, after, pair)} for pair in pairs]
            out.append(row)
    return out


def event(seed, birth, closure, rows, archived, reported):
    started = perf_counter()
    tape, checkpoints, inside, candidates, loss_draws = regrow(seed, birth, archived)
    assert closure in candidates
    subset = tuple(inside[closure])
    assert all(item["inside_births"] == len(subset) for _, item in rows)
    pairs = [pair for pair, _ in rows]
    tests = scenarios(tape, checkpoints, subset, pairs)
    results = []
    for index, pair in enumerate(pairs):
        before = tests[0]["queries"][index]
        after_full = tests[-1]["queries"][index]
        assert before == {"pair": pair, "before_present": True, "after_present": True,
                          "before_meets": True, "after_meets": False}
        assert after_full["after_present"] and after_full["after_meets"]
        singletons = [test["omitted"][0] for test in tests if len(test["omitted"]) == 1
                      and "queries" in test and test["queries"][index]["after_meets"]]
        ref = reported[identity(seed, birth, pair, closure)]
        claimed = sorted(one[0] + 1 for one in ref["least"]["sets"] if len(one) == 1)
        assert singletons == claimed and birth in singletons
        results.append({"pair": pair, "restoring_singletons": singletons,
                        "restoring_singletons_with_loss_birth_retained": [
                            single for single in singletons if single != birth
                        ]})
    return {"seed": seed, "birth": birth, "closure": closure, "inside": subset,
            "queries": results, "all_subsets": tests, "archived_loss_draws_checked": loss_draws,
            "ordered_pairs": [row[:2] for row in tape[1:]], "seconds": perf_counter() - started}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    started = perf_counter()
    histories, positives = read_survey()["first"]
    source = HERE.parent / "results" / "minimal_sets.json"
    raw = source.read_bytes()
    reported = {identity(row["seed"], row["t"], row["pair"], row["closure"]): row
                for row in json.loads(raw)}
    roster = [identity(seed, birth, pair, item["closure"])
              for seed, birth, pair, keepers, total in positives for item in keepers
              if total == 1]
    assert len(roster) == len(reported) == 24 and set(roster) == set(reported)
    grouped = defaultdict(list)
    for seed, birth, pair, keepers, _ in positives:
        for item in keepers:
            if item["inside_births"] in (2, 4):
                grouped[seed, birth, item["closure"]].append((pair, item))
    picked = sorted(grouped)
    if args.pilot:
        picked = [(28, 6, 1), (17, 19, 10), (44, 247, 189), (77, 1269, 362)]
    events = []
    for seed, birth, closure in picked:
        result = event(seed, birth, closure, grouped[seed, birth, closure], histories[seed], reported)
        print(seed, birth, result["queries"], round(result["seconds"], 3), flush=True)
        events.append(result)
    data = {"draw": "first", "pilot": args.pilot, "recorded_roster": census(positives),
            "minimal_sets_sha256": sha256(raw).hexdigest(), "events": events,
            "elapsed_seconds": perf_counter() - started,
            "peak_rss_kib": getrusage(RUSAGE_SELF).ru_maxrss}
    with args.output.open("x") as stream:
        json.dump(data, stream, separators=(",", ":"))
        stream.write("\n")


if __name__ == "__main__":
    main()
