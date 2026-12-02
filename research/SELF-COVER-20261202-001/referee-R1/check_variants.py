"""Replay the cover controls and compare with the saved record."""

import argparse
from collections import Counter, defaultdict
from itertools import combinations
import json
from pathlib import Path
import random
from time import perf_counter

from pysat.solvers import Solver

from cover_rule import (
    PATTERNS,
    Stage,
    named_laws,
    ordered_cover,
    power,
    read_blocks,
    registered_faithful,
    schedule_births,
)


FOUNDER = (0, 1, 2)
OUT = Path(__file__).resolve().parent.parent / "out"


class SharedPairError(ValueError):
    pass


def gate(laws, groups):
    """Exact registered verdict for not-all-equal on three groups.

    Two opposite constant groups realize every pair word, every word on
    triples using fewer than three groups, and every mixed word elsewhere.
    To realize 000 on a triple with an unheld pair, use 1 in those two groups
    except at that pair, and 0 in the third group. Complement gives 111.
    Only absent triples with all three pairs held need a SAT query for 000.
    """
    opposite = defaultdict(set)
    third = defaultdict(set)
    by_group = set()
    clauses = []
    for law in laws:
        a, b, c = sorted(law, key=groups.__getitem__)
        assert [groups[x] for x in (a, b, c)] == [0, 1, 2]
        by_group.add((a, b, c))
        opposite[a].add(b)
        third[a].add(c)
        third[b].add(c)
        clauses.append([x + 1 for x in law])
        clauses.append([-x - 1 for x in law])
    candidates = sorted(
        (a, b, c)
        for a, partners in opposite.items()
        for b in partners
        for c in third[a] & third[b]
        if (a, b, c) not in by_group
    )
    if not candidates:
        return [], 0
    with Solver(bootstrap_with=clauses) as solver:
        implied = [
            sorted(t) for t in candidates
            if not solver.solve(assumptions=[-x - 1 for x in t])
        ]
    return implied, len(candidates)


def checked_gate(laws, groups, calibrate=False):
    implied, candidates = gate(laws, groups)
    if calibrate:
        assert registered_faithful(laws) == (not implied), laws
    return implied, candidates


def shared_pairs(law, multiplicity):
    return [pair for pair in combinations(law, 2) if multiplicity[pair] > 1]


def roles(law, stage, variant, multiplicity, tally, read_founder):
    if "shared" in variant:
        shared = shared_pairs(law, multiplicity)
        if law == FOUNDER and (not read_founder or len(stage.laws) == 1):
            tally["founder_initial_roles" if len(stage.laws) == 1 else "founder_reused_roles"] += 1
            return FOUNDER
        tally["shared_pairs_per_read_" + str(len(shared))] += 1
        if len(shared) != 1:
            raise SharedPairError(law, len(shared))
        pair = shared[0]
        return (*pair, next(x for x in law if x not in pair))
    return tuple(sorted(law, key=stage.groups.__getitem__))


def proposals(stage, places, cover, generation, variant, rng):
    cover = list(cover)
    if "order" in variant:
        rng.shuffle(cover)
    for law in cover:
        digits = [slot % 3 for slot in law]
        yield tuple(sorted(
            stage.member(x, d, generation, reuse="nodepth" in variant)
            for x, d in zip(places, digits)
        ))


def gate_count(row, number, candidates, extra):
    row["gate_checks"] += 1
    row["candidate_triples_checked"] += candidates
    row["prefixes_with_candidates"] += bool(candidates)
    if extra:
        row["refusals"] += 1
        if "first_refusal" not in row:
            row["first_refusal"] = number
            row["first_implied_triples"] = extra


