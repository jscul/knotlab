"""Recount the skip arms and classify their covers by the recorded names."""

import argparse
from collections import Counter, defaultdict
from functools import cache
from itertools import combinations, permutations, product
import json
from pathlib import Path
import random
from time import perf_counter

from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
ARCHIVE = HERE.parent / "out"
SKIP_CLASSES = (106, 1217, 64, 1101, 142, 11, 48, 89)
LAST_CLASSES = (106, 1217, 64)
ARMS = ("copy", "fixed", "fixed-last")
SUFFIX = {"copy": "", "fixed": "_fixed", "fixed-last": "_fixedlast"}
T7 = ((0, 3, 6), (0, 3, 8), (0, 4, 8), (1, 4, 7), (2, 4, 7), (2, 4, 8), (2, 5, 8))
SLOTS = tuple(product(range(3), repeat=3))
ORDERS = tuple(permutations(range(3)))
RELABELINGS = tuple(
    tuple(
        tuple(slot_maps[g][law[g]] for g in order)
        for law in SLOTS
    )
    for order in ORDERS
    for slot_maps in product(ORDERS, repeat=3)
)
SLOT_INDEX = {law: index for index, law in enumerate(SLOTS)}


def read_json(path):
    return json.loads(path.read_text())


def archive_rows(stem):
    return read_json(ARCHIVE / f"{stem}.json")["runs"]


def class_table():
    return read_json(ARCHIVE / "firstcover_bound_2000.json")["class table"]


def tuples(laws):
    return tuple(map(tuple, laws))


def as_slots(laws):
    return tuple(sorted(tuple(label % 3 for label in law) for law in laws))


@cache
def class_key(pattern):
    indices = tuple(SLOT_INDEX[law] for law in pattern)
    return min(tuple(sorted(mapping[index] for index in indices)) for mapping in RELABELINGS)


def bad_laws(marked):
    """Laws contradicted by equal-zero majorities with these marked ones."""
    return frozenset(
        law for law in SLOTS
        if len({slot == mark for slot, mark in zip(law, marked, strict=True)}) == 1
    )


# Equal-one majorities are complementary to these equal-zero assignments.
EQUAL_WORD_BAD_LAWS = tuple(map(bad_laws, product(range(-1, 3), repeat=3)))


@cache
def binding(pattern):
    """Return top binding and the laws needed singly for that binding."""
    laws = frozenset(pattern)
    needed = set()
    for bad in EQUAL_WORD_BAD_LAWS:
        blocking = laws & bad
        if not blocking:
            return False, frozenset()
        if len(blocking) == 1:
            needed.update(blocking)
    return True, frozenset(needed)


@cache
def grown_classes():
    predecessor = HERE.parents[1] / "ONE-HELD-20261202-001" / "out"
    return frozenset(
        class_key(as_slots(row["class"]))
        for filename in ("strict_h3.json", "strict_h3_patterns_5.json")
        for row in read_json(predecessor / filename)["classes"]
        if row.get("strict at height 3")
        and row["one held distinction"]["grown to the whole stage"]
    )


def summarize_covers(patterns, first):
    counts = Counter({
        "covers": 0,
        "bound, every law needed": 0,
        "bound, a law spare": 0,
        "not bound": 0,
        "a grown strict class": 0,
        "knots in covers that lost a law": 0,
        "classes": 0,
        "edited covers": 0,
        "edited covers bound": 0,
        "edited covers bound, every law needed": 0,
        "edited covers in a grown strict class": 0,
    })
    classes = set()
    for pattern in patterns:
        pattern = tuple(sorted(pattern))
        key = class_key(pattern)
        bound, needed = binding(pattern)
        least = bound and len(needed) == len(pattern)
        grown = key in grown_classes()
        classes.add(key)
        counts["covers"] += 1
        counts["a grown strict class"] += grown
        counts["bound, every law needed"] += least
        counts["bound, a law spare"] += bound and not least
        counts["not bound"] += not bound
        if set(pattern) != set(first):
            counts["edited covers"] += 1
            counts["edited covers bound"] += bound
            counts["edited covers bound, every law needed"] += least
            counts["edited covers in a grown strict class"] += grown
            counts["knots in covers that lost a law"] += len(pattern)
    counts["classes"] = len(classes)
    return dict(counts)


