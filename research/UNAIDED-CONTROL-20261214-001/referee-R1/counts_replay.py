"""Replay the complete roster of reported positives with the referee incidence engine."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from time import perf_counter

import replay_tapes
from counts import HERE, INPUT_DIGESTS, read_json


def positive_roster():
    roster = defaultdict(set)
    for draw in ("first", "pairs"):
        for first, stop in ((1, 51), (51, 101)):
            records = read_json(f"keeper_{draw}_{first}_{stop}_1600_L3_W40.json")
            for row in records:
                if row["k"] >= 2:
                    roster[draw, row["seed"], row["t"]].add(tuple(row["pair"]))
    assert len(roster) == 14 and sum(map(len, roster.values())) == 19
    return roster


def omit_common_births(ordered_pairs, shared, loss):
    """Replay the common omissions alone under the same exact birth legality checks."""
    tape = [replay_tapes.SEED]
    menu = replay_tapes.read_menus(tape)
    before = None
    for birth, inputs in enumerate(ordered_pairs, 1):
        if birth == len(ordered_pairs):
            before = menu
        if birth in shared:
            continue
        if not replay_tapes.meets(menu, inputs):
            return {"legal": False, "first_illegal_birth": birth, "inputs": inputs}
        tape.append(tuple(inputs) + replay_tapes.fresh(birth))
        menu = replay_tapes.read_menus(tape)
    return {"legal": True, **replay_tapes.outcome(before, menu, loss)}


def summarize_birth(draw, seed, birth, expected_positives):
    result = replay_tapes.run_event(draw, seed, birth)
    returns_by_pair = defaultdict(list)
    for test in result["keepers"]:
        if test["keeper"]:
            assert test["full"] == {
                "before_present": True, "before_meets": True,
                "after_present": True, "after_meets": False,
            }
            returns_by_pair[tuple(test["loss"])].append(test)
    positives = {pair: keepers for pair, keepers in returns_by_pair.items() if len(keepers) >= 2}
    assert positives.keys() == expected_positives
    tested_candidates = {test["closure_birth"] for test in result["keepers"]}

    pairs = []
    for pair, true_keepers in sorted(positives.items()):
        first, second = true_keepers
        first_dropped = set(first["omitted_births"])
        second_dropped = set(second["omitted_births"])
        direct = set(first["inside_births"]) & set(second["inside_births"])
        shared = first_dropped & second_dropped
        assert not direct
        interventions = []
        for keeper in true_keepers:
            withheld = keeper["withheld"]
            assert all(withheld.values())
            focal_in_bundle = birth in keeper["omitted_births"]
            interventions.append({
                "closure": keeper["closure_birth"],
                "narrowed_at": keeper["narrowed_at"],
                "inside_births": keeper["inside_births"],
                "omitted_births": keeper["omitted_births"],
                "focal_birth_retained": not focal_in_bundle,
                "pair_before_and_after": withheld,
            })

        pairs.append({
            "loss": pair,
            "original_pair_before_and_after": first["full"],
            "focal_birth_retained_by_keeper_count": sum(
                intervention["focal_birth_retained"] for intervention in interventions
            ),
            "shared_omitted_births": sorted(shared),
            "omit_only_shared_births": omit_common_births(result["ordered_pairs"], shared, pair),
            "interventions": interventions,
        })

    return {
        "draw": draw,
        "seed": seed,
        "birth": birth,
        "focal_inputs": result["ordered_pairs"][-1],
        "prefix_losses_matched_in_order": result["prefix_losses_matched_in_order"],
        "dividing_births_in_prefix": len(result["dividing_births"]),
        "dividing_births_without_records": sum(not row["losses"] for row in result["dividing_births"]),
        "recorded_candidates_retested": sorted(tested_candidates),
        "sampled_loss_pairs_retested": result["losses"],
        "positive_pairs": pairs,
        "elapsed_seconds": result["elapsed_seconds"],
    }


def summary(results):
    output = {}
    for draw in ("first", "pairs"):
        group = [result for result in results if result["draw"] == draw]
        pairs = [pair for result in group for pair in result["positive_pairs"]]
        retained = Counter(pair["focal_birth_retained_by_keeper_count"] for pair in pairs)
        by_sharing = Counter(len(pair["shared_omitted_births"]) for pair in pairs)
        joint = Counter(
            (pair["focal_birth_retained_by_keeper_count"], len(pair["shared_omitted_births"]))
            for pair in pairs
        )
        shared_only = Counter(
            (
                pair["focal_birth_retained_by_keeper_count"],
                "illegal"
                if not pair["omit_only_shared_births"]["legal"]
                else "restores" if pair["omit_only_shared_births"]["after_meets"] else "no restoration",
            )
            for pair in pairs
        )
        output[draw] = {
            "positive_pairs": len(pairs),
            "positive_births": len(group),
            "history_seeds": sorted({result["seed"] for result in group}),
            "positive_pairs_by_number_of_withholdings_retaining_focal_birth": dict(sorted(retained.items())),
            "positive_pairs_by_number_of_omitted_births_shared_between_withholdings": dict(sorted(by_sharing.items())),
            "joint_retained_and_shared": {f"{kept}/{shared}": count for (kept, shared), count in sorted(joint.items())},
            "shared_only_by_retained_count_and_result": {
                f"{kept}/{verdict}": count for (kept, verdict), count in sorted(shared_only.items())
            },
        }
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    started = perf_counter()

    roster = positive_roster()
    events = sorted(roster)
    if args.pilot:
        events = [max(events, key=lambda event: event[2])]
    results = []
    for key in events:
        row = summarize_birth(*key, roster[key])
        results.append(row)
        print(*key, row["elapsed_seconds"], flush=True)
    output = {
        "method": "Seeded replay using independent incidence. Tests all saved candidates and sampled losses at the recorded positive births.",
        "pilot": args.pilot,
        "summary": summary(results),
        "events": results,
        "input_sha256": INPUT_DIGESTS,
        "referee_source_sha256": {
            source.name: sha256(source.read_bytes()).hexdigest()
            for source in (HERE / "replay_tapes.py", replay_tapes.INCIDENCE_SOURCE, replay_tapes.ORDER_SOURCE)
        },
        "elapsed_seconds": perf_counter() - started,
    }
    output_name = "counts_replay_pilot.json" if args.pilot else "counts_replay.json"
    (HERE / output_name).write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps(output["summary"], sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