def grow(recipe, variant, rounds, seed, *, read_founder=False, calibrate=False, stop_after=None):
    pattern = PATTERNS[recipe]
    cover = ordered_cover(pattern)
    rng = random.Random(seed)
    stage = Stage()
    rows = []
    refusal = None
    role_reads = Counter()
    for r in range(1, rounds + 1):
        start = list(stage.laws)
        multiplicity = Counter(pair for law in start for pair in combinations(law, 2))
        if "order" in variant:
            rng.shuffle(start)
        plan = []
        try:
            for law in start:
                places = roles(law, stage, variant, multiplicity, role_reads, read_founder)
                plan.extend(proposals(stage, places, cover, r, variant, rng))
        except SharedPairError as exc:
            return stage, rows, role_reads, None, {"round": r, "law": exc.args[0], "shared_pairs": exc.args[1]}

        ordered, waits, stalls = schedule_births(stage.laws, plan)
        row = {"round": r, "waits": waits, "stalls": stalls, "proposals": len(plan), "scheduled": len(ordered)}
        row.update(dict.fromkeys((
            "attempts", "accepted", "gate_checks", "candidate_triples_checked", "prefixes_with_candidates", "refusals",
            "proposed_without_held_distinction", "proposals_using_a_refused_only_distinction",
            "proposals_relying_only_on_refused_distinctions", "refusals_with_fresh_distinctions", "occurrences_of_a_held_pair",
        ), 0))
        refused_distinctions = set()
        for number, law in enumerate(ordered, 1):
            if stop_after is not None and r == rounds and number > stop_after:
                row["prefix_cut"] = stop_after
                break
            row["attempts"] += 1
            held = stage.held
            previously_refused_only = set(law) & (refused_distinctions - held)
            legal = bool(set(law) & held)
            row["proposed_without_held_distinction"] += not legal
            row["proposals_using_a_refused_only_distinction"] += bool(previously_refused_only)
            row["proposals_relying_only_on_refused_distinctions"] += bool(previously_refused_only) and not legal
            assert legal, (recipe, r, number, law)
            row["occurrences_of_a_held_pair"] += any(multiplicity[pair] for pair in combinations(law, 2))
            tentative = [*stage.laws, law]
            extra, candidates = checked_gate(tentative, stage.groups)
            gate_count(row, number, candidates, extra)
            if extra:
                row["refusals_with_fresh_distinctions"] += not held.issuperset(law)
                if calibrate and row["refusals"] == 1:
                    checked_gate(tentative, stage.groups, calibrate=True)
                    row["registered_refusal_agrees"] = True
                refused_distinctions.update(law)
                if "skip" not in variant:
                    refusal = law
                    break
                continue
            stage.register(law, r)
            multiplicity.update(combinations(law, 2))
            row["accepted"] += 1
        stage.layers[r] = list(stage.laws)
        if calibrate and (r == 2 or (r == rounds and "skip" in variant)):
            checked_gate(stage.laws, stage.groups, calibrate=True)
            row["registered_endpoint_agrees"] = True
        row["knots"] = len(stage.laws)
        row["distinctions"] = len(stage.held)
        row["refused_only_distinctions_left"] = sorted(refused_distinctions - stage.held)
        row["equals_power_by_name"] = named_laws(stage, r) == power(pattern, r)
        rows.append(row)
        if refusal is not None:
            break
    return stage, rows, role_reads, refusal, None


def run_async(depth, seed, *, shared=False, read_founder=False, stop_after=None):
    pattern = PATTERNS["P6"]
    cover = ordered_cover(pattern)
    rng = random.Random(seed)
    stage = Stage()
    depth_by_law = {FOUNDER: 0}
    multiplicity = Counter(combinations(FOUNDER, 2))
    pending = []
    reads = Counter()
    publications = Counter()
    row = dict.fromkeys(("births", "waits", "refusals", "gate_checks", "prefixes_with_candidates", "candidate_triples_checked"), 0)
    while True:
        incomplete = sorted(law for law, d in depth_by_law.items() if d < depth)
        if not incomplete and not pending:
            break
        if incomplete:
            law = rng.choice(incomplete)
            generation = depth_by_law[law] + 1
            places = roles(law, stage, {"shared"} if shared else set(), multiplicity, reads, read_founder)
            pending.extend((new, generation) for new in proposals(stage, places, cover, generation, set(), rng))
            depth_by_law[law] = generation
            publications[generation] += 1
        while pending:
            waiting = []
            for new, generation in pending:
                if new in depth_by_law:
                    continue
                if stage.held.isdisjoint(new):
                    waiting.append((new, generation))
                    row["waits"] += 1
                    continue
                if stop_after is not None and row["births"] == stop_after:
                    return {"prefix_cut": stop_after, **row}
                extra, candidates = checked_gate([*stage.laws, new], stage.groups)
                gate_count(row, row["births"] + 1, candidates, extra)
                if extra:
                    return row
                stage.register(new, generation)
                multiplicity.update(combinations(new, 2))
                depth_by_law[new] = generation
                row["births"] += 1
            if waiting == pending:
                break
            pending = waiting
        if not incomplete:
            break
    return {
        **row,
        "seed": seed,
        "knots": len(stage.laws),
        "stalls": len(pending),
        "equals_power_by_name": named_laws(stage, depth) == power(pattern, depth),
        "covers_by_count": dict(sorted(publications.items())),
        "shared_reads": dict(reads),
    }


def source(name):
    return json.loads((OUT / name).read_text())