def covers_by_parent(named_stage):
    covers = defaultdict(set)
    for law in named_stage:
        prefix, slots = zip(*(divmod(label, 3) for label in law), strict=True)
        covers[prefix].add(slots)
    return covers


def word_letters(law, rounds):
    digits = list(law)
    for _ in range(rounds):
        yield tuple(label % 3 for label in digits)
        digits = [label // 3 for label in digits]
    assert digits == [0, 1, 2], law


def summarize_rounds(result, arm):
    previous_stage = {(0, 1, 2)}
    previous_covers = None
    first = set(as_slots(result.rounds[0].named_stage))
    rows = []
    for depth, stage in enumerate(result.rounds, 1):
        named_stage = set(stage.named_stage)
        covers = covers_by_parent(named_stage)
        assert set(covers) == previous_stage, (depth, set(covers) ^ previous_stage)
        assert all(set(word_letters(law, depth)) <= first for law in named_stage)
        if previous_covers is not None:
            if arm in ("copy", "fixed-last"):
                for parent, pattern in zip(result.rounds[depth - 2].named_stage, stage.read_patterns, strict=True):
                    enclosing_parent = tuple(label // 3 for label in parent)
                    assert set(pattern) == previous_covers[enclosing_parent]
            for parent, pattern in covers.items():
                own = tuple(label % 3 for label in parent)
                assert own in pattern
                if arm == "copy":
                    enclosing_parent = tuple(label // 3 for label in parent)
                    assert pattern <= previous_covers[enclosing_parent]
        refusals = [
            position for position, attempt in enumerate(stage.attempts, 1)
            if not attempt.admitted
        ]
        rows.append({
            "round": depth,
            "attempted": len(stage.attempts),
            "refused": len(refusals),
            "first refusal": next(iter(refusals), None),
            "waited": stage.waited,
            "never legal": len(stage.never_legal),
            "laws retained": len(named_stage),
            "covers": summarize_covers(covers.values(), first) if depth > 1 else None,
        })
        previous_stage = named_stage
        previous_covers = covers
    return rows


def readings(rounds):
    """Check block-majority readings over the final named stage."""
    depth = len(rounds)
    leaves = 3 ** (depth + 1)
    labels = list(range(1, leaves + 1))
    clauses = []
    stages = [labels]
    next_variable = leaves + 1
    for height in range(1, depth + 1):
        labels = []
        for offset in range(0, len(stages[-1]), 3):
            parent = next_variable
            next_variable += 1
            labels.append(parent)
            for a, b in combinations(stages[-1][offset:offset + 3], 2):
                clauses.append([-a, -b, parent])
                clauses.append([a, b, -parent])
        stages.append(labels)

    laws = rounds[-1].named_stage
    selectors = list(range(next_variable, next_variable + len(laws)))
    for selector, law in zip(selectors, laws, strict=True):
        clauses.append([-selector, *(stages[0][label] for label in law)])
        clauses.append([-selector, *(-stages[0][label] for label in law)])

    with Solver(name="g4", bootstrap_with=clauses) as solver:
        def binds(height, law, active=selectors):
            equal_zero = [-stages[height][label] for label in law]
            return not solver.solve(assumptions=active + equal_zero)

        top = (0, 1, 2)
        bound = binds(depth, top)
        needed = None
        if bound:
            needed = sum(
                not binds(depth, top, selectors[:i] + [-selector] + selectors[i + 1:])
                for i, selector in enumerate(selectors)
            )
        crossings = []
        for height, stage in enumerate(reversed(rounds[:-1]), 1):
            crossings.append({
                "layer": height,
                "crossings": len(stage.named_stage),
                "bound": sum(binds(height, law) for law in stage.named_stage),
            })

    return {
        "top bound": bound,
        "laws needed at the top": needed,
        "crossings": crossings,
        "strict": bound and needed == len(laws)
        and all(row["bound"] == row["crossings"] for row in crossings),
    }


def first_refusal(rows):
    return next(
        ([row["round"], row["first refusal"]] for row in rows if row["first refusal"]),
        None,
    )


def same_summary(rows, current_readings, saved):
    observed = {
        "first refusal": first_refusal(rows),
        "knots": rows[-1]["laws retained"],
        "refused and skipped by round": [row["refused"] for row in rows],
        "births never legal by round": [row["never legal"] for row in rows],
        **current_readings,
    }
    mismatches = {
        name: {"recount": value, "saved": saved[name]}
        for name, value in observed.items() if name in saved and value != saved[name]
    }
    for row, saved_cover in zip(rows, saved.get("covers laid by round", [None] * len(rows)), strict=True):
        if saved_cover:
            covers = row["covers"]
            errors = {
                name: {"recount": covers[name], "saved": value}
                for name, value in saved_cover.items() if covers[name] != value
            }
            if errors:
                mismatches[f"round {row['round']} covers"] = errors
    return mismatches


def log_rows(stem, count):
    lines = (ARCHIVE / "logs" / f"{stem}.log").read_text().splitlines()
    return [json.loads(line) for line in lines[:count]]


def saved_arm(class_index, arm):
    stem = f"classcopy_one{class_index}_skip{SUFFIX[arm]}_r3"
    saved, = archive_rows(stem)
    if arm == "fixed":
        log_stem = stem.replace("_skip_fixed", "_skip--fixed")
    elif arm == "copy" and class_index in LAST_CLASSES:
        log_stem = stem.replace("_skip_r3", "_skip_stage_r3")
    else:
        log_stem = stem
    logged, = log_rows(log_stem, 1)
    assert all(saved.get(field) == value for field, value in logged.items()), (class_index, arm)
    return saved


def control_pool(table):
    ids = [
        i for i, row in enumerate(table)
        if not row["strict at height 1"] and row["laws"] < 18
    ]
    rng = random.Random(20261202)
    selected = sorted(set(rng.choices(ids, weights=[table[i]["seeds"] for i in ids], k=60)))
    saved = archive_rows("classcopy_control_r2")
    assert selected == [row["class index"] for row in saved]
    return ids, saved


def saved_recount():
    table = class_table()
    pool, controls = control_pool(table)
    unbound_pool = [index for index in pool if not binding(as_slots(table[index]["class"]))[0]]
    refused_controls = [row for row in controls if row["first refusal"] and row["first refusal"][0] == 2]
    refused_strict = [
        row["class index"] for row in archive_rows("classcopy_strict_r2")
        if row["first refusal"] and row["first refusal"][0] == 2
    ]
    assert set(refused_strict) == set(SKIP_CLASSES)
    assert all(
        binding(as_slots(table[index]["class"])) == (True, frozenset(as_slots(table[index]["class"])))
        for index in SKIP_CLASSES
    )
    picked_controls = [row["class index"] for row in controls]
    assert not (set(picked_controls) & set(unbound_pool))
    assert all(
        bound and len(needed) < table[index]["laws"]
        for index in picked_controls
        for bound, needed in [binding(as_slots(table[index]["class"]))]
    )

    census = archive_rows("classcopy_refused2_skip_r2")
    assert [row["class index"] for row in census] == [row["class index"] for row in refused_controls]
    assert all(a["first refusal"] == b["first refusal"] for a, b in zip(census, refused_controls, strict=True))
    for saved, logged in zip(census, log_rows("classcopy_refused2_skip_r2", len(census)), strict=True):
        assert saved == logged
    census_counts = Counter()
    for row in census:
        counts = row["covers laid by round"][1]
        assert counts["covers"] == row["laws"]
        census_counts.update({key: counts[key] for key in (
            "covers", "bound, every law needed", "bound, a law spare", "not bound",
            "a grown strict class", "knots in covers that lost a law",
        )})
    census_counts["classes with bound tops"] = sum(row["top bound"] for row in census)
    census_counts["classes with strict stages"] = sum(row["strict"] for row in census)
    census_counts["classes"] = len(census)
    census_counts["seeds represented"] = sum(row["seeds"] for row in census)

    stages = []
    for index in SKIP_CLASSES:
        arms = {}
        for arm in ARMS if index in LAST_CLASSES else ARMS[:2]:
            saved = saved_arm(index, arm)
            arms[arm] = {
                "laws retained": saved["knots"],
                "refused": saved["refused and skipped by round"],
                "first refusal": saved["first refusal"],
                "top bound": saved["top bound"],
                "strict": saved["strict"],
            }
        if index in LAST_CLASSES:
            copy, extra_last = (saved_arm(index, arm) for arm in ("copy", "fixed-last"))
            ordinary = saved_arm(index, "fixed")
            copy_ids, extra_last_ids = (set(tuples(row["stage"])) for row in (copy, extra_last))
            assert copy_ids <= extra_last_ids
            repeated = ordinary["knots"] + ordinary["refused and skipped by round"][2]
            repeated -= copy["knots"] + copy["refused and skipped by round"][2]
            assert repeated == extra_last["knots"] + extra_last["refused and skipped by round"][2] - (
                copy["knots"] + copy["refused and skipped by round"][2]
            )
            arms["fixed-last"]["additional attempts"] = repeated
            arms["fixed-last"]["additional saved numeric-ID triples"] = sorted(extra_last_ids - copy_ids)
        stages.append({
            "class table index": index,
            "first cover": table[index]["class"],
            "arms": arms,
        })
    return {
        "control draw": {
            "draws": 60,
            "pool classes": len(pool),
            "unbound classes in pool": len(unbound_pool),
            "seeds of unbound classes in pool": sum(table[index]["seeds"] for index in unbound_pool),
            "drawn classes": len(controls),
            "unbound drawn classes": 0,
            "refused classes": len(census),
        },
        "census": census_counts,
        "skip classes": stages,
        "skip stages binding their tops": sum(
            result["top bound"] for row in stages for result in row["arms"].values()
        ),
        "skip stages strict": sum(
            result["strict"] for row in stages for result in row["arms"].values()
        ),
    }


def attempt_trace(stage):
    return tuple((tuple(attempt.named_law), attempt.admitted) for attempt in stage.attempts)


def compare_stages(copy, written):
    comparisons = []
    for depth, (copied, other) in enumerate(zip(copy.rounds, written.rounds, strict=True), 1):
        copied_laws, other_laws = (set(stage.named_stage) for stage in (copied, other))
        copy_trace, other_trace = map(attempt_trace, (copied, other))
        copy_proposals = {law for law, _ in copy_trace}
        other_proposals = {law for law, _ in other_trace}
        common_proposals = copy_proposals & other_proposals
        copied_order = tuple(law for law, _ in copy_trace if law in common_proposals)
        other_order = tuple(law for law, _ in other_trace if law in common_proposals)
        comparisons.append({
            "round": depth,
            "laws retained by both": len(copied_laws & other_laws),
            "laws retained only in copy": sorted(copied_laws - other_laws),
            "laws retained only in written": sorted(other_laws - copied_laws),
            "written-only retained laws tried by both": sorted((other_laws - copied_laws) & common_proposals),
            "same ordering of common attempts": copied_order == other_order,
            "written attempts start with entire copying trace": other_trace[:len(copy_trace)] == copy_trace,
            "attempted only in copy": len(copy_proposals - other_proposals),
            "attempted only in written": len(other_proposals - copy_proposals),
        })
    return comparisons


def fresh_arms(indices):
    from rebuild import run

    table = class_table()
    runs = []
    for index in indices:
        pattern = tuples(table[index]["class"])
        rebuilding = {"class table index": index, "first cover": pattern, "arms": {}, "comparison with copy": {}}
        copy = None
        for arm in ARMS if index in LAST_CLASSES else ARMS[:2]:
            start = perf_counter()
            result = run(pattern, 3, arm=arm, skip=True)
            rows = summarize_rounds(result, arm)
            reading = readings(result.rounds)
            saved = saved_arm(index, arm)
            official = saved.get("stage")
            raw_ids_match = set(result.rounds[-1].accepted) == set(tuples(official)) if official else None
            rebuilding["arms"][arm] = {
                "rounds": rows,
                "readings": reading,
                "saved summary differences": same_summary(rows, reading, saved),
                "same numeric ID triples as saved stage": raw_ids_match,
                "seconds": round(perf_counter() - start, 3),
            }
            if copy is None:
                copy = result
            else:
                rebuilding["comparison with copy"][arm] = compare_stages(copy, result)
        runs.append(rebuilding)
        print(f"Recounted the skip arms for class table index {index}", flush=True)
    return runs


def fresh_census(limit=None):
    from rebuild import run

    table = class_table()
    saved_rows = archive_rows("classcopy_refused2_skip_r2")
    recount = []
    totals = Counter()
    for saved in saved_rows[:limit]:
        start = perf_counter()
        index = saved["class index"]
        pattern = tuples(table[index]["class"])
        result = run(pattern, 2, arm="copy", skip=True)
        rows = summarize_rounds(result, "copy")
        reading = readings(result.rounds)
        covers = rows[-1]["covers"]
        totals.update({key: value for key, value in covers.items() if key != "classes"})
        totals["stages with bound tops"] += reading["top bound"]
        totals["stages strict"] += reading["strict"]
        recount.append({
            "class table index": index,
            "first cover": pattern,
            "rounds": rows,
            "readings": reading,
            "saved summary differences": same_summary(rows, reading, saved),
            "seconds": round(perf_counter() - start, 3),
        })
    totals["unchanged covers"] = totals["covers"] - totals["edited covers"]
    return {"classes": len(recount), "totals": totals, "runs": recount}


def fresh_t7(birth_limit=None):
    from rebuild import run

    stages = {}
    runs = {}
    for arm, suffix in (("copy", ""), ("fixed", "_fixed")):
        start = perf_counter()
        result = run(T7, 3, arm=arm, skip=True, birth_limit=birth_limit)
        stages[arm] = result
        rows = summarize_rounds(result, arm)
        reading = readings(result.rounds)
        stem = f"copy_T7_skip{suffix}_r3"
        saved = read_json(ARCHIVE / f"{stem}.json")
        assert saved["rounds"] == log_rows(stem, len(saved["rounds"]))
        raw_ids_match = set(result.rounds[-1].accepted) == set(tuples(saved["knots"]))
        runs[arm] = {
            "rounds": rows,
            "readings": reading,
            "saved readings agree": reading == saved["readings"],
            "saved round counts agree": all(
                published["births"] == row["attempted"]
                and published["refused and skipped"] == row["refused"]
                and published["first refusal"] == row["first refusal"]
                and published["births that waited"] == row["waited"]
                and published["knots"] == row["laws retained"]
                and all(row["covers"][key] == value for key, value in published.get("covers laid", {}).items())
                for published, row in zip(saved["rounds"], rows, strict=True)
            ),
            "same numeric ID triples as saved stage": raw_ids_match,
            "seconds": round(perf_counter() - start, 3),
        }
    runs["comparison by the recorded names"] = compare_stages(stages["copy"], stages["fixed"])
    return runs


def same_relative_order_control():
    """Move one written extra to the start, preserving every common attempt in order."""
    from rebuild import extra_nae, registered_verdict, run

    first_cover = tuples(class_table()[106]["class"])
    copy = run(first_cover, 3, skip=True).rounds[-1]
    late = run(first_cover, 3, arm="fixed-last", skip=True).rounds[-1]
    trace = attempt_trace(copy)
    late_trace = attempt_trace(late)
    assert late_trace[:len(trace)] == trace

    common = [law for law, _ in trace]
    extras = [law for law, _ in late_trace[len(trace):]]
    moved = (2, 40, 55)
    assert moved in extras
    remaining = [law for law in extras if law != moved]
    blocked_example = (0, 31, 64)
    earlier = [law for law, accepted in trace[:common.index(blocked_example)] if accepted]
    literal_verdicts = {
        "extra offered first": registered_verdict([*copy.named_start, moved]),
        "example before interleaving": registered_verdict([*copy.named_start, *earlier, blocked_example]),
    }
    group = {var: var // 27 for var in range(81)}
    held = {var for law in copy.named_start for var in law}
    current = list(copy.named_start)
    obstructions = {}
    for law in [moved, *common, *remaining]:
        assert held.intersection(law), ("waited", law)
        if law == blocked_example:
            literal_verdicts["example after interleaving"] = registered_verdict([*current, law])
        blocker = extra_nae([*current, law], group)
        if blocker is None:
            current.append(law)
            held.update(law)
        else:
            obstructions[law] = blocker

    copied = set(copy.named_stage)
    interleaved = set(current)
    copy_only = copied - interleaved
    assert moved in interleaved
    assert copy_only
    assert tuple(literal_verdicts.values()) == (True, True, False)
    return {
        "class table index": 106,
        "first cover": first_cover,
        "round": 3,
        "common attempts, same order": len(common),
        "written-only attempts": len(extras),
        "extra moved before all common attempts": moved,
        "moved extra kept": True,
        "other extras offered after all common attempts": len(remaining),
        "attempts that waited": 0,
        "laws retained in both": len(copied & interleaved),
        "laws retained only by copy and obstructions in written": [
            {"law": law, "unheld implied law": obstructions[law]} for law in sorted(copy_only)
        ],
        "laws retained only with interleaved extras": sorted(interleaved - copied),
        "registered verdicts for the example law": literal_verdicts,
    }


def registered_samples(limit=None):
    """Compare literal registered verdicts with the exact projection reduction."""
    from rebuild import registered_verdict, run

    first_cover = tuples(class_table()[106]["class"])
    cases = {
        "copy": [(2, 14), (2, 15), (2, 16), (3, 19), (3, 57), (3, 59), (3, 87), (3, 118)],
        "fixed": [(3, 75), (3, 145)],
        "fixed-last": [(3, 119), (3, 145)],
    }
    checks = []
    for arm, prefixes in cases.items():
        result = run(first_cover, 3, arm=arm, skip=True)
        for depth, position in prefixes:
            if limit is not None and len(checks) >= limit:
                return checks
            stage = result.rounds[depth - 1]
            earlier = [attempt.named_law for attempt in stage.attempts[:position - 1] if attempt.admitted]
            trial = stage.attempts[position - 1]
            laws = [*stage.named_start, *earlier, trial.named_law]
            start = perf_counter()
            registered = registered_verdict(laws)
            checks.append({
                "arm": arm,
                "round": depth,
                "attempt": position,
                "laws in trial": len(laws),
                "distinctions held in trial": len({var for law in laws for var in law}),
                "registered verdict": registered,
                "reduced verdict": trial.admitted,
                "seconds": round(perf_counter() - start, 3),
            })
    return checks


def pilot():
    from rebuild import run

    table = class_table()
    timing = []
    for label, pattern, arms in (
        ("six-law class at class table index 106", tuples(table[106]["class"]), ARMS),
        ("seven-law pattern with all laws connected by shared pairs", T7, ARMS[:2]),
    ):
        for arm in arms:
            start = perf_counter()
            result = run(pattern, 3, arm=arm, skip=True, birth_limit=20)
            rows = summarize_rounds(result, arm)
            readings(result.rounds)
            timing.append({
                "first cover": label,
                "arm": arm,
                "attempts by round": [row["attempted"] for row in rows],
                "seconds": round(perf_counter() - start, 3),
            })
    census = fresh_census(3)["runs"]
    return {
        "round three attempted births capped per arm": 20,
        "arms": timing,
        "census": [
            {
                "class table index": row["class table index"],
                "attempts by round": [stage["attempted"] for stage in row["rounds"]],
                "seconds": row["seconds"],
            }
            for row in census
        ],
    }


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=("record", "pilot", "arms", "census", "t7", "reordered", "registered"))
    cli.add_argument("--classes", nargs="+", type=int, choices=SKIP_CLASSES, default=[106])
    cli.add_argument("--limit", type=int, help="cap the number of census classes or registered checks")
    cli.add_argument("--output", type=Path)
    args = cli.parse_args()
    start = perf_counter()
    if args.mode == "record":
        result = saved_recount()
    elif args.mode == "pilot":
        result = pilot()
    elif args.mode == "arms":
        result = fresh_arms(args.classes)
    elif args.mode == "census":
        result = fresh_census(args.limit)
    elif args.mode == "t7":
        result = fresh_t7()
    elif args.mode == "reordered":
        result = same_relative_order_control()
    else:
        result = registered_samples(args.limit)
    output = args.output or HERE / f"skip_{args.mode}.json"
    payload = {"seconds": round(perf_counter() - start, 3), "result": result}
    output.write_text(json.dumps(payload, indent=2) + "\n")
    print(f"{args.mode} took {payload['seconds']} s and wrote {output.name}", flush=True)


if __name__ == "__main__":
    main()
