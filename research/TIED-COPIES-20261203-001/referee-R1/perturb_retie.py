"""Regenerate the registered height-3 second ties and read their outcomes."""

import argparse
from collections import Counter
from itertools import combinations
import json
from pathlib import Path
import random
from resource import RUSAGE_SELF, getrusage
from time import perf_counter

from perturb_pairtie import CANDIDATES, COVER, INDEX_PAIR, SEED, draw, stage_with_pair, truth_masks
from readings import Stage, block_triple, gate, grow


HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out"
PAIR_ARCHIVE = "pairtie_P6_0_3_1.json"
RETIE_ARCHIVE = "height3_pairtie_P6_0_3_1_64_1.json"
RETIE_SEED = 1
REGISTERED_CASES = 64


def tie_directions(needs):
    return [any((index >= len(CANDIDATES) // 2) != bool(copy) for index in need)
            for copy, need in enumerate(needs)]


def eligible_rows(archive, masks, domains):
    assert archive["pairs"] == [list(INDEX_PAIR)] and archive["seed"] == SEED
    rng = random.Random(SEED)
    cohort = []
    results = []
    mismatches = []
    for index, archived in enumerate(archive["rows"]):
        selected, needs = draw(rng, masks, domains)
        knots, _ = stage_with_pair(selected)
        tied = tie_directions(needs)
        with Stage(knots, 2, {1: COVER}) as stage:
            readings = stage.read()
        result = {
            "pairs": [{"laws": len(selected), "tied": tied, "sample": [list(CANDIDATES[i]) for i in selected]}],
            "knots": len(knots), "groups": readings["groups"], "strict": readings["strict"],
            "top bound": readings["top bound"], "knots needed": readings["knots needed at the top"],
            "crossings bound": readings["crossings"][1]["bound"], "faithful": gate(knots),
        }
        for key, saved in archived.items():
            if result.get(key) != saved:
                mismatches.append({"height 2 row": index, "field": key, "replay": result.get(key), "archive": saved})
        results.append(result)
        if result["strict"] and result["faithful"] and any(tied):
            cohort.append((index, knots, readings["groups"]))
    return cohort, results, mismatches


def second_tie(knots, rng, masks, domains):
    pairs = [(a, b) for a, b in combinations(knots, 2)
             if sum(left == right for left, right in zip(a, b, strict=True)) == 2]
    first, second = rng.choice(pairs)
    differing = next(group for group in range(3) if first[group] != second[group])
    parents = tuple(value for group, value in enumerate(first) if group != differing)
    parents = (*parents, first[differing], second[differing])
    names = tuple(3 * block + offset for block in parents for offset in range(3))
    selected, needs = draw(rng, masks, domains)
    added = tuple(tuple(sorted(names[v] for v in CANDIDATES[index])) for index in selected)
    written = grow(COVER, knots, "write")
    remaining = tuple(knot for knot in written if block_triple(knot) not in (first, second))
    assert len(written) - len(remaining) == 2 * len(COVER)
    assert not set(added) & set(remaining)
    return tuple(sorted((*remaining, *added))), {
        "tied pair": [list(first), list(second)], "tie": tie_directions(needs), "laws": len(selected),
        "local sample": [list(CANDIDATES[i]) for i in selected], "added knots": added,
        "eligible parent pairs": len(pairs),
    }


def read_height_three(knots2, knots3):
    with Stage(knots3, 3, {1: COVER, 2: knots2}) as stage:
        readings = stage.read(need_sets=stage.bound(0, (0, 1, 2)))
    result = {
        "knots": readings["knots"], "strict": readings["strict"], "top bound": readings["top bound"],
        "knots needed": readings["knots needed at the top"],
        "crossings": {str(level): row for level, row in readings["crossings"].items()},
        "faithful": gate(knots3),
    }
    if readings["top bound"]:
        result["groups"] = readings["groups"]
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=REGISTERED_CASES, help="number of height-3 rows to replay")
    parser.add_argument("--write", action="store_true", help="save the checked replay")
    args = parser.parse_args()
    if not 1 <= args.limit <= REGISTERED_CASES:
        parser.error("the archive holds 64 registered second ties")
    data = json.loads((OUT / PAIR_ARCHIVE).read_text())
    height_three = json.loads((OUT / RETIE_ARCHIVE).read_text())
    assert height_three["source"] == "out/" + PAIR_ARCHIVE
    masks, domains = truth_masks()
    start = perf_counter()
    cohort, first_samples, mismatches = eligible_rows(data, masks, domains)
    assert len(cohort) == REGISTERED_CASES == len(height_three["rows"])
    cohort_seconds = perf_counter() - start

    rng = random.Random(RETIE_SEED)
    replayed = []
    start_height_three = perf_counter()
    for index, (source, knots, groups) in enumerate(cohort[:args.limit]):
        saved = height_three["rows"][index]
        if groups != saved["height 2 groups"]:
            mismatches.append({"height 3 row": index, "field": "height 2 groups",
                               "replay": groups, "archive": saved["height 2 groups"]})
        stage, details = second_tie(knots, rng, masks, domains)
        result = {**read_height_three(knots, stage), **details}
        for key, archived in saved["write+tie"].items():
            if key != "gate seconds" and result.get(key) != archived:
                mismatches.append({"height 3 row": index, "field": key,
                                   "replay": result.get(key), "archive": archived})
        replayed.append({"row": index, "height 2 source row": source, **result})
    summary = {
        "pattern": "P6", "first cover": COVER, "weighting": "W_shrink", "second tie seed": RETIE_SEED,
        "height 2 draws regenerated": len(first_samples),
        "height 2 strict": sum(row["strict"] for row in first_samples),
        "height 2 strict and through gate": sum(row["strict"] and row["faithful"] for row in first_samples),
        "height 2 tied work groups": dict(sorted(Counter(len(row["groups"]) for row in first_samples
                                                         if any(row["pairs"][0]["tied"])).items())),
        "eligible height 2 sources": [source for source, _, _ in cohort],
        "height 3 rows replayed": len(replayed),
        "height 3 strict": [row["height 2 source row"] for row in replayed if row["strict"]],
        "height 3 strict and through gate": [row["height 2 source row"] for row in replayed
                                             if row["strict"] and row["faithful"]],
        "height 3 top bound": sum(row["top bound"] for row in replayed),
        "height 3 through gate": sum(row["faithful"] for row in replayed),
        "mismatches": mismatches,
        "cohort seconds": round(cohort_seconds, 3),
        "height 3 seconds": round(perf_counter() - start_height_three, 3),
        "resident KiB": getrusage(RUSAGE_SELF).ru_maxrss,
    }
    if args.write:
        (HERE / "perturb_retie_rows.json").write_text(
            json.dumps({"summary": summary, "rows": replayed}, indent=1) + "\n")
    print(json.dumps(summary, indent=2))
    if mismatches:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