def summarize(recipe, variant, rounds, seed, *, read_founder=False, calibrate=False, stop_after=None):
    stage, rows, role_reads, refusal, role_error = grow(
        recipe, variant, rounds, seed, read_founder=read_founder, calibrate=calibrate, stop_after=stop_after,
    )
    summary = {"rounds": rows, "shared_reads": dict(role_reads)}
    if role_error is not None:
        summary["role_read_error"] = role_error
    elif refusal is not None:
        summary["refused_proposal"] = refusal
    elif stop_after is None:
        summary["readings"] = read_blocks(stage, rounds)
    return summary, stage


def check_saved_stage(summary, stage, name, cadence):
    saved = source(name)
    assert len(saved["rounds"]) == len(summary["rounds"]), name
    for row, raw in zip(summary["rounds"], saved["rounds"]):
        is_bad = raw["first refusal"] is not None
        expected_checks = (row["attempts"] + cadence - 1) // cadence
        assert raw["prefixes read"] == expected_checks, (name, raw, row)
        assert raw["prefixes faithful"] == expected_checks - is_bad, (name, raw, row)
        assert raw["first refusal"] == row.get("first_refusal"), (name, raw, row)
        assert raw["knots"] == row["knots"] + is_bad, (name, raw, row)
        assert raw["equals R^r under the record"] == row["equals_power_by_name"], (name, raw, row)
        assert raw["births sharing a pair"] == row["occurrences_of_a_held_pair"], (name, raw, row)
        row["saved_distinct_prefix_reads"] = raw["prefixes read"]
    rejected = [summary["refused_proposal"]] if "refused_proposal" in summary else []
    assert [tuple(law) for law in saved["knots"]] == [*stage.laws, *rejected], name
    compare_readings(summary.get("readings"), saved["readings of the last round"], name, len(stage.laws))
    summary["saved_stage_comparison"] = {"file": name, "exact_scheduled_laws_including_refusal_if_any": True}


def compare_readings(ours, raw, name, knots):
    if ours is None or raw is None:
        assert ours is raw, (name, ours, raw)
        return
    for key, expected in (("strict", "strict"), ("layers", "crossings"), ("top_bound", "top bound")):
        assert ours[key] == raw[expected], (name, ours, raw)
    compare_laws_needed(ours, raw, name, knots)


def compare_laws_needed(reading, raw, name, knots):
    saved = raw["laws needed at the top"]
    if reading["top_bound"]:
        assert saved == reading["laws_needed"], (name, raw, reading)
    else:
        assert saved == knots and reading["laws_needed"] == 0, (name, raw, reading)
        reading["saved_count_of_deletions_leaving_already_free_top_free"] = saved


def check_saved_ingredient(summary, name):
    raw = source(name)["runs"][0]
    last = summary["rounds"][-1]
    first = next(([r["round"], r["first_refusal"]] for r in summary["rounds"] if "first_refusal" in r), None)
    assert raw["first refusal"] == first, (name, raw, last)
    is_bad = "refused_proposal" in summary
    assert raw["rounds completed faithful"] == len(summary["rounds"]) - is_bad, name
    assert raw["knots"] == last["knots"] + is_bad, (name, raw, last)
    assert raw["refused and skipped"] == sum(r["refusals"] for r in summary["rounds"]) - is_bad, name
    assert raw["equals R^r by name"] == last["equals_power_by_name"], name
    if not is_bad:
        assert raw["strict"] == summary["readings"]["strict"], name
        compare_laws_needed(summary["readings"], raw, name, last["knots"])
    summary["saved_summary_comparison"] = {"file": name, "counts_agree": True}
    all_trials_pass = not any(r["refusals"] for r in summary["rounds"])
    if not is_bad and not all_trials_pass:
        summary["saved_summary_comparison"]["all_read_prefixes_faithful_label_counts_endpoints"] = True


def check_async_cells():
    result = {}
    for depth, mode, cadence in ((2, "base", 1), (3, "base", 10), (3, "shared", 10)):
        tag = "_shared" if mode == "shared" else ""
        filename = f"async_P6{tag}_D{depth}_1.json"
        saved = source(filename)
        runs = []
        for raw in saved:
            row = run_async(depth, raw["seed"], shared=mode == "shared")
            for key, our_key in [("births", "births"), ("knots", "knots"), ("births that waited", "waits"), ("never legal", "stalls"),
                                 ("equals R^D under the record", "equals_power_by_name")]:
                assert raw[key] == row[our_key], (filename, raw, row)
            assert not row["refusals"] and raw["first refusal"] is None and raw["final faithful"], (filename, raw, row)
            assert row["births"] // cadence + 1 == raw["prefixes read"] == raw["faithful"], (filename, raw, row)
            row["saved_prefix_reads"] = raw["prefixes read"]
            row["saved_distinct_prefix_reads"] = raw["prefixes read"] - (row["births"] % cadence == 0)
            if mode == "shared":
                fresh = run_async(depth, raw["seed"], shared=True, read_founder=True)
                assert all(fresh[key] == row[key] for key in fresh if key != "shared_reads"), fresh
                assert fresh["shared_reads"] == {"founder_initial_roles": 1, "shared_pairs_per_read_1": 42}, fresh
                row["reading_founder_after_first_cover"] = fresh["shared_reads"]
            runs.append(row)
        result[f"{mode}_depth_{depth}"] = {"source": filename, "runs": runs}
    return result


