"""Audit the recorded keeper restorations with zero additional omitted users."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from random import Random
from time import perf_counter

from counts import HERE, INPUT_DIGESTS, read_json
from narrowing_census import band, draw_pair, first_name, narrow
from replay_tapes import SEED, State, fresh, read_menus, sample_losses
from window_check import CHECKPOINT_INTERVAL, mask_members, meets, recent_minimal, replay


def read_survey():
    summary = read_json("keeper_zero_user.json")
    by_draw = {}
    for draw in ("first", "pairs"):
        histories = defaultdict(lambda: defaultdict(list))
        positives = []
        for start, end in ((1, 51), (51, 101)):
            records = read_json(f"keeper_{draw}_{start}_{end}_1600_L3_W40.json")
            for row in records:
                seed, birth = row["seed"], row["t"]
                histories[seed][birth].append(row)
                keepers = tuple(
                    item for item in row["keepers"]
                    if item["outcome"] == "keeper" and item["dropped_users"] == 0
                )
                if keepers:
                    positives.append((seed, birth, tuple(row["pair"]), keepers, row["k"]))
        counted = {
            "zero_user_keeper_tests": sum(len(keepers) for _, _, _, keepers, _ in positives),
            "losses_by_number_of_zero_user_keepers": Counter(
                str(len(keepers)) for _, _, _, keepers, _ in positives
            ),
            "histories": len({seed for seed, *_ in positives}),
            "inside_births": Counter(
                str(item["inside_births"]) for _, _, _, keepers, _ in positives for item in keepers
            ),
            "windows": Counter(
                {f"{lo}-{hi}": sum(lo < birth <= hi for _, birth, *_ in positives)
                 for lo, hi in ((0, 200), (200, 400), (400, 800), (800, 1600))}
            ) if positives else {},
        }
        assert counted == summary[draw]
        by_draw[draw] = histories, positives
    return by_draw


def reconstruct(draw, seed, archived, positives):
    rng = Random(seed)
    state = State.seed()
    tape = [SEED]
    origin_by_name = dict.fromkeys(SEED, frozenset())
    ancestors = {}
    members = {}
    inside = defaultdict(list)
    first_narrowed = {}
    checkpoints = {0: state.copy()}
    positive_births = defaultdict(list)
    for _, birth, pair, keepers, recorded_total_k in positives:
        positive_births[birth].append((pair, keepers, recorded_total_k))
    results = []

    for birth in range(1, max(positive_births) + 1):
        x, y = draw_pair(rng, state, draw, birth)
        x_ancestors, y_ancestors = origin_by_name.pop(x), origin_by_name.pop(y)
        ancestors[birth] = common = x_ancestors & y_ancestors
        paid = (1 << x) | (1 << y)
        issued = fresh(birth)
        new_names = 63 << issued[0]
        members[birth] = new_names
        for origin in x_ancestors | y_ancestors:
            members[origin] &= ~paid
        for origin in common:
            members[origin] |= new_names
            inside[origin].append(birth)
        origin_by_name.update(dict.fromkeys(issued, common | {birth}))

        before = None
        if birth in positive_births:
            before = state.copy()
        tape.append((x, y, *issued))
        move = state.step(x, y, issued)
        if birth % CHECKPOINT_INTERVAL == 0:
            checkpoints[birth] = state.copy()
        rows = archived.get(birth, [])
        if len(move.parts) == 1:
            assert not rows
            continue

        candidates = set().union(*(origin_by_name[first_name(part)] for part in move.parts))
        departing = {o for o in candidates - first_narrowed.keys() if narrow(state, members[o])}
        first_narrowed.update(dict.fromkeys(departing, birth))
        survivors = set(sorted(move.old.names)) - {x, y}
        menu = {name: part.name_mask for part in move.parts for name in part.names}
        excluded = [mask_members(members[o]) for o in departing]
        losses, _ = sample_losses(rng, list(survivors), menu, excluded)
        assert losses == [tuple(row["pair"]) for row in rows], (draw, seed, birth)

        if before is None:
            continue
        possible_keepers = recent_minimal(first_narrowed, birth, inside, ancestors)
        comparisons = {}
        singleton_replays = {}
        assert set(read_menus(tape[:-1]).values()) == {part.name_mask for part in before.parts}
        assert set(read_menus(tape).values()) == {part.name_mask for part in state.parts}
        for loss, receipts, recorded_total_k in positive_births[birth]:
            assert meets(before, *loss) and not meets(state, *loss)
            assert all(name in menu for name in loss)
            for receipt in receipts:
                origin = receipt["closure"]
                assert origin in possible_keepers and len(inside[origin]) == receipt["inside_births"]
                if origin not in comparisons:
                    comparisons[origin] = replay(tape, checkpoints, inside[origin], birth)
                    result, omitted, illegal = comparisons[origin]
                    assert illegal is None and omitted == inside[origin]
                    retained = [row for number, row in enumerate(tape) if number not in omitted]
                    assert set(read_menus(retained).values()) == {part.name_mask for part in result.parts}
                    if birth not in omitted:
                        singleton_replays[origin] = {
                            candidate: replay(tape, checkpoints, [candidate], birth)
                            for candidate in omitted
                        }
                result, omitted, illegal = comparisons[origin]
                assert meets(result, *loss)
                focal_kept = birth not in omitted
                legal_singletons = {
                    candidate: test
                    for candidate, (test, test_omitted, test_illegal) in singleton_replays.get(origin, {}).items()
                    if test_illegal is None and test_omitted == [candidate]
                }
                results.append({
                    "seed": seed, "birth": birth, "target": loss, "origin": origin,
                    "first_recorded_narrow": first_narrowed[origin],
                    "inside_and_omitted_births": omitted,
                    "focal_birth_retained": focal_kept,
                    "recorded_total_keepers": recorded_total_k,
                    "singletons_tested": list(singleton_replays.get(origin, {})),
                    "legal_singletons_without_users": list(legal_singletons),
                    "singleton_restored_with_focal_retained": [
                        candidate for candidate, test in legal_singletons.items() if meets(test, *loss)
                    ],
                })
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    started = perf_counter()
    by_draw = read_survey()
    output = {}
    for draw, (histories, positives) in by_draw.items():
        by_seed = defaultdict(list)
        for positive in positives:
            by_seed[positive[0]].append(positive)
        selected_seeds = sorted(by_seed)
        if args.pilot and positives:
            selected_seeds = [max(positives, key=lambda row: row[1])[0]]
        events = []
        for seed in selected_seeds:
            events.extend(reconstruct(draw, seed, histories[seed], by_seed[seed]))
            print(draw, seed, len(by_seed[seed]), round(perf_counter() - started, 3), flush=True)
        output[draw] = {
            "tests": len(positives),
            "seeds": len(by_seed),
            "distinct_seed_origin": len({
                (seed, item["closure"]) for seed, _, _, keepers, _ in positives for item in keepers
            }),
            "distinct_seed_origin_birth": len({
                (seed, item["closure"], birth)
                for seed, birth, _, keepers, _ in positives for item in keepers
            }),
            "distinct_seed_birth": len({(seed, birth) for seed, birth, *_ in positives}),
            "distinct_seed_birth_unordered_target": len({
                (seed, birth, *sorted(target)) for seed, birth, target, *_ in positives
            }),
            "distinct_seed_unordered_target": len({
                (seed, *sorted(target)) for seed, _, target, *_ in positives
            }),
            "distinct_origin_numbers_ignoring_seed": len({
                item["closure"] for _, _, _, keepers, _ in positives for item in keepers
            }),
            "bands": {
                hi: dict(Counter(
                    "retained" if row["focal_birth_retained"] else "omitted"
                    for row in events if band(row["birth"]) == hi
                ))
                for hi in (200, 400, 800, 1600)
            },
            "verified_events": events,
        }
    output["pilot"] = args.pilot
    output["input_sha256"] = INPUT_DIGESTS
    output["referee_source_sha256"] = {
        name: sha256((HERE / name).read_bytes()).hexdigest()
        for name in ("narrowing_census.py", "replay_tapes.py", "window_check.py")
    }
    output["elapsed_seconds"] = perf_counter() - started
    suffix = "_pilot" if args.pilot else ""
    (HERE / f"counts_zero{suffix}.json").write_text(json.dumps(output, indent=2) + "\n")


if __name__ == "__main__":
    main()