def check_cover_cells():
    result = {}
    for recipe, variant, cadence in (
        ("F5", "base", 5), ("P6-3", "base", 5), ("P6", "nodepth", 1), ("T7", "base", 1), ("N7", "base", 1),
    ):
        row, stage = summarize(recipe, {variant}, 3, 0, calibrate=True)
        check_saved_stage(row, stage, f"selfcover_{recipe}_{variant}_0_r3.json", cadence)
        if recipe in ("F5", "P6-3"):
            row["earlier_readings"] = {depth: summarize(recipe, {variant}, depth, 0)[0]["readings"] for depth in (1, 2)}
        result[f"{recipe}_{variant}"] = row
    for recipe, variant, rounds, filename in (
        ("P6+", {"base"}, 3, "ingredients_base_P6+_r3_s0-0_c1.json"),
        ("Q4", {"base"}, 2, "ingredients_base_Q4_r2_s0-0_c1.json"),
        ("T7", {"skip"}, 3, "ingredients_base+skip_T7_r3_s0-0_c1.json"),
        ("P6", {"shared"}, 2, "ingredients_shared_P6_r2_s0-0_c1.json"),
        ("P6", {"shared"}, 3, "ingredients_shared_P6_r3_s0-0_c1.json"),
    ):
        row, _ = summarize(recipe, variant, rounds, 0, calibrate=True)
        check_saved_ingredient(row, filename)
        result[f"{recipe}_{next(iter(variant))}_{rounds}"] = row
    row, _ = summarize("P6", {"shared"}, 3, 0, read_founder=True)
    assert row["rounds"] == [{k: v for k, v in r.items() if not k.startswith("registered_")}
                             for r in result["P6_shared_3"]["rounds"]]
    assert row["readings"] == result["P6_shared_3"]["readings"]
    result["P6_shared_without_reused_founder_roles"] = row
    row, stage = summarize("F5", {"shared"}, 2, 0)
    assert row["role_read_error"]["shared_pairs"] == 0
    multiplicity = Counter(pair for law in stage.laws for pair in combinations(law, 2))
    row["first_round_laws_with_a_unique_shared_pair"] = sum(len(shared_pairs(law, multiplicity)) == 1 for law in stage.laws)
    result["F5_shared"] = row
    heading = "log2_ingredients.py_shared_order_3_1_3_1_P6.log"
    runs = [summarize("P6", {"shared", "order"}, 3, seed)[0] for seed in range(1, 4)]
    strict = sum(r["readings"]["strict"] for r in runs)
    equal = sum(r["rounds"][-1]["equals_power_by_name"] for r in runs)
    assert strict == equal == len(runs)
    log_path = OUT / heading
    if log_path.is_file():
        saved, _ = json.JSONDecoder().raw_decode(log_path.read_text())
        assert strict == saved["strict at the last round"] and equal == saved["equal to R^r by name"]
    result["P6_shared_order"] = {"saved_aggregate_log": heading if log_path.is_file() else None, "runs": runs}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true", help="time short prefixes of depth-three runs and one F5 seed")
    args = parser.parse_args()
    start = perf_counter()
    if args.pilot:
        tests = [summarize(recipe, variant, 3, 0, stop_after=16)[0]
                 for recipe, variant in (("P6+", {"base"}), ("T7", {"skip"}), ("P6", {"nodepth"}))]
        counts = {"sync_prefix_checks": [sum(r["gate_checks"] for r in t["rounds"]) for t in tests]}
        counts["async_prefix_checks"] = run_async(3, 1, shared=True, stop_after=32)["gate_checks"]
        counts["F5_base_strict"] = summarize("F5", {"base"}, 3, 0)[0]["readings"]["strict"]
    else:
        counts = {"cover_controls": check_cover_cells(), "asynchronous": check_async_cells()}
    counts["elapsed_seconds"] = round(perf_counter() - start, 3)
    print(json.dumps(counts, indent=2))


if __name__ == "__main__":
    main()
